"""把图片收成色块路径，支持整图 SVG 与逐色分层。"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image


def _contours_to_paths(mask: np.ndarray, fill: str, min_area: float = 16.0) -> list[tuple[str, str, float]]:
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    paths = []
    for contour in contours:
        area = float(cv2.contourArea(contour))
        if area < min_area:
            continue
        epsilon = max(0.8, 0.012 * cv2.arcLength(contour, True))
        approx = cv2.approxPolyDP(contour, epsilon, True).reshape(-1, 2)
        if len(approx) > 80:
            approx = cv2.approxPolyDP(contour, epsilon * 2, True).reshape(-1, 2)
        if len(approx) < 3:
            continue
        commands = ["M {} {}".format(int(approx[0][0]), int(approx[0][1]))]
        commands.extend("L {} {}".format(int(x), int(y)) for x, y in approx[1:])
        commands.append("Z")
        paths.append((fill, " ".join(commands), area))
    return paths


def _document(width: int, height: int, body: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
        "{body}\n</svg>"
    ).format(w=width, h=height, body=body)


def _quantize(image: Image.Image, colors: int):
    image = image.convert("RGB")
    image.thumbnail((480, 480), Image.Resampling.LANCZOS)
    reduced = image.quantize(colors=max(2, min(16, int(colors))), method=Image.Quantize.MEDIANCUT)
    index = np.array(reduced)
    palette = reduced.getpalette() or []
    return index, palette, image.width, image.height


def vectorize(image: Image.Image, colors: int = 8) -> tuple[str, int]:
    index, palette, width, height = _quantize(image, colors)
    paths: list[tuple[str, str]] = []
    for slot in range(min(16, len(palette) // 3)):
        mask = np.where(index == slot, 255, 0).astype(np.uint8)
        if int(mask.sum()) < 255 * 12:
            continue
        fill = "#{:02x}{:02x}{:02x}".format(palette[slot * 3], palette[slot * 3 + 1], palette[slot * 3 + 2])
        paths.extend((fill, path) for fill, path, _ in _contours_to_paths(mask, fill))
    if not paths:
        raise ValueError("没有提取到足够的色块，换一张对比更明确的图再试")
    body = "\n".join('<path d="{}" fill="{}"/>'.format(path, fill) for fill, path in paths)
    body = '<rect width="100%" height="100%" fill="#ffffff"/>\n' + body
    return _document(width, height, body), len(paths)


def vectorize_layers(image: Image.Image, colors: int = 8) -> tuple[str, int, list[dict]]:
    index, palette, width, height = _quantize(image, colors)
    all_paths: list[tuple[str, str]] = []
    layers: list[dict] = []
    for slot in range(min(16, len(palette) // 3)):
        mask = np.where(index == slot, 255, 0).astype(np.uint8)
        area = int((mask > 0).sum())
        if area < 120:
            continue
        fill = "#{:02x}{:02x}{:02x}".format(palette[slot * 3], palette[slot * 3 + 1], palette[slot * 3 + 2])
        paths = _contours_to_paths(mask, fill)
        if not paths:
            continue
        all_paths.extend((color, path) for color, path, _ in paths)
        body = "\n".join('<path d="{}" fill="{}"/>'.format(path, color) for color, path, _ in paths)
        layers.append({
            "color": fill,
            "area": area,
            "paths": len(paths),
            "svg": _document(width, height, '<rect width="100%" height="100%" fill="none"/>\n' + body),
        })
    if not layers:
        raise ValueError("没有提取到足够的色块，换一张对比更明确的图再试")
    body = '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(
        '<path d="{}" fill="{}"/>'.format(path, fill) for fill, path in all_paths
    )
    layers.sort(key=lambda item: item["area"], reverse=True)
    return _document(width, height, body), len(all_paths), layers


def vectorize_line(image: Image.Image) -> tuple[str, int]:
    rgb = np.array(image.convert("RGB"))
    scale = 640 / max(rgb.shape[:2])
    if scale < 1:
        rgb = cv2.resize(rgb, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    edges = cv2.Canny(gray, 60, 150)
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    height, width = gray.shape
    paths = []
    for contour in contours:
        if cv2.arcLength(contour, False) < 6:
            continue
        epsilon = max(0.6, 0.01 * cv2.arcLength(contour, False))
        approx = cv2.approxPolyDP(contour, epsilon, False).reshape(-1, 2)
        if len(approx) < 2:
            continue
        commands = ["M {} {}".format(int(approx[0][0]), int(approx[0][1]))]
        commands.extend("L {} {}".format(int(x), int(y)) for x, y in approx[1:])
        paths.append(" ".join(commands))
    if not paths:
        raise ValueError("没有提取到线条，换一张轮廓更清晰的图再试")
    body = '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(
        '<path d="{}" fill="none" stroke="#16181d" stroke-width="2"/>'.format(path) for path in paths
    )
    return _document(width, height, body), len(paths)
