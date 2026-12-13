"""自由创作生图：有图像服务时调用，否则生成本地抽象视觉稿。"""

from __future__ import annotations

import hashlib
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from app import config, fonts, providers

RATIO_SIZES = {
    "1:1": (1024, 1024),
    "4:3": (1200, 900),
    "3:4": (900, 1200),
    "16:9": (1400, 788),
    "9:16": (788, 1400),
}

PALETTES = {
    "科技": [(10, 22, 46), (26, 64, 122), (0, 214, 255), (126, 108, 255)],
    "国潮": [(52, 16, 18), (146, 32, 30), (238, 178, 76), (255, 244, 220)],
    "极简": [(246, 246, 242), (206, 206, 200), (36, 36, 36), (162, 162, 156)],
    "轻奢": [(38, 30, 26), (108, 78, 58), (196, 158, 104), (246, 236, 220)],
    "清新": [(232, 246, 240), (126, 196, 176), (34, 120, 96), (250, 250, 244)],
    "复古": [(58, 38, 28), (146, 78, 44), (208, 166, 98), (240, 224, 196)],
    "童趣": [(255, 246, 232), (248, 186, 86), (232, 96, 72), (72, 56, 44)],
    "工业": [(30, 32, 34), (76, 80, 84), (214, 108, 40), (220, 220, 216)],
}


def _rng(prompt: str, style: str, variant: int):
    seed = hashlib.sha256("{}-{}-{}".format(prompt, style, variant).encode("utf-8")).hexdigest()
    return np.random.default_rng(int(seed[:16], 16))


def _palette(style: str, prompt: str) -> list[tuple[int, int, int]]:
    for key, value in PALETTES.items():
        if key in style or key in prompt:
            return value
    return PALETTES["科技"]


def _gradient(size: tuple[int, int], top, bottom) -> Image.Image:
    width, height = size
    fade = np.linspace(0, 1, height, dtype=np.float32)[:, None, None]
    arr = np.array(top, np.float32) * (1 - fade) + np.array(bottom, np.float32) * fade
    return Image.fromarray(np.repeat(arr, width, axis=1).astype(np.uint8), "RGB")


