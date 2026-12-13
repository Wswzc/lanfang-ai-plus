"""订阅、积分与演示订单。

这里只实现产品侧的账户、套餐、积分与订单闭环，支付为演示流程：
下单后由前端触发 /api/billing/pay 标记已支付，不产生真实扣款。
接入真实支付时，只需在支付平台回调里调用 pay_order 即可。
"""

from __future__ import annotations

import json
import secrets
import threading
import time
from typing import Any

from app import storage

_lock = threading.Lock()

FREE_CREDITS = 500

PLANS: list[dict[str, Any]] = [
    {
        "id": "free",
        "name": "体验版",
        "tagline": "先跑通一版能交差的方案",
        "price": 0,
        "price_year": 0,
        "credits": FREE_CREDITS,
        "seats": 1,
        "accent": "#7C8AA0",
        "features": [
            "37 类场景本地渲染",
            "26 个图片处理工具",
            "历史作品与源文件下载",
            "单人席位",
        ],
    },
    {
        "id": "pro",
        "name": "专业版",
        "tagline": "广告店日常出稿，一个客户就回本",
        "price": 99,
        "price_year": 999,
        "credits": 1500,
        "seats": 1,
        "accent": "#165DFF",
        "highlight": True,
        "features": [
            "每月 1500 积分（约 180 张提案图）",
            "真实 AI 生图、扩图与材质效果",
            "视频分镜、3D 高度场与矢量化",
            "商用授权（自有与客户交付项目）",
            "工作日微信答疑",
        ],
    },
    {
        "id": "studio",
        "name": "工作室版",
        "tagline": "多人协作与批量交付",
        "price": 299,
        "price_year": 2999,
        "credits": 6000,
        "seats": 3,
        "accent": "#6760FD",
        "features": [
            "每月 6000 积分（约 720 张提案图）",
            "3 个协作席位，共用积分池",
            "品牌资产与固定文案库",
            "批量尺寸导出与拼图交付",
            "生成优先队列",
        ],
    },
    {
        "id": "enterprise",
        "name": "企业定制",
        "tagline": "私有化部署与 API 接入",
        "price": 0,
        "price_year": 0,
        "credits": 0,
        "seats": 0,
        "accent": "#0E1B33",
        "custom": True,
        "features": [
            "私有化部署，数据不出内网",
            "品牌风格模型微调",
            "开放 API、批量任务与回调",
            "专属客户成功与培训",
        ],
    },
]

PACKS: list[dict[str, Any]] = [
    {"id": "pack-s", "name": "加油包 · 500", "credits": 500, "price": 39},
    {"id": "pack-m", "name": "加油包 · 2000", "credits": 2000, "price": 129},
    {"id": "pack-l", "name": "加油包 · 6000", "credits": 6000, "price": 329},
]

# 各动作的积分消耗。真实图像模型成本高的动作用高积分，纯本地算法动作低积分。
COSTS: dict[str, int] = {
    "design": 2,
    "freegen": 8,
    "space": 3,
    "store": 4,
    "model3d": 5,
    "video": 8,
    "vector": 2,
    "upscale": 2,
    "tool": 1,
    "copy": 1,
    "lead": 1,
    "geo": 2,
    "agent": 1,
}

REDEEM_CODES: dict[str, dict[str, Any]] = {
    "LANFANG-2026": {"credits": 500, "note": "新客体验码"},
    "ADPRO-1000": {"credits": 1000, "note": "广告店合作码"},
}


class InsufficientCredits(Exception):
    """积分不足。由接口层转成 402 让前端弹升级窗。"""

    def __init__(self, cost: int, balance: int, action: str):
        super().__init__("积分不足")
        self.cost = cost
        self.balance = balance
        self.action = action


def _data_dir():
    path = storage.DATA
    path.mkdir(parents=True, exist_ok=True)
    return path


def _accounts_path():
    return _data_dir() / "accounts.json"


def _orders_path():
    return _data_dir() / "orders.json"


