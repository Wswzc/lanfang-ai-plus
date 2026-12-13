"""本地图片处理。复杂背景抠图用 GrabCut，阴影用亮度归一。"""

from __future__ import annotations

import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from app import fonts
from app.colors import as_hex, parse_color

TOOL_NAMES = {
    "remove_bg",
    "replace_bg",
    "remove_shadow",
    "add_shadow",
    "relight",
    "resize",
    "enhance",
    "repair",
    "straighten",
    "retouch",
    "recolor",
    "palette",
    "lineart",
    "photo_to_flat",
    "structure_fx",
    "inpaint_blank",
    "merge",
    "try_on",
    "recognize",
    "flip",
    "upscale",
    "expand",
    "erase",
    "multi_size",
    "collage",
    "colorize",
}


def dominant_colors(image: Image.Image, count: int = 5) -> list[str]:
    count = max(1, min(8, count))
    small = image.convert("RGB")
    small.thumbnail((96, 96))
    reduced = small.quantize(colors=count, method=Image.Quantize.MEDIANCUT)
    palette = reduced.getpalette() or []
    index = np.array(reduced)
    found: list[tuple[int, tuple[int, int, int]]] = []
    for i in range(count):
        if i * 3 + 2 >= len(palette):
            break
        amount = int((index == i).sum())
        if amount <= 0:
            continue
        rgb = (int(palette[i * 3]), int(palette[i * 3 + 1]), int(palette[i * 3 + 2]))
        found.append((amount, rgb))
    found.sort(reverse=True)
    colors: list[str] = []
    for _, rgb in found:
        value = as_hex(rgb)
        if value not in colors:
            colors.append(value)
    return colors or ["#1c1915"]


def swatch_image(colors: list[str]) -> Image.Image:
    width = 120 * max(len(colors), 1)
    image = Image.new("RGB", (width, 168), (255, 252, 247))
    draw = ImageDraw.Draw(image)
    font = fonts.load_font(16)
    for i, color in enumerate(colors):
        x = i * 120
        draw.rounded_rectangle((x + 16, 20, x + 104, 104), 8, fill=parse_color(color))
        draw.text((x + 22, 120), color, font=font, fill=(30, 24, 20))
    return image


def _foreground_angle(image: Image.Image) -> float:
    gray = cv2.cvtColor(np.array(image.convert("RGB")), cv2.COLOR_RGB2GRAY)
    mask = (gray < 240).astype(np.uint8)
    points = cv2.findNonZero(mask)
    if points is None or len(points) < 30:
        return 0.0
    box = cv2.boxPoints(cv2.minAreaRect(points))
    edges = []
    for i in range(4):
        p = box[i]
        q = box[(i + 1) % 4]
        length = float(np.hypot(q[0] - p[0], q[1] - p[1]))
        angle = math.degrees(math.atan2(float(q[1] - p[1]), float(q[0] - p[0])))
        edges.append((length, angle))
    edges.sort(reverse=True)
    angle = edges[0][1]
    while angle > 45:
        angle -= 90
    while angle < -45:
        angle += 90
    return angle


def straighten(image: Image.Image) -> Image.Image:
    angle = _foreground_angle(image)
    if abs(angle) < 0.4:
        return image.convert("RGB")
    return image.convert("RGB").rotate(-angle, expand=True, fillcolor=(255, 255, 255), resample=Image.Resampling.BICUBIC)


def grabcut_remove(image: Image.Image) -> Image.Image:
    rgb = np.array(image.convert("RGB"))
    height, width = rgb.shape[:2]
    scale = 640 / max(height, width)
    small = rgb
    if scale < 1:
        small = cv2.resize(rgb, (max(2, int(width * scale)), max(2, int(height * scale))), interpolation=cv2.INTER_AREA)
    sh, sw = small.shape[:2]
    if min(sh, sw) < 20:
        return image.convert("RGBA")
    mask = np.zeros((sh, sw), np.uint8)
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(small, mask, (2, 2, sw - 4, sh - 4), bgd, fgd, 3, cv2.GC_INIT_WITH_RECT)
    alpha_small = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    alpha = cv2.resize(alpha_small, (width, height), interpolation=cv2.INTER_LINEAR)
    out = cv2.cvtColor(rgb, cv2.COLOR_RGB2RGBA)
    out[:, :, 3] = alpha
    return Image.fromarray(out)