def local_generate(prompt: str, style: str = "科技", ratio: str = "1:1", brand: str = "", variant: int = 0) -> Image.Image:
    size = RATIO_SIZES.get(ratio, RATIO_SIZES["1:1"])
    width, height = size
    palette = _palette(style, prompt)
    rng = _rng(prompt, style, variant)
    dark, mid, accent, light = palette
    image = _gradient(size, dark, mid)
    draw = ImageDraw.Draw(image)

    # 柔和色块
    for _ in range(4):
        r = int(rng.uniform(0.16, 0.42) * min(width, height))
        cx = int(rng.uniform(0, width))
        cy = int(rng.uniform(0, height))
        color = accent if rng.random() > 0.45 else light
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (int(rng.uniform(50, 110)),))
        image = Image.alpha_composite(image.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(r / 3))).convert("RGB")
    draw = ImageDraw.Draw(image)

    # 几何构成
    line_color = light if sum(dark) < 360 else dark
    for _ in range(3):
        x0 = int(rng.uniform(-0.2, 0.9) * width)
        y0 = int(rng.uniform(0.1, 0.8) * height)
        x1 = x0 + int(rng.uniform(0.25, 0.8) * width)
        y1 = y0 + int(rng.uniform(-0.25, 0.35) * height)
        draw.line((x0, y0, x1, y1), fill=line_color, width=max(2, int(min(width, height) * rng.uniform(0.004, 0.012))))
    for _ in range(2):
        r = int(rng.uniform(0.1, 0.3) * min(width, height))
        cx = int(rng.uniform(0.2, 0.8) * width)
        cy = int(rng.uniform(0.2, 0.7) * height)
        draw.arc((cx - r, cy - r, cx + r, cy + r), int(rng.uniform(0, 180)), int(rng.uniform(200, 360)),
                 fill=accent, width=max(3, int(r / 26)))

    # 网格与点阵
    step = max(28, int(min(width, height) / 18))
    dot = max(1, step // 14)
    for gy in range(step, height, step):
        for gx in range(step, width, step):
            if rng.random() > 0.72:
                draw.ellipse((gx - dot, gy - dot, gx + dot, gy + dot), fill=line_color)

    # 关键词排版
    words = [part for part in prompt.replace("，", " ").replace(",", " ").replace("。", " ").split() if part.strip()]
    keywords = " ".join(words[:6]) or "AI 视觉提案"
    title = brand or (words[0][:8] if words else "自由创作")
    margin = int(width * 0.08)
    card_h = int(height * 0.26)
    card = Image.new("RGBA", (width - margin * 2, card_h), (255, 255, 255, 26))
    card_draw = ImageDraw.Draw(card)
    card_draw.rounded_rectangle((0, 0, card.width, card.height), int(card_h * 0.16), fill=(255, 255, 255, 34), outline=(255, 255, 255, 60), width=2)
    image.paste(Image.alpha_composite(image.crop((margin, height - margin - card_h, width - margin, height - margin)).convert("RGBA"), card).convert("RGB"),
                (margin, height - margin - card_h))
    draw = ImageDraw.Draw(image)
    font = fonts.fit_font(draw, title, width - margin * 2 - 80, int(card_h * 0.26), True, 26)
    draw.text((margin + 34, height - margin - card_h + int(card_h * 0.16)), title, font=font, fill=light)
    body_font = fonts.load_font(max(14, int(card_h * 0.1)))
    fonts.draw_wrapped(draw, keywords, body_font, (margin + 34, height - margin - int(card_h * 0.46), width - margin - 34, height - margin - 20), light, 6)
    draw.text((margin + 4, margin), "AI VISUAL · {}".format(style), font=fonts.load_font(max(13, int(width * 0.016))), fill=line_color)
    return image


def compose_reference(art: Image.Image, reference: Image.Image) -> Image.Image:
    """本地模式：把参考图放进画面，作为构图与配色参照。"""
    width, height = art.size
    art = art.convert("RGB")
    ref = reference.convert("RGB")
    ref.thumbnail((int(width * 0.34), int(height * 0.34)), Image.Resampling.LANCZOS)
    pad = max(8, int(width * 0.012))
    box_w, box_h = ref.width + pad * 2, ref.height + pad * 2
    canvas = art.copy()
    draw = ImageDraw.Draw(canvas)
    x = width - box_w - int(width * 0.06)
    y = height - box_h - int(height * 0.22)
    draw.rounded_rectangle((x - 4, y - 4, x + box_w + 4, y + box_h + 4), 10, fill=(255, 255, 255))
    canvas.paste(ref, (x + pad, y + pad))
    draw.text((x, y + box_h + 10), "参考图", font=fonts.load_font(max(12, int(width * 0.014))), fill=(240, 244, 252))
    return canvas


def generate(prompt: str, style: str = "科技", ratio: str = "1:1", brand: str = "", variant: int = 0, reference: Image.Image | None = None) -> tuple[Image.Image, str, str]:
    prompt = (prompt or "").strip()[:600]
    if not prompt:
        raise ValueError("请先描述你想生成的画面")
    if config.image_ready():
        size = {"1:1": "1024x1024", "4:3": "1536x1024", "3:4": "1024x1536", "16:9": "1536x1024", "9:16": "1024x1536"}.get(ratio, "1024x1024")
        full_prompt = "商业广告视觉稿：{}。风格：{}。画面中如出现品牌名，必须写成「{}」。构图完整、可落地、无水印、无乱码。".format(prompt, style, brand or "不出现文字")
        try:
            if reference is not None:
                return providers.image_edit(reference, full_prompt), "ai", full_prompt
            return providers.image_generate(full_prompt, size=size), "ai", full_prompt
        except providers.ProviderError:
            pass
    art = local_generate(prompt, style, ratio, brand, variant)
    if reference is not None:
        art = compose_reference(art, reference)
    return art, "local", prompt
