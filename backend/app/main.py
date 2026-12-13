"""岚坊 AI+ 广告设计工作台：HTTP API 与静态前端入口。"""

from __future__ import annotations

import base64
import io
import uuid
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageDraw
from pydantic import BaseModel, Field

from app import (
    agent,
    billing,
    cases,
    catalog,
    config,
    freegen,
    growth,
    image_ops,
    meta,
    model3d,
    providers,
    render_ext,
    render_space,
    showcase,
    storage,
    store,
    upscale,
    vectorize,
    video,
    fonts,
)

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"


class NoCacheStatic(StaticFiles):
    """静态资源强制协商缓存，避免改了前端仍加载旧脚本。"""

    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers["Cache-Control"] = "no-cache, must-revalidate"
        return response


app = FastAPI(title="岚坊 AI+ 广告设计工作台", version="1.0.0", description="广告设计提案、空间预览、图片工具、视频分镜与 AI 获客")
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
    app.mount("/static", NoCacheStatic(directory=str(FRONTEND / "public")), name="static")

RATIO_SIZES = {
    "1:1": (1024, 1024),
    "4:3": (1200, 900),
    "3:4": (900, 1200),
    "16:9": (1400, 788),
    "9:16": (788, 1400),
}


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
    ratio: str = "smart"


class FreeGenRequest(BaseModel):
    prompt: str = Field(max_length=600)
    style: str = "科技"
    ratio: str = "1:1"
    brand: str = Field(default="", max_length=40)
    count: int = Field(default=1, ge=1, le=4)
    reference: str = Field(default="", max_length=16_000_000)


class QuoteRequest(BaseModel):
    area: float = Field(default=6.0, ge=0.2, le=500)
    material: str = "亚克力发光字"
    complexity: str = "标准"
    install: bool = True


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


class GeoRequest(BaseModel):
    brand: str = ""
    industry: str = "广告制作"
    city: str = ""
    services: str = "门头、文化墙和品牌物料"
    audience: str = "附近正在筹备开业的经营者"


class VideoRequest(BaseModel):
    kind: str = "digital_human"
    brand: str = Field(default="岚坊", max_length=40)
    prompt: str = Field(default="", max_length=300)
    duration: int = Field(default=15, ge=6, le=60)


class AgentRequest(BaseModel):
    message: str = Field(max_length=2000)
    context: dict[str, Any] = Field(default_factory=dict)


class OrderRequest(BaseModel):
    item_id: str = Field(max_length=40)
    cycle: str = Field(default="month", max_length=10)


class PayRequest(BaseModel):
    order_id: str = Field(max_length=40)


class RedeemRequest(BaseModel):
    code: str = Field(max_length=40)


def _client(x_client_id: Optional[str]) -> str:
    return (x_client_id or "guest").strip()[:64] or "guest"


def _charge(client: str, action: str, units: int = 1) -> None:
    try:
        billing.charge(client, action, units)
    except billing.InsufficientCredits as exc:
        raise HTTPException(
            status_code=402,
            detail={
                "code": "insufficient_credits",
                "message": "积分不足：本次需要 {cost} 积分，当前余额 {balance}。升级套餐或购买加油包后可继续。".format(cost=exc.cost, balance=exc.balance),
                "cost": exc.cost,
                "balance": exc.balance,
                "action": exc.action,
            },
        ) from exc


def _png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


async def _image(file: UploadFile) -> Image.Image:
    raw = await file.read(storage.MAX_BYTES + 1)
    try:
        if storage.is_svg(raw, file.filename or ""):
            raise ValueError("请上传 PNG、JPG 或 WEBP 图片；SVG 可通过矢量化工具导出")
        return storage.load_image(raw)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _fit_ratio(image: Image.Image, ratio: str) -> Image.Image:
    if ratio not in RATIO_SIZES:
        return image
    width, height = RATIO_SIZES[ratio]
    image = image.convert("RGB")
    scale = max(width / image.width, height / image.height)
    resized = image.resize((max(1, int(image.width * scale)), max(1, int(image.height * scale))), Image.Resampling.LANCZOS)
    left = (resized.width - width) // 2
    top = (resized.height - height) // 2
    return resized.crop((left, top, left + width, top + height))


