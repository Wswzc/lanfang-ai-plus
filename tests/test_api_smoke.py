import io
import base64

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import agent, config, providers, storage
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    for name in (
        "IMAGE_API_KEY",
        "LLM_API_KEY",
        "OPENAI_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(storage, "OUT", tmp_path / "outputs")
    monkeypatch.setattr(storage, "HISTORY", tmp_path / "history.jsonl")
    storage.ensure()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_png():
    image = Image.new("RGB", (240, 160), (220, 150, 90))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def test_home_health_and_metadata(client):
    home = client.get("/")
    health = client.get("/api/health")
    metadata = client.get("/api/meta")

    assert home.status_code == 200
    assert "岚坊" in home.text
    assert health.json()["mode"] == "local"
    assert health.json()["providers"] == {"image": False, "chat": False}
    assert len(metadata.json()["scenes"]) >= 5


def test_local_design_generation_and_download(client):
    response = client.post(
        "/api/design/generate",
        json={"scene": "storefront", "brand": "测试茶铺", "variants": 1},
    )

    assert response.status_code == 200
    result = response.json()["items"][0]
    assert result["source"] == "local"
    assert result["width"] > 0 and result["height"] > 0
    filename = result["image"].rsplit("/", 1)[-1]
    download = client.get("/api/download/" + filename)
    assert download.status_code == 200
    assert download.headers["content-type"] == "image/png"


def test_upload_tools_and_vectorize(client, sample_png):
    resized = client.post(
        "/api/tools/resize",
        files={"file": ("sample.png", sample_png, "image/png")},
        data={"width": "120", "height": "80"},
    )
    vector = client.post(
        "/api/vectorize",
        files={"file": ("sample.png", sample_png, "image/png")},
        data={"colors": "4"},
    )

    assert resized.status_code == 200
    assert (resized.json()["width"], resized.json()["height"]) == (120, 80)
    assert vector.status_code == 200
    assert vector.json()["paths"] > 0


def test_growth_and_agent_local_fallback(client):
    copy = client.post("/api/growth/copy", json={"brand": "山风茶铺"})
    plan = client.post("/api/growth/lead-plan", json={"city": "杭州"})
    agent = client.post("/api/agent", json={"message": "帮我写一段门头宣传文案"})

    assert copy.status_code == 200 and copy.json()
    assert plan.status_code == 200 and plan.json()
    assert agent.status_code == 200 and agent.json().get("reply")


def test_bad_scene_and_bad_upload_are_rejected(client):
    scene = client.post(
        "/api/design/generate", json={"scene": "not-a-scene", "brand": "测试"}
    )
    upload = client.post(
        "/api/tools/resize",
        files={"file": ("broken.png", b"not an image", "image/png")},
        data={"width": "120", "height": "80"},
    )

    assert scene.status_code == 400
    assert upload.status_code == 400


def test_gpt_image_request_uses_supported_payload(monkeypatch, sample_png):
    calls = []
    response = providers.httpx.Response(
        200,
        json={"data": [{"b64_json": base64.b64encode(sample_png).decode("ascii")}]},
        request=providers.httpx.Request("POST", "https://api.example.test/v1/images/generations"),
    )

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return response

    monkeypatch.setattr(providers.httpx, "post", fake_post)
    monkeypatch.setattr(config, "image_ready", lambda: True)
    monkeypatch.setattr(config, "image_key", lambda: "test-key")

    image = providers.image_generate("A small storefront concept")

    assert image.size == (240, 160)
    assert len(calls) == 1
    assert "response_format" not in calls[0][1]["json"]


def test_agent_returns_tool_results_for_a_final_model_response(monkeypatch):
    requests = []
    monkeypatch.setattr(config, "llm_ready", lambda: True)

    def fake_chat_with_tools(messages, tools):
        requests.append([dict(item) for item in messages])
        if len(requests) == 1:
            return {
                "tool_calls": [{
                    "id": "call_copy_1",
                    "function": {
                        "name": "make_marketing_copy",
                        "arguments": '{"brand":"测试茶铺","industry":"茶饮"}',
                    },
                }],
            }
        return {"content": "文案已生成，结果可在下方编辑。", "tool_calls": []}

    monkeypatch.setattr(providers, "chat_with_tools", fake_chat_with_tools)
    result = agent.respond("帮我写茶铺文案")

    assert result["source"] == "ai"
    assert result["reply"] == "文案已生成，结果可在下方编辑。"
    assert result["tool_calls"][0]["name"] == "make_marketing_copy"
    assert requests[1][-1]["role"] == "tool"
    assert requests[1][-1]["tool_call_id"] == "call_copy_1"
    assert "headlines" in requests[1][-1]["content"]
