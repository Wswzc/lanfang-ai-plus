"""中文字体与文字排版。"""

from __future__ import annotations

import os
import threading
from pathlib import Path

from PIL import ImageDraw, ImageFont

_lock = threading.Lock()
_cache: dict[tuple[int, bool], ImageFont.ImageFont] = {}


def _candidates(bold: bool) -> list[Path]:
    custom = os.environ.get("FONT_PATH", "").strip()
    paths = []
    if custom:
        paths.append(Path(custom))
    windows = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if bold:
        paths.append(windows / "msyhbd.ttc")
    paths.extend(
        [
            windows / "msyh.ttc",
            windows / "simhei.ttf",
            windows / "simsun.ttc",
            Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
            Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
        ]
    )
    return paths


def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    size = max(10, int(size))
    key = (size, bold)
    with _lock:
        cached = _cache.get(key)
        if cached is not None:
            return cached
        for path in _candidates(bold):
            if path.is_file():
                font = ImageFont.truetype(str(path), size=size)
                _cache[key] = font
                return font
        font = ImageFont.load_default()
        _cache[key] = font
        return font


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> float:
    if not text:
        return 0.0
    return float(draw.textlength(text, font=font))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: float) -> list[str]:
    lines: list[str] = []
    for para in (text or "").split("\n"):
        if para == "":
            lines.append("")
            continue
        buf = ""
        for ch in para:
            trial = buf + ch
            if text_width(draw, trial, font) <= max_width:
                buf = trial
            else:
                if buf:
                    lines.append(buf)
                buf = ch
        if buf:
            lines.append(buf)
    return lines


def fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: float,
    start: int,
    bold: bool = True,
    minimum: int = 14,
) -> ImageFont.ImageFont:
    size = max(minimum, int(start))
    while size > minimum:
        font = load_font(size, bold=bold)
        if text_width(draw, text, font) <= max_width:
            return font
        size -= 2
    return load_font(minimum, bold=bold)


def draw_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    cx: float,
    cy: float,
    fill: tuple[int, ...],
    max_width: float,
) -> None:
    lines = wrap_text(draw, text, font, max_width) or ([text] if text else [])
    line_h = getattr(font, "size", 16) + 8
    y = cy - line_h * len(lines) / 2
    for line in lines:
        width = text_width(draw, line, font)
        draw.text((cx - width / 2, y), line, font=font, fill=fill)
        y += line_h


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    box: tuple[float, float, float, float],
    fill: tuple[int, ...],
    gap: int = 6,
) -> int:
    x, y, right, bottom = box
    line_h = getattr(font, "size", 16) + gap
    for line in wrap_text(draw, text, font, right - x):
        if y + line_h > bottom:
            break
        draw.text((x, y), line, font=font, fill=fill)
        y += line_h
    return int(y)
