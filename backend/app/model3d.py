"""效果图转 3D 示意：生成浮雕预览与可导入的 OBJ 高度场模型。"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from app import fonts
from app.colors import mix


def _depth(image: Image.Image) -> np.ndarray:
    gray = np.array(image.convert("L"), np.float32) / 255.0
    small = cv2.resize(gray, (128, 128), interpolation=cv2.INTER_AREA)
    blur = cv2.GaussianBlur(small, (0, 0), 6)
    relief = np.clip(0.55 * small + 0.45 * (1.0 - blur), 0, 1)
    return cv2.GaussianBlur(relief, (0, 0), 2)


def preview(image: Image.Image, brand: str = "") -> Image.Image:
    art = image.convert("RGB")
    art.thumbnail((620, 430), Image.Resampling.LANCZOS)
    width, height = 1000, 760
    canvas = Image.new("RGB", (width, height), (16, 20, 32))
    draw = ImageDraw.Draw(canvas)
    for y in range(height):
        draw.line((0, y, width, y), fill=mix((22, 28, 44), (10, 12, 20), y / height))
    floor_y = 560
    draw.ellipse((110, floor_y - 30, 890, floor_y + 130), fill=(28, 34, 52))
    for x in range(120, 900, 40):
        draw.line((x, floor_y, x + 80, height), fill=(24, 30, 46), width=1)

    base_x, base_y = 190, 150
    layers = 34
    mask = art.convert("L").point(lambda value: 255 if value > 18 else 0)
    for index in range(layers, 0, -1):
        shade = Image.new("RGB", art.size, tuple(int(c * (0.32 + 0.5 * index / layers)) for c in (80, 90, 120)))
        tinted = Image.composite(art, shade, mask)
        tinted = tinted.point(lambda value, f=0.42 + 0.45 * index / layers: int(value * f))
        canvas.paste(tinted, (base_x + index, base_y + int(index * 0.8)))
    canvas.paste(art, (base_x, base_y))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((base_x - 2, base_y - 2, base_x + art.width + 2, base_y + art.height + 2), outline=(0, 214, 255), width=2)
    for index in range(1, 6):
        draw.line((base_x + art.width, base_y + art.height, base_x + art.width + index * 7, base_y + art.height + int(index * 5.6)), fill=(0, 180, 220), width=1)

    origin = (80, 660)
    for axis, color in (((95, 0), (0, 214, 255)), ((0, -82), (126, 108, 255)), ((-62, 42), (255, 176, 84))):
        draw.line((origin[0], origin[1], origin[0] + axis[0], origin[1] + axis[1]), fill=color, width=3)
        draw.text((origin[0] + axis[0] - 4, origin[1] + axis[1] - 10), "XYZ"[0], font=fonts.load_font(13), fill=color)

    label = brand or "效果图"
    draw.text((60, 52), "3D 高度场预览", font=fonts.load_font(22, True), fill=(230, 238, 250))
    draw.text((60, 86), label[:22], font=fonts.load_font(18), fill=(140, 160, 190))
    draw.rounded_rectangle((790, 50, 940, 92), 20, fill=(0, 214, 255))
    draw.text((822, 60), "OBJ 可下载", font=fonts.load_font(16, True), fill=(6, 18, 32))
    draw.text((60, 704), "高度场由画面明暗估算，适合沟通体块关系，不替代建模。", font=fonts.load_font(16), fill=(120, 138, 168))
    return canvas


def build_obj(image: Image.Image, brand: str = "model", strength: float = 1.0) -> tuple[str, str]:
    depth = _depth(image)
    grid = 88
    depth = cv2.resize(depth, (grid, grid), interpolation=cv2.INTER_CUBIC)
    depth = (depth - depth.min()) / max(1e-6, depth.max() - depth.min())
    depth = depth * 0.16 * max(0.2, min(2.0, strength))
    name = "".join(ch for ch in (brand or "model") if ch.isalnum()) or "model"
    rows = ["# 岚坊 AI 生成的高度场示意模型", "mtllib {}.mtl".format(name), "o {}_relief".format(name), "usemtl {}.mat".format(name)]
    for y in range(grid):
        for x in range(grid):
            px = (x / (grid - 1) - 0.5)
            py = (0.5 - y / (grid - 1))
            rows.append("v {:.5f} {:.5f} {:.5f}".format(px, py, float(depth[y, x])))
    for y in range(grid):
        for x in range(grid):
            rows.append("vt {:.5f} {:.5f}".format(x / (grid - 1), 1 - y / (grid - 1)))
    for y in range(grid - 1):
        for x in range(grid - 1):
            a = y * grid + x + 1
            b = a + 1
            c = a + grid
            d = c + 1
            rows.append("f {0}/{0} {1}/{1} {2}/{2} {3}/{3}".format(a, b, d, c))
    obj = "\n".join(rows) + "\n"
    mtl = "\n".join([
        "newmtl {}.mat".format(name),
        "Ka 1.000 1.000 1.000",
        "Kd 1.000 1.000 1.000",
        "Ks 0.000 0.000 0.000",
        "d 1.0",
        "illum 1",
        "map_Kd {}.png".format(name),
        "",
    ])
    return obj, mtl


def convert(image: Image.Image, brand: str = "", strength: float = 1.0) -> dict:
    obj, mtl = build_obj(image, brand, strength)
    texture = image.convert("RGB")
    texture.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    return {"preview": preview(image, brand), "obj": obj, "mtl": mtl, "texture": texture, "name": "".join(ch for ch in (brand or "model") if ch.isalnum()) or "model"}
