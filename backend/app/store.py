"""店铺一键装修：按业态生成一张可沟通的室内效果示意。"""

from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter

from app import fonts
from app.colors import mix
from app.render_design import render_sign_plate

PALETTES = {
    "奶茶": {"wall": (246, 236, 224), "accent": (222, 142, 72), "floor": (196, 168, 136), "dark": (86, 62, 44)},
    "咖啡": {"wall": (232, 222, 208), "accent": (122, 82, 54), "floor": (150, 120, 92), "dark": (46, 34, 28)},
    "服装": {"wall": (242, 242, 240), "accent": (74, 78, 86), "floor": (206, 202, 196), "dark": (32, 34, 38)},
    "便利店": {"wall": (240, 246, 248), "accent": (36, 128, 176), "floor": (198, 206, 210), "dark": (30, 44, 54)},
    "餐饮": {"wall": (250, 238, 224), "accent": (176, 52, 40), "floor": (168, 130, 96), "dark": (60, 34, 28)},
    "药妆": {"wall": (238, 246, 244), "accent": (34, 148, 128), "floor": (206, 214, 210), "dark": (28, 62, 58)},
}


def _palette(style: str, industry: str) -> dict:
    blob = (style or "") + (industry or "")
    for key, value in PALETTES.items():
        if key in blob:
            return value
    return PALETTES["奶茶"]


def _tenon(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, color) -> None:
    draw.rectangle((x, y, x + w, y + h), fill=color)


