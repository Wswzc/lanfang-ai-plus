"""把图片收成色块路径，输出 SVG。"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image


def vectorize(image: Image.Image, colors: int = 8) -> tuple[str, int]:
    colors = max(2, min(16, int(colors)))
    image = image.convert("RGB")
    image.thumbnail((480, 480), Image.Resampling.LANCZOS)
    reduced = image.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    index = np.array(reduced)
    palette = reduced.getpalette() or []
    height, width = index.shape
    paths: list[tuple[str, str]] = []
    for slot in range(colors):
        if slot * 3 + 2 >= len(palette):
            break
        mask = np.where(index == slot, 255, 0).astype(np.uint8)
        if int(mask.sum()) < 255 * 12:
            continue
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        fill = "#{:02x}{:02x}{:02x}".format(palette[slot * 3], palette[slot * 3 + 1], palette[slot * 3 + 2])
        for contour in contours:
            if cv2.contourArea(contour) < 16:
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
            paths.append((fill, " ".join(commands)))
    if not paths:
        raise ValueError("没有提取到足够的色块，换一张对比更明确的图再试")
    body = "\n".join('<path d="{}" fill="{}"/>'.format(path, fill) for fill, path in paths)
    svg = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n'
        "{body}\n</svg>"
    ).format(w=width, h=height, body=body)
    return svg, len(paths)