def _brand_overlay(image: Image.Image, brand: str, label: str) -> Image.Image:
    if not (brand or "").strip():
        return image
    image = image.convert("RGBA")
    width, height = image.size
    band = max(76, int(height * 0.13))
    overlay = Image.new("RGBA", (width, band), (10, 14, 24, 205))
    image.alpha_composite(overlay, (0, height - band))
    draw = ImageDraw.Draw(image)
    font = fonts.fit_font(draw, brand, width * 0.6, int(band * 0.42), True, 18)
    draw.text((int(width * 0.05), height - band + int(band * 0.18)), brand, font=font, fill=(255, 250, 240))
    draw.text((int(width * 0.05), height - band + int(band * 0.68)), label, font=fonts.load_font(max(13, int(band * 0.16))), fill=(150, 200, 255))
    return image.convert("RGB")


def _design_prompt(feature: dict, request: DesignRequest) -> str:
    return (
        "商业广告效果图，类型：{name}。品牌名称必须清晰写成「{brand}」。"
        "行业：{industry}；风格：{style}；材质工艺：{material}；氛围：{mood}；副标题：{subtitle}；补充：{extra}。"
        "构图完整、透视自然、适合拿给客户看方案；不要水印、不要乱码、不要多余人物。"
    ).format(
        name=feature["name"],
        brand=request.brand or "未命名品牌",
        industry=request.industry or "未指定",
        style=request.style or "未指定",
        material=request.material or "按场景选择可落地工艺",
        mood=request.mood or "真实、适合提案",
        subtitle=request.subtitle or "无",
        extra=request.extra or "无",
    )


@app.get("/", response_class=HTMLResponse)
def home():
    index = FRONTEND / "index.html"
    if not index.is_file():
        return HTMLResponse("<h1>岚坊 AI+</h1><p>前端文件还未安装。</p>", status_code=503)
    return HTMLResponse(index.read_text(encoding="utf-8"), headers={"Cache-Control": "no-store"})


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "name": "岚坊 AI+",
        "version": app.version,
        "providers": {"image": config.image_ready(), "chat": config.llm_ready()},
        "upscale": config.upscale_ready(),
        "mode": "hybrid" if config.image_ready() or config.llm_ready() else "local",
    }


@app.get("/api/meta")
def metadata():
    return catalog.payload()


@app.get("/api/catalog")
def get_catalog():
    return catalog.payload()


@app.get("/api/cases")
def get_cases():
    return {"items": cases.list_cases()}


@app.get("/api/cases/{case_id}/image")
def case_image(case_id: str):
    try:
        return Response(_png_bytes(cases.render(case_id)), media_type="image/png")
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="没有找到这个示范案例") from exc


@app.get("/api/showcase/{feature_id}.png")
def showcase_image(feature_id: str, width: int = 640):
    feature_id = feature_id.strip()
    width = max(240, min(1200, width))
    try:
        data = showcase.preview_bytes(feature_id, width)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="没有这个功能预览") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="预览生成失败：{}".format(str(exc)[:160])) from exc
    return Response(data, media_type="image/png", headers={"Cache-Control": "public, max-age=86400"})


