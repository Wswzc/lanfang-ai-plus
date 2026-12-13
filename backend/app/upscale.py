"""图片高清放大：优先调用可配置的超分服务，否则本地锐化放大。"""

from __future__ import annotations

import base64
import io

import cv2
import httpx
import numpy as np
from PIL import Image

from app import config


def _local(image: Image.Image, scale: int) -> Image.Image:
    image = image.convert("RGB")
    target = (min(image.width * scale, 4096), min(image.height * scale, 4096))
    rgb = np.array(image)
    enlarged = cv2.resize(rgb, target, interpolation=cv2.INTER_LANCZOS4)
    # 轻度边缘保留 + 非锐化掩模，让放大后的文字和轮廓更清楚。
    smooth = cv2.bilateralFilter(enlarged, 5, 28, 28)
    sharp = cv2.addWeighted(enlarged, 1.45, smooth, -0.45, 0)
    blur = cv2.GaussianBlur(sharp, (0, 0), 1.1)
    detail = cv2.addWeighted(sharp, 1.35, blur, -0.35, 0)
    return Image.fromarray(np.clip(detail, 0, 255).astype(np.uint8), "RGB")


def _remote(image: Image.Image, scale: int) -> Image.Image | None:
    if not config.upscale_ready():
        return None
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, format="PNG")
    try:
        response = httpx.post(
            config.upscale_base().rstrip("/") + "/upscale",
            headers={"Authorization": "Bearer " + config.upscale_key()},
            json={"image": base64.b64encode(buffer.getvalue()).decode("ascii"), "scale": scale},
            timeout=180,
        )
        response.raise_for_status()
        payload = response.json()
        raw = None
        if payload.get("image"):
            raw = base64.b64decode(payload["image"])
        elif payload.get("b64_json"):
            raw = base64.b64decode(payload["b64_json"])
        elif payload.get("url"):
            raw = httpx.get(payload["url"], timeout=90, follow_redirects=True).content
        if raw:
            result = Image.open(io.BytesIO(raw))
            result.load()
            return result.convert("RGB")
    except Exception:
        return None
    return None


def upscale(image: Image.Image, scale: int = 2) -> tuple[Image.Image, str]:
    scale = max(2, min(4, int(scale)))
    remote = _remote(image, scale)
    if remote is not None:
        return remote, "ai"
    return _local(image, scale), "local"
