"""订阅、积分与演示订单的接口测试。"""

import pytest
from fastapi.testclient import TestClient

from app import billing, showcase, storage
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    for name in ("IMAGE_API_KEY", "LLM_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(storage, "DATA", tmp_path)
    monkeypatch.setattr(storage, "OUT", tmp_path / "outputs")
    monkeypatch.setattr(storage, "HISTORY", tmp_path / "history.jsonl")
    monkeypatch.setattr(showcase, "CACHE", tmp_path / "showcase")
    storage.ensure()
    with TestClient(app) as test_client:
        yield test_client


HEADER = {"X-Client-Id": "test-shop"}


def test_billing_plans_and_account(client):
    data = client.get("/api/billing", headers=HEADER).json()
    assert data["account"]["credits"] == data["free_credits"]
    assert data["account"]["plan"] == "free"
    assert len(data["plans"]) == 4
    assert len(data["packs"]) == 3
    assert data["costs"]["freegen"] > data["costs"]["tool"]
    assert data["demo_payment"] is True


def test_order_pay_and_redeem(client):
    order = client.post("/api/billing/order", json={"item_id": "pro", "cycle": "month"}, headers=HEADER)
    assert order.status_code == 200
    payload = order.json()["order"]
    assert payload["amount"] == 99
    assert payload["status"] == "pending"

    paid = client.post("/api/billing/pay", json={"order_id": payload["id"]}, headers=HEADER)
    assert paid.status_code == 200
    account = paid.json()["billing"]["account"]
    assert account["plan"] == "pro"
    assert account["credits"] == 500 + 1500

    redeemed = client.post("/api/billing/redeem", json={"code": "LANFANG-2026"}, headers=HEADER)
    assert redeemed.status_code == 200
    again = client.post("/api/billing/redeem", json={"code": "LANFANG-2026"}, headers=HEADER)
    assert again.status_code == 400


def test_year_cycle_and_invalid_item(client):
    year = client.post("/api/billing/order", json={"item_id": "studio", "cycle": "year"}, headers=HEADER)
    assert year.status_code == 200
    assert year.json()["order"]["amount"] == 2999
    assert year.json()["order"]["credits"] == 6000 * 12

    bad = client.post("/api/billing/order", json={"item_id": "nope"}, headers=HEADER)
    assert bad.status_code == 400


def test_insufficient_credits_returns_402(client):
    billing.grant("test-shop", -500, "测试清零")
    response = client.post("/api/freegen", json={"prompt": "测试额度不足", "count": 1}, headers=HEADER)
    assert response.status_code == 402
    detail = response.json()["detail"]
    assert detail["code"] == "insufficient_credits"
    assert detail["cost"] == billing.COSTS["freegen"]


def test_generation_deducts_credits(client):
    before = client.get("/api/billing", headers=HEADER).json()["account"]["credits"]
    created = client.post("/api/video/generate", json={"kind": "digital_human", "brand": "岚坊"}, headers=HEADER)
    assert created.status_code == 200
    after = client.get("/api/billing", headers=HEADER).json()["account"]["credits"]
    assert before - after == billing.COSTS["video"]