def remove_bg(image: Image.Image) -> Image.Image:
    rgba = np.array(image.convert("RGBA"))
    rgb = rgba[:, :, :3].astype(np.int16)
    corners = np.stack([rgb[0, 0], rgb[0, -1], rgb[-1, 0], rgb[-1, -1]])
    if float(np.std(corners)) > 18:
        out = grabcut_remove(image)
    else:
        bg = np.median(corners, axis=0)
        dist = np.linalg.norm(rgb - bg, axis=2)
        alpha = np.where(dist < 28, 0, 255).astype(np.uint8)
        alpha = cv2.GaussianBlur(alpha, (5, 5), 0)
        rgba[:, :, 3] = alpha
        out = Image.fromarray(rgba, "RGBA")
    if np.array(out)[:, :, 3].mean() < 8:
        return image.convert("RGBA")
    return out


def studio_bg(size: tuple[int, int]) -> Image.Image:
    width, height = size
    fade = np.linspace(0, 1, height, dtype=np.float32)[:, None, None]
    top = np.array([248, 246, 242], np.float32)
    bottom = np.array([206, 198, 188], np.float32)
    arr = np.repeat(top * (1 - fade) + bottom * fade, width, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def replace_bg(image: Image.Image, color: str = "", second: Image.Image | None = None) -> Image.Image:
    cut = remove_bg(image)
    if second is not None:
        bg = second.convert("RGBA").resize(cut.size, Image.Resampling.LANCZOS)
    elif color:
        bg = Image.new("RGBA", cut.size, parse_color(color) + (255,))
    else:
        bg = studio_bg(cut.size).convert("RGBA")
    bg.paste(cut, (0, 0), cut.split()[-1])
    return bg.convert("RGB")


def remove_shadow(image: Image.Image) -> Image.Image:
    arr = np.array(image.convert("RGB"))
    lab = cv2.cvtColor(arr, cv2.COLOR_RGB2LAB)
    light, green, blue = cv2.split(lab)
    sigma = max(8.0, max(image.size) / 28)
    blur = cv2.GaussianBlur(light, (0, 0), sigmaX=sigma)
    norm = np.clip(light.astype(np.float32) / (blur.astype(np.float32) + 1e-3) * 140, 0, 255).astype(np.uint8)
    merged = cv2.merge([norm, green, blue])
    return Image.fromarray(cv2.cvtColor(merged, cv2.COLOR_LAB2RGB))


def add_shadow(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    alpha = np.array(rgba.split()[-1])
    if int(alpha.min()) > 250:
        rgb = np.array(rgba.convert("RGB")).astype(np.int16)
        alpha = (np.linalg.norm(rgb - 255, axis=2) > 18).astype(np.uint8) * 255
    pad = 48
    canvas = Image.new("RGBA", (rgba.width + pad * 2, rgba.height + pad * 2), (0, 0, 0, 0))
    blurred = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(14))
    shadow = Image.new("RGBA", rgba.size, (0, 0, 0, 150))
    shadow.putalpha(blurred)
    canvas.paste(shadow, (pad + 18, pad + 22), shadow)
    canvas.paste(rgba, (pad, pad), rgba)
    return canvas


def relight(image: Image.Image) -> Image.Image:
    arr = np.array(image.convert("RGB")).astype(np.float32)
    height, width = arr.shape[:2]
    vertical = np.linspace(1.18, 0.84, height, dtype=np.float32)[:, None]
    horizontal = np.linspace(0.94, 1.04, width, dtype=np.float32)[None, :]
    light = vertical * horizontal
    arr *= light[..., None]
    arr[:, :, 0] += 8
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def resize(image: Image.Image, width: int = 0, height: int = 0) -> Image.Image:
    image = image.convert("RGB")
    if width <= 0 and height <= 0:
        width, height = image.width * 2, image.height * 2
    if width <= 0:
        width = max(1, int(image.width * (height / image.height)))
    if height <= 0:
        height = max(1, int(image.height * (width / image.width)))
    width = max(1, min(int(width), 4096))
    height = max(1, min(int(height), 4096))
    return image.resize((width, height), Image.Resampling.LANCZOS)


def enhance(image: Image.Image) -> Image.Image:
    image = image.convert("RGB")
    if max(image.size) < 1600:
        image = image.resize((image.width * 2, image.height * 2), Image.Resampling.LANCZOS)
    image = ImageEnhance.Contrast(image).enhance(1.08)
    image = ImageEnhance.Color(image).enhance(1.05)
    return image.filter(ImageFilter.UnsharpMask(radius=2, percent=140, threshold=3))


def repair(image: Image.Image) -> Image.Image:
    arr = cv2.bilateralFilter(np.array(image.convert("RGB")), 7, 40, 40)
    return Image.fromarray(arr).filter(ImageFilter.UnsharpMask(radius=1.2, percent=110, threshold=2))


def retouch(image: Image.Image) -> Image.Image:
    arr = cv2.bilateralFilter(np.array(image.convert("RGB")), 9, 50, 50)
    image = Image.fromarray(arr)
    image = ImageEnhance.Contrast(image).enhance(1.06)
    image = ImageEnhance.Color(image).enhance(1.08)
    return image.filter(ImageFilter.UnsharpMask(radius=1.4, percent=80, threshold=2))


def recolor(image: Image.Image, color: str) -> Image.Image:
    target = parse_color(color or "#be3a2b")
    hsv_target = cv2.cvtColor(np.uint8([[target]]), cv2.COLOR_RGB2HSV)[0, 0]
    hsv = cv2.cvtColor(np.array(image.convert("RGB")), cv2.COLOR_RGB2HSV)
    colored = hsv[:, :, 1] > 18
    hsv[:, :, 0] = np.where(colored, hsv_target[0], hsv[:, :, 0])
    return Image.fromarray(cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB))