def render_store(brand: str, style: str = "奶茶", industry: str = "", extra: str = "", floorplan: Image.Image | None = None) -> Image.Image:
    palette = _palette(style, industry)
    wall, accent, floor, dark = palette["wall"], palette["accent"], palette["floor"], palette["dark"]
    brand = (brand or "未命名门店").strip()[:16]
    width, height = 1400, 900
    image = Image.new("RGB", (width, height), wall)
    draw = ImageDraw.Draw(image)
    horizon = 620

    # 天花板与侧墙
    draw.polygon([(0, 0), (width, 0), (1180, 120), (220, 120)], fill=mix(wall, (255, 255, 255), 0.35))
    draw.rectangle((0, 0, width, 120), fill=mix(wall, (255, 255, 255), 0.4))
    draw.polygon([(0, 0), (220, 120), (220, horizon), (0, height)], fill=mix(wall, dark, 0.12))
    draw.polygon([(width, 0), (1180, 120), (1180, horizon), (width, height)], fill=mix(wall, dark, 0.2))
    draw.rectangle((220, 120, 1180, horizon), fill=wall)
    # 地面
    draw.rectangle((0, horizon, width, height), fill=floor)
    for index in range(1, 9):
        y = horizon + int((height - horizon) * (index / 9) ** 1.6)
        draw.line((0, y, width, y), fill=mix(floor, dark, 0.25), width=2)
    for x in range(-400, 1800, 120):
        draw.line((700, horizon, x, height), fill=mix(floor, dark, 0.2), width=2)

    # 背墙招牌
    draw.rectangle((300, 170, 1100, 260), fill=dark)
    plate = render_sign_plate(brand, "亚克力发光字", {"ink": dark, "paper": (255, 250, 240), "gold": accent, "accent": accent}, (620, 64))
    image.paste(plate, (390, 178), plate)
    draw.rectangle((300, 260, 1100, 268), fill=accent)

    # 菜单灯箱 / 装饰墙
    draw.rounded_rectangle((760, 310, 1080, 470), 8, fill=mix(wall, (255, 255, 255), 0.5))
    draw.rectangle((760, 310, 1080, 344), fill=accent)
    for index in range(3):
        draw.line((790, 380 + index * 34, 1050, 380 + index * 34), fill=mix(wall, dark, 0.22), width=9)
    draw.rounded_rectangle((330, 310, 650, 500), 10, fill=mix(accent, (255, 255, 255), 0.7))
    draw.text((360, 336), "品牌墙", font=fonts.load_font(24), fill=dark)
    draw.text((360, 386), brand, font=fonts.fit_font(draw, brand, 260, 34, True, 16), fill=accent)
    draw.text((360, 440), "门店理念 / 产品故事", font=fonts.load_font(16), fill=mix(dark, wall, 0.3))

    # 吊灯
    for x in (380, 620, 860, 1060):
        draw.line((x, 0, x, 120), fill=mix(dark, wall, 0.4), width=3)
        draw.ellipse((x - 34, 104, x + 34, 150), fill=(255, 238, 196))
        glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((x - 120, 90, x + 120, 320), fill=(255, 226, 160, 36))
        image = Image.alpha_composite(image.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(28))).convert("RGB")
    draw = ImageDraw.Draw(image)

    # 吧台
    draw.polygon([(220, 560), (700, 540), (760, 700), (180, 720)], fill=mix(accent, dark, 0.2))
    draw.polygon([(180, 720), (760, 700), (760, 780), (180, 800)], fill=mix(accent, dark, 0.45))
    draw.polygon([(220, 560), (700, 540), (700, 566), (220, 586)], fill=mix((255, 255, 255), accent, 0.4))
    # 吧台设备
    draw.rounded_rectangle((300, 470, 430, 546), 8, fill=mix(dark, (255, 255, 255), 0.12))
    draw.rounded_rectangle((460, 486, 560, 542), 6, fill=mix(dark, (255, 255, 255), 0.2))
    draw.rounded_rectangle((590, 470, 680, 548), 8, fill=mix(dark, (255, 255, 255), 0.08))

    # 货架
    for index in range(3):
        x = 800 + index * 110
        draw.rectangle((x, 500, x + 90, 680), fill=mix(wall, dark, 0.1))
        for row in range(3):
            draw.line((x + 8, 540 + row * 48, x + 82, 540 + row * 48), fill=mix(wall, dark, 0.35), width=5)
            for col in range(3):
                draw.rounded_rectangle((x + 14 + col * 22, 518 + row * 48, x + 30 + col * 22, 540 + row * 48), 3, fill=mix(accent, (255, 255, 255), 0.3 + col * 0.1))

    # 座位与绿植
    draw.ellipse((240, 730, 340, 790), fill=mix(dark, (255, 255, 255), 0.08))
    draw.rectangle((280, 786, 300, 870), fill=dark)
    draw.ellipse((430, 740, 510, 800), fill=mix(dark, (255, 255, 255), 0.08))
    draw.rectangle((462, 796, 478, 872), fill=dark)
    draw.rectangle((1120, 640, 1180, 720), fill=mix(accent, dark, 0.35))
    for index in range(3):
        draw.ellipse((1090 + index * 30, 580 - index * 12, 1180 + index * 12, 680 - index * 12), fill=(62, 128, 84))

    # 门窗反光
    draw.polygon([(0, 0), (170, 0), (70, 300), (0, 320)], fill=(255, 255, 255))
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(overlay).polygon([(0, 0), (170, 0), (70, 300), (0, 320)], fill=(255, 255, 255, 28))
    image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(image)

    # 户型图缩略
    if floorplan is not None:
        thumb = floorplan.convert("RGB")
        thumb.thumbnail((190, 140), Image.Resampling.LANCZOS)
        box = (width - thumb.width - 40, height - thumb.height - 86)
        draw.rounded_rectangle((box[0] - 10, box[1] - 10, box[0] + thumb.width + 10, box[1] + thumb.height + 26), 8, fill=(255, 255, 255))
        image.paste(thumb, box)
        draw.text((box[0], box[1] + thumb.height + 4), "上传户型图", font=fonts.load_font(14), fill=mix(dark, wall, 0.25))

    draw.text((40, height - 56), "AI 店铺装修示意 · {} · 尺寸与工艺以现场测量为准".format(style or "门店"), font=fonts.load_font(18), fill=(255, 255, 255))
    if extra:
        draw.text((40, height - 84), extra[:46], font=fonts.load_font(17), fill=(255, 255, 255))
    return image
