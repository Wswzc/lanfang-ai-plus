"""平台扩展能力的接口冒烟测试（无需外部密钥）。"""

import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import showcase, storage
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    for name in ("IMAGE_API_KEY", "LLM_API_KEY", "OPENAI_API_KEY", "UPSCALE_API_KEY", "UPSCALE_API_BASE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(storage, "DATA", tmp_path)
    monkeypatch.setattr(storage, "OUT", tmp_path / "outputs")
    monkeypatch.setattr(storage, "HISTORY", tmp_path / "history.jsonl")
    monkeypatch.setattr(showcase, "CACHE", tmp_path / "showcase")
    storage.ensure()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_png():
    image = Image.new("RGB", (320, 240), (36, 92, 180))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def test_catalog_and_showcase(client):
    meta = client.get("/api/meta").json()
    assert len(meta["categories"]) == 8
    assert len(meta["features"]) >= 37
    assert len(meta["tools"]) >= 26
    assert len(meta["videos"]) == 4
    assert len(meta["featured"]) == 8

    preview = client.get("/api/showcase/culture_wall.png?width=480")
    assert preview.status_code == 200
    assert preview.headers["content-type"] == "image/png"
    assert len(preview.content) > 2000


def test_more_design_scenes(client):
    assert client.post("/api/design/generate", json={"scene": "menu", "brand": "茶单", "variants": 1}).status_code == 200
    assert client.post("/api/design/generate", json={"scene": "relief_wall", "brand": "书院", "variants": 1}).status_code == 200
    assert client.post("/api/design/generate", json={"scene": "travel_poster", "brand": "山海", "variants": 1}).status_code == 200

    quote = client.post("/api/design/quote", json={"area": 8, "material": "铝单板", "complexity": "复杂", "install": True})
    assert quote.status_code == 200
    assert quote.json()["high"] >= quote.json()["low"] > 0


def test_tools_layers_and_upscale(client, sample_png):
    files = {"file": ("sample.png", sample_png, "image/png")}
    sizes = client.post("/api/tools/multi_size", files=files)
    collage = client.post("/api/tools/collage", files={"file": ("a.png", sample_png, "image/png"), "second": ("b.png", sample_png, "image/png")})
    vector = client.post("/api/vectorize", files=files, data={"colors": "6", "mode": "layers"})
    upscale = client.post("/api/upscale", files=files, data={"scale": "2"})

    assert sizes.status_code == 200 and len(sizes.json()["images"]) == 5
    assert collage.status_code == 200 and collage.json()["width"] > 0
    assert vector.status_code == 200 and vector.json()["layers"]
    assert all(layer["svg"].startswith("/outputs/") for layer in vector.json()["layers"])
    assert upscale.status_code == 200
    assert upscale.json()["width"] == 640


def test_space_store_and_model3d(client, sample_png):
    files = {"file": ("sample.png", sample_png, "image/png")}
    store = client.post("/api/store/render", data={"brand": "测试茶铺", "style": "奶茶", "industry": "餐饮"})
    model = client.post("/api/model3d", files=files, data={"brand": "测试", "strength": "1"})
    space = client.post("/api/space/compose", files=files, data={"space": "lobby", "lighting": "day"})

    assert store.status_code == 200 and store.json()["image"].startswith("/outputs/")
    assert model.status_code == 200
    assert model.json()["obj"].endswith(".obj") and model.json()["texture"].endswith(".png")
    obj = client.get("/api/download/" + model.json()["obj"].rsplit("/", 1)[-1])
    assert obj.status_code == 200 and b"v " in obj.content
    assert space.status_code == 200


def test_freegen_video_geo_and_agent(client):
    freegen = client.post("/api/freegen", json={"prompt": "蓝紫渐变广告视觉", "style": "科技", "ratio": "4:3", "count": 2})
    video = client.post("/api/video/generate", json={"kind": "digital_human", "brand": "测试", "prompt": "新品", "duration": 15})
    geo = client.post("/api/growth/geo-plan", json={"brand": "测试设计", "city": "杭州"})
    chat = client.post("/api/agent", json={"message": "帮我为测试茶铺做一版门头提案", "context": {"brand": "测试茶铺"}})

    assert freegen.status_code == 200 and len(freegen.json()["items"]) == 2
    assert video.status_code == 200 and len(video.json()["frames"]) == 4 and video.json()["storyboard"]
    assert geo.status_code == 200 and geo.json()["faqs"] and geo.json()["json_ld"]
    assert chat.status_code == 200
    assert chat.json()["tool_calls"] and chat.json()["tool_calls"][0]["name"] == "generate_design"