def lineart(image: Image.Image) -> Image.Image:
    gray = np.array(image.convert("L"))
    kernel = 21 if min(gray.shape) > 40 else 5
    blur = cv2.GaussianBlur(255 - gray, (kernel, kernel), 0)
    sketch = cv2.divide(gray, (255 - blur) + 1, scale=256)
    return Image.fromarray(sketch).convert("RGB")


def photo_to_flat(image: Image.Image) -> Image.Image:
    image = image.convert("RGB")
    image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
    smooth = cv2.bilateralFilter(np.array(image), 9, 70, 70)
    flat = Image.fromarray(smooth).quantize(colors=8, method=Image.Quantize.MEDIANCUT)
    return flat.convert("RGB")


def inpaint_blank(image: Image.Image, ratio: float = 0.16) -> Image.Image:
    image = image.convert("RGB")
    dw = max(8, int(image.width * ratio))
    dh = max(8, int(image.height * ratio))
    canvas = Image.new("RGB", (image.width + dw * 2, image.height + dh * 2), (255, 255, 255))
    canvas.paste(image, (dw, dh))
    arr = np.array(canvas)
    mask = np.zeros(arr.shape[:2], np.uint8)
    mask[:dh, :] = 255
    mask[-dh:, :] = 255
    mask[:, :dw] = 255
    mask[:, -dw:] = 255
    return Image.fromarray(cv2.inpaint(arr, mask, 5, cv2.INPAINT_TELEA))