@app.post("/api/design/generate")
def generate_design(request: DesignRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    feature = catalog.get(request.scene)
    if feature is None:
        raise HTTPException(status_code=400, detail="不支持的设计类型")
    client = _client(x_client_id)
    _charge(client, "design", request.variants)
    if request.use_ai and config.image_ready():
        _charge(client, "freegen", 1)
    outputs = []
    warning = "图像服务未配置密钥；当前使用本地提案渲染。" if request.use_ai and not config.image_ready() else ""
    prompt = _design_prompt(feature, request)
    for variant in range(request.variants):
        used_ai = False
        artwork = None
        if request.use_ai and variant == 0 and config.image_ready():
            try:
                artwork = providers.image_generate(prompt, size={"4:3": "1536x1024", "3:4": "1024x1536", "16:9": "1536x1024", "9:16": "1024x1536"}.get(request.ratio, "1024x1024"))
                artwork = _brand_overlay(artwork, request.brand, feature["name"])
                used_ai = True
            except providers.ProviderError as exc:
                warning = str(exc) + "；已改用本地提案渲染。"
        if artwork is None:
            try:
                artwork = render_ext.render_feature(
                    request.scene,
                    request.brand,
                    request.industry,
                    request.style,
                    request.material,
                    request.mood,
                    request.extra,
                    request.subtitle,
                    variant,
                )
            except Exception as exc:
                raise HTTPException(status_code=422, detail="生成失败：{}".format(str(exc)[:220])) from exc
        if request.ratio != "smart":
            artwork = _fit_ratio(artwork, request.ratio)
        url = storage.save_image(artwork, "design")
        outputs.append({
            "image": url,
            "width": artwork.width,
            "height": artwork.height,
            "variant": variant + 1,
            "source": "ai" if used_ai else "local",
            "feature": feature["name"],
        })
    storage.remember("design", {"scene": request.scene, "brand": request.brand, "style": request.style, "image": outputs[0]["image"], "count": len(outputs)})
    return {"items": outputs, "warning": warning, "prompt": prompt, "feature": feature}


@app.post("/api/design/quote")
def design_quote(request: QuoteRequest):
    prices = {
        "亚克力发光字": 880,
        "不锈钢发光字": 1180,
        "铝单板": 720,
        "PVC字": 360,
        "灯箱布": 260,
        "雪弗板雕刻": 220,
        "木纹饰面": 460,
        "玻璃贴膜": 240,
        "UV打印": 300,
        "霓虹灯管": 920,
    }
    unit = prices.get(request.material, 480)
    factor = {"简单": 0.86, "标准": 1.0, "复杂": 1.24}.get(request.complexity, 1.0)
    base = request.area * unit * factor
    install = base * 0.28 if request.install else 0
    design = max(300, base * 0.12)
    total = base + install + design
    return {
        "material": request.material,
        "area": request.area,
        "unit": unit,
        "low": round(total * 0.88 / 100) * 100,
        "high": round(total * 1.15 / 100) * 100,
        "breakdown": [
            {"name": "材料与制作", "value": round(base)},
            {"name": "设计与排版", "value": round(design)},
            {"name": "安装与辅料", "value": round(install)},
        ],
        "note": "以上为参考区间，不含物业审批、吊装、夜间施工与特殊工艺；最终以现场测量和材料确认后的报价单为准。",
    }


@app.post("/api/freegen")
def free_generate(request: FreeGenRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    _charge(_client(x_client_id), "freegen", request.count)
    items = []
    warning = ""
    reference_image = None
    if request.reference:
        try:
            raw = base64.b64decode(request.reference.split(",", 1)[-1])
            reference_image = storage.load_image(raw)
        except Exception:
            warning = "参考图读取失败，已忽略。"
    for variant in range(request.count):
        try:
            image, source, prompt = freegen.generate(request.prompt, request.style, request.ratio, request.brand, variant, reference_image)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if request.count > 1 and source == "ai":
            warning = "图像服务通常一次只返回一张；其余方向使用本地构图补足。"
        url = storage.save_image(image, "freegen")
        items.append({"image": url, "width": image.width, "height": image.height, "source": source, "prompt": prompt})
    storage.remember("freegen", {"brand": request.brand, "image": items[0]["image"], "prompt": request.prompt[:120], "count": len(items)})
    return {"items": items, "warning": warning}


@app.post("/api/space/compose")
async def compose_space(file: UploadFile = File(...), space: str = Form("lobby"), lighting: str = Form("day"), x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    image = await _image(file)
    if space not in render_space.ROOM_BUILDERS:
        raise HTTPException(status_code=400, detail="不支持的空间类型")
    _charge(_client(x_client_id), "space")
    try:
        rendered = render_space.compose_wall(image, space, lighting)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="空间合成失败：{}".format(str(exc)[:200])) from exc
    url = storage.save_image(rendered, "space")
    storage.remember("space", {"space": space, "lighting": lighting, "image": url})
    return {"image": url, "width": rendered.width, "height": rendered.height}


@app.post("/api/store/render")
async def render_store(
    file: Optional[UploadFile] = File(None),
    brand: str = Form("山岚茶铺"),
    style: str = Form("奶茶"),
    industry: str = Form("餐饮"),
    extra: str = Form(""),
    use_ai: bool = Form(False),
    x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id"),
):
    floorplan = await _image(file) if file is not None else None
    _charge(_client(x_client_id), "store")
    rendered = store.render_store(brand, style, industry, extra, floorplan)
    source = "local"
    if use_ai and config.image_ready():
        try:
            rendered = providers.image_edit(rendered, "保持空间结构，做成真实感更强的店铺装修效果图，暖色灯光，干净整洁，不改变品牌文字「{}」。".format(brand))
            source = "ai"
        except providers.ProviderError:
            source = "local"
    url = storage.save_image(rendered, "store")
    storage.remember("store", {"brand": brand, "image": url, "style": style})
    return {"image": url, "width": rendered.width, "height": rendered.height, "source": source}


@app.post("/api/model3d")
async def to_3d(file: UploadFile = File(...), brand: str = Form(""), strength: float = Form(1.0), x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    image = await _image(file)
    _charge(_client(x_client_id), "model3d")
    result = model3d.convert(image, brand, strength)
    storage.ensure()
    name = "model-" + uuid.uuid4().hex[:10]
    safe = "".join(ch for ch in (brand or "model") if ch.isalnum()) or "model"
    (storage.OUT / (name + ".obj")).write_text(result["obj"].replace(result["name"], name), encoding="utf-8")
    (storage.OUT / (name + ".mtl")).write_text(result["mtl"].replace(result["name"], name), encoding="utf-8")
    result["texture"].save(storage.OUT / (name + ".png"), "PNG")
    preview_url = storage.save_image(result["preview"], "model")
    storage.remember("model3d", {"brand": brand, "image": preview_url})
    return {
        "preview": preview_url,
        "obj": "/outputs/" + name + ".obj",
        "mtl": "/outputs/" + name + ".mtl",
        "texture": "/outputs/" + name + ".png",
        "name": name,
        "note": "高度场由画面明暗估算，OBJ 可直接导入 Blender、C4D 或 3ds Max 查看，不替代精细建模。",
    }


@app.post("/api/tools/{tool_id}")
async def run_image_tool(
    tool_id: str,
    file: UploadFile = File(...),
    second: Optional[UploadFile] = File(None),
    third: Optional[UploadFile] = File(None),
    fourth: Optional[UploadFile] = File(None),
    color: str = Form(""),
    width: int = Form(0),
    height: int = Form(0),
    mode: str = Form(""),
    instruction: str = Form(""),
    ratio: float = Form(0.0),
    region: str = Form(""),
    x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id"),
):
    if tool_id not in image_ops.TOOL_NAMES:
        raise HTTPException(status_code=404, detail="没有这个图片工具")
    _charge(_client(x_client_id), "tool")
    image = await _image(file)
    extras = []
    for item in (second, third, fourth):
        if item is not None:
            extras.append(await _image(item))
    second_image = extras[0] if extras else None
    try:
        result = image_ops.run_tool(tool_id, image, second_image, color, width, height, mode, instruction, ratio, region, extras[1:])
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=422, detail="图片处理失败：{}".format(str(exc)[:200])) from exc
    output = {"tool": tool_id}
    images = []
    if hasattr(result, "save"):
        output["image"] = storage.save_image(result, "tool")
        output["width"], output["height"] = result.size
        images.append({"image": output["image"], "width": result.width, "height": result.height})
    elif isinstance(result, dict):
        image_result = result.get("image")
        if image_result is not None and hasattr(image_result, "save"):
            output["image"] = storage.save_image(image_result, "tool")
            output["width"], output["height"] = image_result.size
            images.append({"image": output["image"], "width": image_result.width, "height": image_result.height})
        for extra_image in result.get("images", []) or []:
            url = storage.save_image(extra_image, "tool")
            images.append({"image": url, "width": extra_image.width, "height": extra_image.height})
        output.update({key: value for key, value in result.items() if key not in ("image", "images")})
    if images:
        output["images"] = images
        output.setdefault("image", images[0]["image"])
        output.setdefault("width", images[0]["width"])
        output.setdefault("height", images[0]["height"])
    storage.remember("tool", {"tool": tool_id, "image": output.get("image", ""), "analysis": output.get("data", {})})
    return output


@app.post("/api/vectorize")
async def vectorize_image(file: UploadFile = File(...), colors: int = Form(8), mode: str = Form("layers"), x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    image = await _image(file)
    _charge(_client(x_client_id), "vector")
    try:
        if mode == "line":
            svg, count = vectorize.vectorize_line(image)
            url = storage.save_text(svg, "vector", "svg")
            storage.remember("vector", {"image": url, "paths": count})
            return {"svg": url, "paths": count, "mode": "line", "colors": [], "layers": []}
        svg, count, layers = vectorize.vectorize_layers(image, colors)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    url = storage.save_text(svg, "vector", "svg")
    for layer in layers:
        layer["svg"] = storage.save_text(layer["svg"], "layer", "svg")
    storage.remember("vector", {"image": url, "paths": count})
    return {
        "svg": url,
        "paths": count,
        "mode": "layers",
        "colors": [layer["color"] for layer in layers],
        "layers": layers,
    }


@app.post("/api/upscale")
async def upscale_image(file: UploadFile = File(...), scale: int = Form(2), x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    image = await _image(file)
    _charge(_client(x_client_id), "upscale")
    try:
        result, source = upscale.upscale(image, scale)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="高清处理失败：{}".format(str(exc)[:180])) from exc
    url = storage.save_image(result, "upscale")
    storage.remember("upscale", {"image": url, "source": source})
    return {"image": url, "width": result.width, "height": result.height, "original": {"width": image.width, "height": image.height}, "source": source}


@app.post("/api/video/generate")
def generate_video(request: VideoRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    _charge(_client(x_client_id), "video")
    try:
        result = video.generate(request.kind, request.brand, request.prompt, request.duration)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    frames = [storage.save_image(frame, "frame") for frame in result["frames"]]
    gif = storage.save_bytes(result["gif"], "video", "gif")
    storage.remember("video", {"kind": request.kind, "brand": request.brand, "image": frames[0]})
    return {
        "frames": frames,
        "gif": gif,
        "storyboard": result["storyboard"],
        "name": result["name"],
        "kind": result["kind"],
        "note": "当前为本地分镜与动态预览（GIF）。配置视频服务后，可替换为真实视频生成接口。",
    }


@app.post("/api/growth/copy")
def create_copy(request: CopyRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    _charge(_client(x_client_id), "copy")
    result = growth.make_copy(**request.model_dump())
    storage.remember("copy", {"brand": request.brand, "industry": request.industry})
    return result


@app.post("/api/growth/lead-plan")
def create_lead_plan(request: LeadRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    _charge(_client(x_client_id), "lead")
    result = growth.make_lead_plan(**request.model_dump())
    storage.remember("lead_plan", {"industry": request.industry, "city": request.city})
    return result


@app.post("/api/growth/geo-plan")
def create_geo_plan(request: GeoRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    _charge(_client(x_client_id), "geo")
    result = growth.geo_plan(**request.model_dump())
    storage.remember("geo_plan", {"brand": request.brand, "industry": request.industry})
    return result


@app.post("/api/agent")
def chat_agent(request: AgentRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    _charge(_client(x_client_id), "agent")
    try:
        result = agent.respond(request.message, request.context)
        storage.remember("agent", {"message": request.message[:160], "tools": [item.get("name") for item in result.get("tool_calls", [])]})
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/billing")
def billing_info(x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    return billing.payload(_client(x_client_id))


@app.get("/api/billing/orders")
def billing_orders(limit: int = 20, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    return {"items": billing.list_orders(_client(x_client_id), limit)}


@app.post("/api/billing/order")
def billing_order(request: OrderRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    try:
        order = billing.create_order(_client(x_client_id), request.item_id, request.cycle)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "order": order,
        "pay_hint": "演示环境：点击「模拟支付成功」即可完成闭环，不会产生真实扣款。",
        "channels": ["微信支付", "支付宝", "对公转账"],
    }


@app.post("/api/billing/pay")
def billing_pay(request: PayRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    try:
        order = billing.pay_order(request.order_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"order": order, "billing": billing.payload(_client(x_client_id))}


@app.post("/api/billing/redeem")
def billing_redeem(request: RedeemRequest, x_client_id: Optional[str] = Header(default=None, alias="X-Client-Id")):
    try:
        row = billing.redeem(_client(x_client_id), request.code)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"credits": row["credits"], "billing": billing.payload(_client(x_client_id))}


@app.get("/api/history")
def get_history(limit: int = 20):
    return {"items": storage.recent(limit)}


@app.get("/api/download/{filename}")
def download(filename: str):
    path = (storage.OUT / Path(filename).name).resolve()
    if path.parent != storage.OUT.resolve() or not path.is_file():
        raise HTTPException(status_code=404, detail="文件不存在")
    media = (
        "image/png" if path.suffix.lower() == ".png"
        else "image/svg+xml" if path.suffix.lower() == ".svg"
        else "image/gif" if path.suffix.lower() == ".gif"
        else "text/plain" if path.suffix.lower() in (".obj", ".mtl")
        else "application/octet-stream"
    )
    return FileResponse(path, media_type=media, filename=path.name)
