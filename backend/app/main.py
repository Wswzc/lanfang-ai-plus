"""岚坊工作台 HTTP API 与静态前端入口。"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import agent, cases, config, growth, image_ops, meta, providers, render_design, render_space, storage, vectorize

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"

app = FastAPI(title="岚坊广告设计工作台", version="0.1.0", description="广告设计提案、图片处理与获客文案工具")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
storage.ensure()
app.mount("/outputs", StaticFiles(directory=str(storage.OUT)), name="outputs")
if (FRONTEND / "public").is_dir():
    app.mount("/static", StaticFiles(directory=str(FRONTEND / "public")), name="static")


class DesignRequest(BaseModel):
    scene: str = "storefront"
    brand: str = Field(default="", max_length=80)
    industry: str = ""
    style: str = "新中式"
    material: str = ""
    mood: str = ""
    extra: str = Field(default="", max_length=600)
    subtitle: str = Field(default="", max_length=120)
    variants: int = Field(default=3, ge=1, le=4)
    use_ai: bool = False
    wall_theme: str = "企业"
    panels: list[dict[str, str]] = Field(default_factory=list)


class SpaceRequest(BaseModel):
    space: str = "lobby"
    lighting: str = "day"


class CopyRequest(BaseModel):
    brand: str = ""
    industry: str = "广告设计"
    product: str = "门头与品牌物料设计"
    audience: str = "附近门店经营者"
    channel: str = "小红书"
    tone: str = "专业亲切"


class LeadRequest(BaseModel):
    industry: str = "广告制作"
    city: str = ""
    services: str = "门头、文化墙和品牌物料"
    channel: str = "本地商圈"


class AgentRequest(BaseModel):
    message: str = Field(max_length=2000)
    context: dict[str, Any] = Field(default_factory=dict)


def _png_bytes(image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


async def _image(file: UploadFile) -> Any:
    raw = await file.read(storage.MAX_BYTES + 1)
    try:
        if storage.is_svg(raw, file.filename or ""):
            raise ValueError("请上传 PNG、JPG 或 WEBP 图片；SVG 可通过矢量化工具导出")
        return storage.load_image(raw)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/", response_class=HTMLResponse)
def home():
    index = FRONTEND / "index.html"
    if not index.is_file():
        return HTMLResponse("<h1>岚坊工作台</h1><p>前端文件还未安装。</p>", status_code=503)
    return HTMLResponse(index.read_text(encoding="utf-8"))


@app.get("/api/health")
def health():
    return {"ok": True, "name": "岚坊", "version": app.version, "providers": {"image": config.image_ready(), "chat": config.llm_ready()}, "mode": "hybrid" if config.image_ready() or config.llm_ready() else "local"}


@app.get("/api/meta")
def metadata():
    return meta.payload()


@app.get("/api/cases")
def get_cases():
    return {"items": cases.list_cases()}


@app.get("/api/cases/{case_id}/image")
def case_image(case_id: str):
    try:
        return Response(_png_bytes(cases.render(case_id)), media_type="image/png")
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="没有找到这个示范案例") from exc


@app.post("/api/design/generate")
def generate_design(request: DesignRequest):
    if request.scene not in {scene["id"] for scene in meta.SCENES}:
        raise HTTPException(status_code=400, detail="不支持的设计场景")
    outputs = []
    warning = "图像服务未配置密钥；首张已使用本地提案渲染。" if request.use_ai and not config.image_ready() else ""
    for variant in range(request.variants):
        try:
            if request.use_ai and variant == 0 and config.image_ready():
                prompt = render_design.build_prompt(request.scene, request.brand, request.industry, request.style, request.material, request.mood, request.extra, request.subtitle)
                artwork = providers.image_generate(prompt)
            elif request.scene == "culture_wall":
                artwork = render_design.render_wall(request.brand, request.brand, request.wall_theme, request.panels, request.style)
            else:
                artwork = render_design.render_scene(
                    request.scene, request.brand, request.industry, request.style, request.material,
                    request.mood, request.extra, request.subtitle, variant,
                )
        except providers.ProviderError as exc:
            warning = str(exc) + "；已改用本地提案渲染。"
            if request.scene == "culture_wall":
                artwork = render_design.render_wall(request.brand, request.brand, request.wall_theme, request.panels, request.style)
            else:
                artwork = render_design.render_scene(request.scene, request.brand, request.industry, request.style, request.material, request.mood, request.extra, request.subtitle, variant)
        except Exception as exc:
            raise HTTPException(status_code=422, detail="生成失败：{}".format(str(exc)[:220])) from exc
        url = storage.save_image(artwork, "design")
        outputs.append({"image": url, "width": artwork.width, "height": artwork.height, "variant": variant + 1, "source": "ai" if request.use_ai and variant == 0 and config.image_ready() and not warning else "local"})
    storage.remember("design", {"scene": request.scene, "brand": request.brand, "style": request.style, "image": outputs[0]["image"], "count": len(outputs)})
    return {"items": outputs, "warning": warning, "prompt": render_design.build_prompt(request.scene, request.brand, request.industry, request.style, request.material, request.mood, request.extra, request.subtitle)}


@app.post("/api/space/compose")
async def compose_space(file: UploadFile = File(...), space: str = Form("lobby"), lighting: str = Form("day")):
    image = await _image(file)
    if space not in render_space.ROOM_BUILDERS:
        raise HTTPException(status_code=400, detail="不支持的空间类型")
    try:
        rendered = render_space.compose_wall(image, space, lighting)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="空间合成失败：{}".format(str(exc)[:200])) from exc
    url = storage.save_image(rendered, "space")
    storage.remember("space", {"space": space, "lighting": lighting, "image": url})
    return {"image": url, "width": rendered.width, "height": rendered.height}


@app.post("/api/tools/{tool_id}")
async def run_image_tool(
    tool_id: str,
    file: UploadFile = File(...),
    second: Optional[UploadFile] = File(None),
    color: str = Form(""),
    width: int = Form(0),
    height: int = Form(0),
    mode: str = Form(""),
    instruction: str = Form(""),
):
    if tool_id not in image_ops.TOOL_NAMES:
        raise HTTPException(status_code=404, detail="没有这个图片工具")
    image = await _image(file)
    second_image = await _image(second) if second is not None else None
    try:
        result = image_ops.run_tool(tool_id, image, second_image, color, width, height, mode, instruction)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=422, detail="图片处理失败：{}".format(str(exc)[:200])) from exc
    output = {"tool": tool_id}
    if hasattr(result, "save"):
        output["image"] = storage.save_image(result, "tool")
        output["width"], output["height"] = result.size
    elif isinstance(result, dict):
        image_result = result.get("image")
        if image_result is not None and hasattr(image_result, "save"):
            output["image"] = storage.save_image(image_result, "tool")
        output.update({key: value for key, value in result.items() if key != "image"})
    storage.remember("tool", {"tool": tool_id, "image": output.get("image", ""), "analysis": output.get("data", {})})
    return output


@app.post("/api/vectorize")
async def vectorize_image(file: UploadFile = File(...), colors: int = Form(8)):
    image = await _image(file)
    try:
        svg, count = vectorize.vectorize(image, colors)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    url = storage.save_text(svg, "vector", "svg")
    storage.remember("vector", {"image": url, "paths": count})
    return {"svg": url, "paths": count}


@app.post("/api/growth/copy")
def create_copy(request: CopyRequest):
    result = growth.make_copy(**request.model_dump())
    storage.remember("copy", {"brand": request.brand, "industry": request.industry})
    return result


@app.post("/api/growth/lead-plan")
def create_lead_plan(request: LeadRequest):
    result = growth.make_lead_plan(**request.model_dump())
    storage.remember("lead_plan", {"industry": request.industry, "city": request.city})
    return result


@app.post("/api/agent")
def chat_agent(request: AgentRequest):
    try:
        result = agent.respond(request.message, request.context)
        storage.remember("agent", {"message": request.message[:160], "tools": [item.get("name") for item in result.get("tool_calls", [])]})
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/history")
def get_history(limit: int = 20):
    return {"items": storage.recent(limit)}


@app.get("/api/download/{filename}")
def download(filename: str):
    path = (storage.OUT / Path(filename).name).resolve()
    if path.parent != storage.OUT.resolve() or not path.is_file():
        raise HTTPException(status_code=404, detail="文件不存在")
    media = "image/png" if path.suffix.lower() == ".png" else "image/svg+xml" if path.suffix.lower() == ".svg" else "application/octet-stream"
    return FileResponse(path, media_type=media, filename=path.name)