def merge(image: Image.Image, second: Image.Image | None) -> Image.Image:
    if second is None:
        raise ValueError("多图合一需要再上传一张图")
    left = image.convert("RGB")
    right = second.convert("RGB")
    height = max(left.height, right.height, 1)

    def fit(item: Image.Image) -> Image.Image:
        scale = height / item.height
        return item.resize((max(1, int(item.width * scale)), height), Image.Resampling.LANCZOS)

    left, right = fit(left), fit(right)
    gap = 24
    out = Image.new("RGB", (left.width + right.width + gap, height), (244, 240, 232))
    out.paste(left, (0, 0))
    out.paste(right, (left.width + gap, 0))
    return out


def _caption(image: Image.Image, text: str) -> Image.Image:
    out = image.convert("RGB")
    draw = ImageDraw.Draw(out)
    draw.rectangle((0, out.height - 46, out.width, out.height), fill=(28, 24, 20))
    draw.text((16, out.height - 34), text, font=fonts.load_font(18), fill=(247, 241, 230))
    return out


def try_on_draft(garment: Image.Image, person: Image.Image | None = None) -> Image.Image:
    if person is not None:
        base = person.convert("RGB")
        base.thumbnail((900, 1200), Image.Resampling.LANCZOS)
        cloth = garment.convert("RGBA")
        cloth.thumbnail((max(1, base.width // 2), max(1, base.height // 3)), Image.Resampling.LANCZOS)
        base.paste(cloth, ((base.width - cloth.width) // 2, base.height // 5), cloth)
        image = base
    else:
        image = Image.new("RGB", (900, 1200), (244, 240, 234))
        draw = ImageDraw.Draw(image)
        skin = (214, 196, 184)
        draw.ellipse((390, 80, 510, 200), fill=skin)
        draw.rounded_rectangle((330, 210, 570, 760), 70, fill=(196, 184, 176))
        draw.line((340, 300, 190, 640), fill=(196, 184, 176), width=34)
        draw.line((560, 300, 710, 640), fill=(196, 184, 176), width=34)
        cloth = garment.convert("RGBA")
        cloth.thumbnail((300, 340), Image.Resampling.LANCZOS)
        image.paste(cloth, ((image.width - cloth.width) // 2, 260), cloth)
    return _caption(image, "试穿示意：只看服装和身体的位置，不是真人合成。")


def try_on(image: Image.Image, second: Image.Image | None = None, instruction: str = "") -> Image.Image:
    from app import config, providers

    if config.image_ready():
        try:
            source = image
            if second is not None:
                source = merge(image, second)
            prompt = instruction.strip() or "把服装穿在站立模特身上，纯色棚拍，商业目录质感，不要改脸"
            if second is not None and not instruction.strip():
                prompt = "左边是服装，右边是人物。请输出人物穿上这件服装的一张照片，保持姿态。"
            return providers.image_edit(source, prompt)
        except Exception:
            pass
    return try_on_draft(image, second)


def structure_fx(image: Image.Image, mode: str = "emboss") -> Image.Image:
    if mode == "halftone":
        return _halftone(image)
    if mode == "glow":
        return _edge_glow(image)
    embossed = image.convert("RGB").filter(ImageFilter.EMBOSS)
    return embossed.convert("RGB")


def _edge_glow(image: Image.Image) -> Image.Image:
    rgb = np.array(image.convert("RGB"))
    edges = cv2.Canny(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), 60, 140)
    glow = cv2.GaussianBlur(edges, (0, 0), 3).astype(np.float32)
    out = rgb.astype(np.float32)
    out[:, :, 0] = np.clip(out[:, :, 0] + glow * 0.85, 0, 255)
    out[:, :, 1] = np.clip(out[:, :, 1] + glow * 0.35, 0, 255)
    out[:, :, 2] = np.clip(out[:, :, 2] + glow * 0.18, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGB")


def _halftone(image: Image.Image) -> Image.Image:
    gray_image = image.convert("L")
    gray_image.thumbnail((720, 720), Image.Resampling.LANCZOS)
    gray = np.array(gray_image)
    height, width = gray.shape
    step = 8
    out = Image.new("RGB", (width, height), (244, 240, 232))
    draw = ImageDraw.Draw(out)
    ink = (28, 24, 20)
    for y in range(0, height, step):
        for x in range(0, width, step):
            value = float(gray[y:y + step, x:x + step].mean())
            radius = (1 - value / 255.0) * step * 0.48
            if radius > 0.5:
                draw.ellipse((x, y, x + radius * 2, y + radius * 2), fill=ink)
    return out


def recognize(image: Image.Image) -> dict:
    rgb = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 80, 160)
    density = float(edges.mean() / 255.0)
    brightness = float(gray.mean() / 255.0)
    if density < 0.035 and brightness > 0.72:
        kind = "留白较多的平面稿"
        suggestion = "适合直接送去平面转 3D，看上墙比例。"
    elif density > 0.12:
        kind = "细节较多的照片或复杂画面"
        suggestion = "如果是现场照片，可以先做门头贴图；如果是产品，可以先抠图或转平面。"
    else:
        kind = "常规图片"
        suggestion = "可以提取配色、出线稿，或按场景重出一版提案。"
    return {
        "width": image.width,
        "height": image.height,
        "brightness": round(brightness, 3),
        "edge_density": round(density, 3),
        "kind": kind,
        "suggestion": suggestion,
        "colors": dominant_colors(image, 5),
    }


def analyze_palette(image: Image.Image) -> dict:
    colors = dominant_colors(image, 5)
    return {"kind": "palette", "colors": colors, "image": swatch_image(colors)}


def _cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    image = image.convert("RGB")
    scale = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize((max(1, int(image.width * scale)), max(1, int(image.height * scale))), Image.Resampling.LANCZOS)
    left = (resized.width - size[0]) // 2
    top = (resized.height - size[1]) // 2
    return resized.crop((left, top, left + size[0], top + size[1]))


def _contain(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    image = image.convert("RGB")
    image.thumbnail(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", size, (255, 255, 255))
    canvas.paste(image, ((size[0] - image.width) // 2, (size[1] - image.height) // 2))
    return canvas


def flip(image: Image.Image) -> Image.Image:
    return image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def expand(image: Image.Image, ratio: float = 0.2) -> Image.Image:
    ratio = max(0.05, min(0.6, float(ratio or 0.2)))
    return inpaint_blank(image, ratio)


def erase(image: Image.Image, region: str = "") -> Image.Image:
    rgb = np.array(image.convert("RGB"))
    height, width = rgb.shape[:2]
    mask = np.zeros((height, width), np.uint8)
    if region and "," in region:
        try:
            x, y, w, h = [float(part) for part in region.split(",")[:4]]
            x0, y0 = int(x * width), int(y * height)
            x1, y1 = int((x + w) * width), int((y + h) * height)
        except ValueError:
            x0, y0, x1, y1 = int(width * 0.3), int(height * 0.3), int(width * 0.7), int(height * 0.7)
    else:
        x0, y0, x1, y1 = int(width * 0.28), int(height * 0.3), int(width * 0.72), int(height * 0.7)
    x0, x1 = max(0, min(x0, x1)), min(width, max(x0, x1))
    y0, y1 = max(0, min(y0, y1)), min(height, max(y0, y1))
    mask[y0:y1, x0:x1] = 255
    mask = cv2.dilate(mask, np.ones((9, 9), np.uint8), iterations=1)
    return Image.fromarray(cv2.inpaint(rgb, mask, 5, cv2.INPAINT_TELEA))


def multi_size(image: Image.Image) -> dict:
    sizes = [(1080, 1080), (1080, 1440), (1200, 628), (1920, 1080), (750, 1000)]
    outputs = []
    for width, height in sizes:
        background = _cover(image, (width, height)).filter(ImageFilter.GaussianBlur(24))
        background = ImageEnhance.Brightness(background).enhance(0.86)
        foreground = _contain(image, (int(width * 0.82), int(height * 0.82)))
        mask = Image.new("L", foreground.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, foreground.width, foreground.height), 6, fill=255)
        background.paste(foreground, ((width - foreground.width) // 2, (height - foreground.height) // 2), mask)
        outputs.append(background)
    return {"kind": "multi_size", "images": outputs, "sizes": ["{}×{}".format(w, h) for w, h in sizes]}


def collage(images: list[Image.Image], columns: int = 2) -> Image.Image:
    items = [item for item in images if item is not None]
    if len(items) < 2:
        raise ValueError("多图拼贴至少需要两张图")
    items = items[:4]
    columns = 2 if len(items) <= 4 else 3
    rows = (len(items) + columns - 1) // columns
    cell_w, cell_h = 560, 420
    gap = 16
    width = columns * cell_w + gap * (columns + 1)
    height = rows * cell_h + gap * (rows + 1)
    canvas = Image.new("RGB", (width, height), (244, 240, 232))
    for index, item in enumerate(items):
        col, row = index % columns, index // columns
        x = gap + col * (cell_w + gap)
        y = gap + row * (cell_h + gap)
        canvas.paste(_cover(item, (cell_w, cell_h)), (x, y))
    return canvas


def colorize(image: Image.Image) -> Image.Image:
    rgb = np.array(image.convert("RGB"))
    saturation = float(cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[:, :, 1].mean())
    if saturation > 42:
        return enhance(image)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    anchors = np.array([38, 92, 158, 214, 252], np.float32) / 255.0
    colors = np.array(
        [
            [38, 42, 58],
            [96, 88, 86],
            [168, 132, 108],
            [214, 186, 158],
            [250, 242, 226],
        ],
        np.float32,
    )
    out = np.stack([np.interp(gray, anchors, colors[:, channel]) for channel in range(3)], axis=2)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.UnsharpMask(radius=1.4, percent=90, threshold=2))


def run_tool(
    name: str,
    image: Image.Image,
    second: Image.Image | None = None,
    color: str = "",
    width: int = 0,
    height: int = 0,
    mode: str = "",
    instruction: str = "",
    ratio: float = 0.0,
    region: str = "",
    more: list[Image.Image] | None = None,
):
    if name not in TOOL_NAMES:
        raise KeyError(name)
    if name == "remove_bg":
        return remove_bg(image)
    if name == "replace_bg":
        return replace_bg(image, color, second)
    if name == "remove_shadow":
        return remove_shadow(image)
    if name == "add_shadow":
        return add_shadow(image)
    if name == "relight":
        return relight(image)
    if name == "resize":
        return resize(image, width, height)
    if name == "enhance":
        return enhance(image)
    if name == "repair":
        return repair(image)
    if name == "straighten":
        return straighten(image)
    if name == "retouch":
        return retouch(image)
    if name == "recolor":
        return recolor(image, color)
    if name == "palette":
        return analyze_palette(image)
    if name == "lineart":
        return lineart(image)
    if name == "photo_to_flat":
        return photo_to_flat(image)
    if name == "structure_fx":
        return structure_fx(image, mode or "emboss")
    if name == "inpaint_blank":
        return inpaint_blank(image)
    if name == "merge":
        return merge(image, second)
    if name == "try_on":
        return try_on(image, second, instruction)
    if name == "flip":
        return flip(image)
    if name == "upscale":
        from app import upscale as upscale_module

        result, _ = upscale_module.upscale(image, max(2, min(4, int(width or 2))))
        return result
    if name == "expand":
        return expand(image, ratio or (width / 100.0 if width else 0.2))
    if name == "erase":
        return erase(image, region)
    if name == "multi_size":
        return multi_size(image)
    if name == "collage":
        return collage([image, second] + list(more or []), int(width or 2))
    if name == "colorize":
        return colorize(image)
    info = recognize(image)
    return {"kind": "analysis", "data": info, "colors": info["colors"], "image": swatch_image(info["colors"])}
