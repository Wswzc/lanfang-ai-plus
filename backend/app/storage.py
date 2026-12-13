"""图片与历史记录落盘。"""

from __future__ import annotations

import io
import json
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageOps

DATA = Path(__file__).resolve().parents[1] / "data"
OUT = DATA / "outputs"
HISTORY = DATA / "history.jsonl"
_lock = threading.Lock()
MAX_BYTES = 15 * 1024 * 1024


def ensure() -> None:
    OUT.mkdir(parents=True, exist_ok=True)


def is_svg(data: bytes, filename: str) -> bool:
    if (filename or "").lower().endswith(".svg"):
        return True
    head = data[:300].lstrip().lower()
    return head.startswith(b"<svg") or head.startswith(b"<?xml") and b"<svg" in data[:800].lower()


def load_image(data: bytes) -> Image.Image:
    if len(data) > MAX_BYTES:
        raise ValueError("图片超过 15MB")
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except Exception as exc:
        raise ValueError("无法读取这张图片，请换 PNG、JPG 或 WEBP") from exc
    image = ImageOps.exif_transpose(image)
    if image.mode == "P" or image.mode == "LA":
        image = image.convert("RGBA")
    elif image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGB")
    if max(image.size) > 4096:
        image.thumbnail((4096, 4096), Image.Resampling.LANCZOS)
    return image


def save_image(image: Image.Image, prefix: str = "img") -> str:
    ensure()
    name = "{}-{}.png".format(prefix, uuid.uuid4().hex[:12])
    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA")
    image.save(OUT / name, "PNG")
    return "/outputs/" + name


def save_text(text: str, prefix: str, ext: str) -> str:
    ensure()
    name = "{}-{}.{}".format(prefix, uuid.uuid4().hex[:12], ext)
    (OUT / name).write_text(text, encoding="utf-8")
    return "/outputs/" + name


def save_bytes(data: bytes, prefix: str, ext: str) -> str:
    ensure()
    name = "{}-{}.{}".format(prefix, uuid.uuid4().hex[:12], ext)
    (OUT / name).write_bytes(data)
    return "/outputs/" + name


def remember(kind: str, payload: dict) -> None:
    ensure()
    record = {
        "id": uuid.uuid4().hex[:12],
        "kind": kind,
        "at": datetime.now(timezone.utc).isoformat(),
    }
    record.update(payload)
    line = json.dumps(record, ensure_ascii=False)
    with _lock:
        rows: list[str] = []
        if HISTORY.is_file():
            rows = HISTORY.read_text(encoding="utf-8").splitlines()[-199:]
        rows.append(line)
        HISTORY.write_text("\n".join(rows) + "\n", encoding="utf-8")


def recent(limit: int = 12) -> list[dict]:
    if not HISTORY.is_file():
        return []
    rows = []
    for line in HISTORY.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return list(reversed(rows[-max(1, min(limit, 50)):]))


ensure()