def _read(path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write(path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def _now() -> int:
    return int(time.time())


def _new_account(client: str) -> dict[str, Any]:
    return {
        "client": client,
        "plan": "free",
        "credits": FREE_CREDITS,
        "seats": 1,
        "created_at": _now(),
        "updated_at": _now(),
        "spent": 0,
        "recharged": 0,
        "redeemed": [],
        "ledger": [],
    }


def account(client: str) -> dict[str, Any]:
    client = (client or "guest")[:64]
    with _lock:
        rows = _read(_accounts_path())
        row = rows.get(client)
        if not row:
            row = _new_account(client)
            rows[client] = row
            _write(_accounts_path(), rows)
        return row


def _touch(row: dict[str, Any], entry: dict[str, Any]) -> None:
    row["updated_at"] = _now()
    ledger = row.setdefault("ledger", [])
    ledger.append(dict(entry, at=_now()))
    row["ledger"] = ledger[-40:]


def charge(client: str, action: str, units: int = 1) -> int:
    cost = COSTS.get(action, 1) * max(1, units)
    client = (client or "guest")[:64]
    with _lock:
        rows = _read(_accounts_path())
        row = rows.get(client) or _new_account(client)
        if row["credits"] < cost:
            rows[client] = row
            _write(_accounts_path(), rows)
            raise InsufficientCredits(cost, row["credits"], action)
        row["credits"] -= cost
        row["spent"] = row.get("spent", 0) + cost
        _touch(row, {"type": "spend", "action": action, "cost": cost})
        rows[client] = row
        _write(_accounts_path(), rows)
        return cost


def grant(client: str, credits: int, note: str = "充值") -> dict[str, Any]:
    client = (client or "guest")[:64]
    with _lock:
        rows = _read(_accounts_path())
        row = rows.get(client) or _new_account(client)
        row["credits"] += int(credits)
        row["recharged"] = row.get("recharged", 0) + int(credits)
        _touch(row, {"type": "grant", "credits": int(credits), "note": note})
        rows[client] = row
        _write(_accounts_path(), rows)
        return row


def plan_by_id(plan_id: str) -> dict[str, Any] | None:
    return next((item for item in PLANS if item["id"] == plan_id), None)


def pack_by_id(pack_id: str) -> dict[str, Any] | None:
    return next((item for item in PACKS if item["id"] == pack_id), None)


def create_order(client: str, item_id: str, cycle: str = "month") -> dict[str, Any]:
    client = (client or "guest")[:64]
    plan = plan_by_id(item_id)
    pack = pack_by_id(item_id)
    if plan is None and pack is None:
        raise ValueError("没有这个套餐")
    if plan and plan.get("custom"):
        raise ValueError("企业定制请通过商务沟通")
    if plan:
        if plan["price"] == 0:
            raise ValueError("体验版无需下单")
        amount = plan["price"] if cycle != "year" else plan["price_year"]
        name = "{} · {}".format(plan["name"], "年付" if cycle == "year" else "月付")
        credits = plan["credits"] * (12 if cycle == "year" else 1)
        kind = "plan"
        item = plan
    else:
        amount = pack["price"]
        name = pack["name"]
        credits = pack["credits"]
        kind = "pack"
        item = pack
    order = {
        "id": "LF" + time.strftime("%Y%m%d") + secrets.token_hex(3).upper(),
        "client": client,
        "kind": kind,
        "item_id": item_id,
        "name": name,
        "cycle": cycle,
        "amount": amount,
        "credits": credits,
        "status": "pending",
        "created_at": _now(),
    }
    with _lock:
        orders = _read(_orders_path())
        orders[order["id"]] = order
        _write(_orders_path(), orders)
    return order


def pay_order(order_id: str) -> dict[str, Any]:
    with _lock:
        orders = _read(_orders_path())
        order = orders.get(order_id)
        if not order:
            raise ValueError("订单不存在")
        if order["status"] == "paid":
            return order
        order["status"] = "paid"
        order["paid_at"] = _now()
        orders[order_id] = order
        _write(_orders_path(), orders)
    client = order["client"]
    if order["kind"] == "plan":
        plan = plan_by_id(order["item_id"])
        if plan:
            with _lock:
                rows = _read(_accounts_path())
                row = rows.get(client) or _new_account(client)
                row["plan"] = plan["id"]
                row["seats"] = max(1, plan["seats"])
                row["credits"] += order["credits"]
                row["recharged"] = row.get("recharged", 0) + order["credits"]
                _touch(row, {"type": "subscribe", "plan": plan["id"], "credits": order["credits"]})
                rows[client] = row
                _write(_accounts_path(), rows)
    else:
        grant(client, order["credits"], order["name"])
    return order


def list_orders(client: str, limit: int = 20) -> list[dict[str, Any]]:
    client = (client or "guest")[:64]
    orders = _read(_orders_path())
    rows = [row for row in orders.values() if row.get("client") == client]
    rows.sort(key=lambda item: item.get("created_at", 0), reverse=True)
    return rows[: max(1, min(limit, 50))]


def redeem(client: str, code: str) -> dict[str, Any]:
    code = (code or "").strip().upper()
    item = REDEEM_CODES.get(code)
    if not item:
        raise ValueError("兑换码无效或已过期")
    client = (client or "guest")[:64]
    row = account(client)
    if code in row.get("redeemed", []):
        raise ValueError("这个兑换码已经用过了")
    with _lock:
        rows = _read(_accounts_path())
        current = rows.get(client) or _new_account(client)
        current["credits"] += item["credits"]
        current.setdefault("redeemed", []).append(code)
        _touch(current, {"type": "redeem", "code": code, "credits": item["credits"]})
        rows[client] = current
        _write(_accounts_path(), rows)
        return current


def payload(client: str) -> dict[str, Any]:
    row = account(client)
    return {
        "account": {
            "client": row["client"],
            "plan": row["plan"],
            "plan_name": (plan_by_id(row["plan"]) or {}).get("name", "体验版"),
            "credits": row["credits"],
            "seats": row.get("seats", 1),
            "spent": row.get("spent", 0),
            "recharged": row.get("recharged", 0),
        },
        "plans": PLANS,
        "packs": PACKS,
        "costs": COSTS,
        "free_credits": FREE_CREDITS,
        "orders": list_orders(client),
        "demo_payment": True,
        "pay_channels": ["微信支付", "支付宝", "对公转账"],
    }
