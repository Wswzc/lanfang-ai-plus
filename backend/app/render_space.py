"""把平面稿用单应矩阵贴进室内空间。"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

W = 1400
H = 900


def _quad(points: list[tuple[int, int]]) -> list[tuple[int, int]]:
    return points


def room_lobby() -> tuple[Image.Image, list[tuple[int, int]]]:
    image = Image.new("RGB", (W, H), (210, 204, 194))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 150), fill=(186, 180, 170))
    draw.polygon([(0, 150), (400, 130), (400, 660), (0, 720)], fill=(196, 188, 176))
    draw.polygon([(W, 150), (1000, 130), (1000, 660), (W, 720)], fill=(176, 168, 156))
    draw.rectangle((400, 130, 1000, 660), fill=(236, 232, 224))
    draw.rectangle((0, 660, W, H), fill=(150, 124, 98))
    for y in range(682, H, 22):
        draw.line((0, y, W, y), fill=(132, 108, 84))
    draw.rectangle((520, 730, 880, 768), fill=(120, 84, 60))
    draw.polygon([(500, 768), (900, 768), (960, 860), (440, 860)], fill=(92, 64, 48))
    for x in (560, 700, 840):
        draw.ellipse((x - 18, 28, x + 18, 52), fill=(255, 244, 220))
    return image, _quad([(450, 180), (950, 180), (950, 600), (450, 600)])


def room_corridor() -> tuple[Image.Image, list[tuple[int, int]]]:
    image = Image.new("RGB", (W, H), (168, 164, 158))
    draw = ImageDraw.Draw(image)
    draw.polygon([(0, 0), (W, 0), (900, 220), (500, 220)], fill=(150, 150, 154))
    draw.polygon([(0, H), (W, H), (980, 560), (420, 560)], fill=(120, 108, 96))
    draw.polygon([(0, 0), (500, 220), (420, 560), (0, H)], fill=(186, 182, 176))
    draw.polygon([(W, 0), (900, 220), (980, 560), (W, H)], fill=(160, 156, 150))
    for x in range(180, 1240, 90):
        draw.line((700, 430, x, H), fill=(108, 96, 84))
    draw.polygon([(500, 220), (900, 220), (980, 560), (420, 560)], fill=(228, 226, 220))
    for x in (600, 700, 800):
        draw.ellipse((x - 8, 78, x + 8, 96), fill=(255, 246, 220))
    return image, _quad([(530, 250), (860, 250), (930, 500), (470, 500)])


def room_office() -> tuple[Image.Image, list[tuple[int, int]]]:
    image = Image.new("RGB", (W, H), (206, 210, 214))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 110), fill=(176, 182, 188))
    draw.rectangle((360, 100, 1080, 600), fill=(242, 243, 244))
    draw.rectangle((80, 180, 250, 420), fill=(126, 164, 186))
    draw.rectangle((0, 600, W, H), fill=(128, 132, 136))
    draw.rectangle((450, 660, 960, 710), fill=(210, 214, 216))
    draw.rectangle((430, 710, 980, 860), fill=(86, 92, 98))
    return image, _quad([(420, 150), (1000, 150), (1000, 520), (420, 520)])


def room_campus() -> tuple[Image.Image, list[tuple[int, int]]]:
    image = Image.new("RGB", (W, H), (214, 224, 214))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 120), fill=(186, 204, 190))
    for y in (170, 300, 430):
        draw.rectangle((36, y, 200, y + 86), fill=(150, 190, 210))
        draw.rectangle((1200, y, 1364, y + 86), fill=(150, 190, 210))
    draw.rectangle((330, 110, 1100, 660), fill=(248, 248, 244))
    draw.rectangle((0, 650, W, H), fill=(150, 164, 140))
    draw.rectangle((0, 640, W, 662), fill=(84, 118, 84))
    return image, _quad([(390, 170), (1040, 170), (1040, 590), (390, 590)])


def room_exhibition() -> tuple[Image.Image, list[tuple[int, int]]]:
    image = Image.new("RGB", (W, H), (28, 28, 30))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 720, W, H), fill=(16, 16, 18))
    draw.rectangle((400, 120, 1000, 700), fill=(72, 72, 76))
    draw.polygon([(400, 700), (1000, 700), (1060, 780), (340, 780)], fill=(10, 10, 12))
    draw.ellipse((630, 18, 770, 64), fill=(230, 220, 190))
    return image, _quad([(450, 180), (950, 170), (960, 630), (440, 640)])


def room_community() -> tuple[Image.Image, list[tuple[int, int]]]:
    image = Image.new("RGB", (W, H), (232, 214, 196))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 130), fill=(210, 186, 160))
    draw.rectangle((340, 120, 1080, 670), fill=(250, 244, 236))
    draw.rectangle((370, 140, 1050, 186), fill=(176, 84, 48))
    draw.rectangle((0, 660, W, H), fill=(168, 132, 96))
    draw.rectangle((520, 760, 900, 804), fill=(120, 72, 48))
    draw.rectangle((560, 804, 604, 870), fill=(90, 56, 36))
    draw.rectangle((816, 804, 860, 870), fill=(90, 56, 36))
    return image, _quad([(400, 210), (1020, 210), (1020, 610), (400, 610)])


ROOM_BUILDERS = {
    "lobby": room_lobby,
    "corridor": room_corridor,
    "office": room_office,
    "campus": room_campus,
    "exhibition": room_exhibition,
    "community": room_community,
}


def render_room(space: str) -> tuple[Image.Image, list[tuple[int, int]]]:
    builder = ROOM_BUILDERS.get(space) or room_lobby
    return builder()


def _mount(art: Image.Image) -> Image.Image:
    art = art.convert("RGB")
    pad = max(12, min(art.size) // 28)
    mounted = Image.new("RGB", (art.width + pad * 2, art.height + pad * 2), (248, 246, 242))
    mounted.paste(art, (pad, pad))
    return mounted


def warp_onto(
    background: Image.Image,
    art: Image.Image,
    quad: list[tuple[int, int]],
    shadow: bool = True,
    frame: bool = False,
    frame_color: tuple[int, int, int] = (36, 30, 26),
) -> Image.Image:
    bg = cv2.cvtColor(np.array(background.convert("RGB")), cv2.COLOR_RGB2BGR)
    height, width = bg.shape[:2]
    rgba = np.array(art.convert("RGBA"))
    bgr = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGR)
    alpha = rgba[:, :, 3]
    ah, aw = bgr.shape[:2]
    if aw < 2 or ah < 2:
        return background.convert("RGB")
    source = np.float32([[0, 0], [aw - 1, 0], [aw - 1, ah - 1], [0, ah - 1]])
    dest = np.float32(quad)
    matrix = cv2.getPerspectiveTransform(source, dest)
    warped = cv2.warpPerspective(bgr, matrix, (width, height))
    warped_alpha = cv2.warpPerspective(alpha, matrix, (width, height))
    out = bg.astype(np.float32)
    if shadow:
        shade = np.zeros((height, width), np.float32)
        shifted = np.array([(x + 12, y + 18) for x, y in quad], np.int32)
        cv2.fillConvexPoly(shade, shifted, 1.0)
        shade = cv2.GaussianBlur(shade, (41, 41), 0)
        out *= (1 - shade[..., None] * 0.38)
    mask = cv2.GaussianBlur(warped_alpha, (3, 3), 0).astype(np.float32) / 255.0
    out = warped.astype(np.float32) * mask[..., None] + out * (1 - mask[..., None])
    merged = np.clip(out, 0, 255).astype(np.uint8)
    if frame:
        cv2.polylines(merged, [np.array(quad, np.int32)], True, frame_color[::-1], 3, cv2.LINE_AA)
    return Image.fromarray(cv2.cvtColor(merged, cv2.COLOR_BGR2RGB))


def apply_lighting(image: Image.Image, mode: str, quad: list[tuple[int, int]]) -> Image.Image:
    arr = np.array(image.convert("RGB")).astype(np.float32)
    height, width = arr.shape[:2]
    if mode == "warm":
        arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.08 + 10, 0, 255)
        arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.90, 0, 255)
    elif mode == "gallery":
        arr *= 0.42
        spot = np.zeros((height, width), np.uint8)
        cv2.fillConvexPoly(spot, np.array(quad, np.int32), 255)
        if min(height, width) > 61:
            spot = cv2.GaussianBlur(spot, (61, 61), 0)
        gain = 0.55 + (spot.astype(np.float32) / 255.0) * 1.45
        arr *= gain[..., None]
    else:
        yy, xx = np.mgrid[0:height, 0:width]
        dist = np.sqrt(((xx - width / 2) / width) ** 2 + ((yy - height / 2) / height) ** 2)
        arr *= np.clip(1.06 - dist * 0.38, 0.8, 1.05)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def rect_quad(width: int, height: int, x: float, y: float, w: float, h: float) -> list[tuple[int, int]]:
    x = min(max(float(x), 0.0), 0.9)
    y = min(max(float(y), 0.0), 0.9)
    w = min(max(float(w), 0.08), 1 - x)
    h = min(max(float(h), 0.05), 1 - y)
    x0, y0 = x * width, y * height
    x1, y1 = (x + w) * width, (y + h) * height
    inset = (x1 - x0) * 0.04
    return [(int(x0 + inset), int(y0)), (int(x1 - inset), int(y0)), (int(x1), int(y1)), (int(x0), int(y1))]


def compose_wall(art: Image.Image, space: str, lighting: str) -> Image.Image:
    room, quad = render_room(space)
    frame = (230, 220, 200) if space == "exhibition" else (36, 30, 26)
    merged = warp_onto(room, _mount(art), quad, shadow=True, frame=True, frame_color=frame)
    mode = lighting if lighting in ("day", "warm", "gallery") else "day"
    return apply_lighting(merged, mode, quad)
