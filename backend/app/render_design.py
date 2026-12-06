"""本地提案稿。品牌文字用字体绘制，避免图像模型写错中文。"""

from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter

from app import fonts
from app.colors import mix, parse_color
from app.meta import MATERIALS, STYLES

THEMES = {
    "新中式": {"ink": (32, 26, 22), "paper": (247, 241, 230), "accent": (168, 52, 36), "gold": (184, 146, 78), "muted": (116, 100, 84)},
    "极简": {"ink": (24, 24, 24), "paper": (246, 246, 244), "accent": (24, 24, 24), "gold": (140, 140, 136), "muted": (110, 110, 106)},
    "国潮": {"ink": (54, 16, 18), "paper": (255, 246, 232), "accent": (186, 42, 36), "gold": (212, 164, 64), "muted": (128, 78, 58)},
    "科技": {"ink": (12, 22, 38), "paper": (236, 242, 246), "accent": (28, 104, 168), "gold": (92, 196, 198), "muted": (80, 104, 124)},
    "轻奢": {"ink": (36, 30, 28), "paper": (246, 240, 232), "accent": (120, 84, 62), "gold": (176, 144, 96), "muted": (120, 104, 92)},
    "工业": {"ink": (32, 34, 36), "paper": (232, 230, 224), "accent": (196, 92, 28), "gold": (120, 124, 128), "muted": (96, 96, 92)},
    "童趣": {"ink": (48, 36, 28), "paper": (255, 248, 236), "accent": (232, 112, 64), "gold": (244, 186, 64), "muted": (150, 110, 80)},
    "党建红": {"ink": (92, 16, 16), "paper": (255, 248, 240), "accent": (164, 28, 28), "gold": (212, 168, 74), "muted": (140, 80, 70)},
    "清新": {"ink": (24, 64, 52), "paper": (240, 246, 240), "accent": (36, 128, 96), "gold": (168, 176, 92), "muted": (80, 110, 96)},
    "复古": {"ink": (62, 40, 28), "paper": (236, 220, 190), "accent": (142, 72, 42), "gold": (176, 132, 64), "muted": (120, 90, 64)},
}

INDUSTRY_TINT = {
    "餐饮": (132, 48, 40),
    "零售": (36, 78, 98),
    "教育": (28, 92, 72),
    "医疗": (36, 104, 120),
    "政务": (110, 32, 32),
    "文旅": (120, 78, 44),
    "企业": (36, 52, 82),
    "社区": (140, 84, 52),
    "美妆": (132, 72, 96),
    "汽修": (52, 56, 62),
}

SCENE_NAME = {
    "storefront": "门头招牌",
    "culture_wall": "文化墙",
    "sign_system": "标识标牌",
    "event": "活动物料",
    "packaging": "包装",
    "ecommerce": "电商主图",
    "poster": "海报",
    "logo": "LOGO",
    "ip": "IP形象",
    "display": "美陈装置",
    "landscape": "景观小品",
}

SIZES = {
    "storefront": (1500, 920),
    "culture_wall": (1800, 1000),
    "sign_system": (1500, 920),
    "event": (1800, 760),
    "packaging": (1400, 980),
    "ecommerce": (1200, 1200),
    "poster": (1080, 1620),
    "logo": (1200, 1200),
    "ip": (1200, 1500),
    "display": (1400, 980),
    "landscape": (1500, 900),
}

WALL_THEMES = {
    "企业": {"bg": (18, 42, 69), "rail": (12, 30, 52), "panel": (255, 252, 247), "title": (255, 248, 236), "body": (55, 48, 40), "gold": (212, 168, 84), "muted": (96, 82, 68)},
    "党建": {"bg": (132, 28, 28), "rail": (98, 16, 18), "panel": (255, 250, 244), "title": (255, 244, 214), "body": (78, 28, 24), "gold": (224, 186, 96), "muted": (128, 64, 52)},
    "校园": {"bg": (232, 238, 230), "rail": (27, 92, 70), "panel": (255, 255, 255), "title": (22, 64, 50), "body": (40, 52, 46), "gold": (196, 154, 64), "muted": (80, 104, 90)},
    "社区": {"bg": (244, 232, 214), "rail": (150, 72, 42), "panel": (255, 250, 242), "title": (92, 46, 28), "body": (78, 52, 38), "gold": (176, 112, 52), "muted": (128, 90, 68)},
    "法治": {"bg": (20, 36, 72), "rail": (12, 24, 52), "panel": (244, 247, 252), "title": (232, 238, 248), "body": (32, 44, 72), "gold": (198, 164, 84), "muted": (78, 92, 120)},
}

DEFAULT_PANELS = {
    "企业": [
        ("我们是谁", "用两三句话写清业务，别把口号堆满。"),
        ("怎么合作", "留下咨询、提案和确认的步骤。"),
        ("团队风采", "这里留照片，换上真实的人和现场。"),
        ("服务承诺", "写清修改轮次、工期和需要客户提供的资料。"),
    ],
    "党建": [
        ("理论学习", "放本季度的学习安排，别用空泛口号占满。"),
        ("组织生活", "三会一课和主题党日留出时间表。"),
        ("党员风采", "照片位留给真实的人和事情。"),
        ("服务承诺", "公开联系人和办理时限。"),
    ],
    "校园": [
        ("校训", "把学校真正在用的句子放在这里。"),
        ("办学理念", "用短句说明想培养学生什么。"),
        ("学生活动", "照片位留给运动会、社团和作品。"),
        ("教师寄语", "留一段老师自己的话，比模板文案有用。"),
    ],
    "社区": [
        ("通知", "最近的办事和活动放最上面。"),
        ("便民服务", "写清窗口时间和需要带的材料。"),
        ("邻里风采", "照片位留给社区里的真实活动。"),
        ("联系我们", "电话、地址和值班人。"),
    ],
    "法治": [
        ("以案说法", "用一个居民听得懂的小案例。"),
        ("办事指南", "写清去哪、带什么、多久办完。"),
        ("公开告知", "制度和联系方式分栏，不要挤成一段。"),
        ("咨询方式", "留下值班电话和接待时间。"),
    ],
}


def scene_label(scene: str) -> str:
    return SCENE_NAME.get(scene, scene)


def build_prompt(scene: str, brand: str, industry: str, style: str, material: str, mood: str, extra: str, subtitle: str) -> str:
    return (
        "商业广告提案效果图，场景是{name}。"
        "画面里的品牌名称必须写成「{brand}」，文字清晰可读。"
        "行业：{industry}。风格：{style}。工艺材质：{material}。"
        "氛围：{mood}。副标题：{subtitle}。补充：{extra}。"
        "透视自然，适合拿给客户看方案。不要水印，不要乱码，不要多余手指。"
    ).format(
        name=scene_label(scene),
        brand=brand or "未命名品牌",
        industry=industry or "未指定",
        style=style or "未指定",
        material=material or "按场景选择可落地工艺",
        mood=mood or "真实、适合提案",
        subtitle=subtitle or "无",
        extra=extra or "无",
    )


def _theme(style: str, variant: int, accents: list[str] | None) -> dict:
    theme = dict(THEMES.get(style) or THEMES["新中式"])
    if accents:
        try:
            theme["accent"] = parse_color(accents[variant % len(accents)])
        except ValueError:
            pass
    elif variant % 3 == 2:
        theme["accent"] = theme["gold"]
    return theme


def _night(mood: str, variant: int) -> bool:
    if any(word in mood for word in ("夜", "晚")):
        return True
    if any(word in mood for word in ("昼", "白天", "日间")):
        return False
    return variant % 2 == 1


def _blank(value: str, fallback: str) -> str:
    value = (value or "").strip()
    return value or fallback


def render_sign_plate(brand: str, material: str, theme: dict, size: tuple[int, int]) -> Image.Image:
    width, height = max(40, size[0]), max(24, size[1])
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if "木" in material:
        plate = (110, 68, 40, 245)
        ink = (255, 244, 220, 255)
        glow = (255, 206, 130, 190)
    elif "霓虹" in material:
        plate = (18, 14, 24, 235)
        ink = (255, 130, 156, 255)
        glow = (255, 70, 120, 210)
    else:
        plate = (*theme["ink"], 238)
        ink = (*theme["paper"], 255)
        glow = (*theme["gold"], 170)
    radius = max(6, height // 10)
    draw.rounded_rectangle((1, 1, width - 2, height - 2), radius=radius, fill=plate)
    screw = theme["gold"]
    dot = max(2, height // 18)
    for sx, sy in ((dot + 8, dot + 8), (width - dot - 8, dot + 8), (dot + 8, height - dot - 8), (width - dot - 8, height - dot - 8)):
        draw.ellipse((sx - dot, sy - dot, sx + dot, sy + dot), fill=screw)
    font = fonts.fit_font(draw, brand, width - 48, max(18, int(height * 0.46)), True, 12)
    tw = fonts.text_width(draw, brand, font)
    x = (width - tw) / 2
    y = (height - getattr(font, "size", 16)) / 2 - 1
    luminous = any(word in material for word in ("发光", "灯", "霓虹"))
    if luminous:
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((x, y), brand, font=font, fill=glow)
        image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(max(2, height // 16))))
    ImageDraw.Draw(image).text((x, y), brand, font=font, fill=ink)
    return image


def _vgradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    import numpy as np

    width, height = size
    fade = np.linspace(0, 1, height, dtype=np.float32)[:, None, None]
    arr = np.array(top, np.float32) * (1 - fade) + np.array(bottom, np.float32) * fade
    return Image.fromarray(np.repeat(arr, width, axis=1).astype(np.uint8), "RGB")


def _footer(image: Image.Image, text: str, theme: dict) -> None:
    draw = ImageDraw.Draw(image)
    _, height = image.size
    draw.rectangle((0, height - 44, image.width, height), fill=theme["ink"])
    draw.text((22, height - 32), text, font=fonts.load_font(16), fill=theme["paper"])


def _spec(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], heading: str, rows: list[tuple[str, str]], theme: dict) -> None:
    x, y, right, bottom = box
    draw.rectangle(box, fill=theme["paper"])
    draw.rectangle((x, y, x + 6, bottom), fill=theme["accent"])
    draw.text((x + 28, y + 28), heading, font=fonts.load_font(30, True), fill=theme["ink"])
    draw.rectangle((x + 28, y + 78, x + 116, y + 84), fill=theme["gold"])
    cursor = y + 108
    for label, value in rows:
        if cursor > bottom - 70:
            break
        draw.text((x + 28, cursor), label, font=fonts.load_font(15), fill=theme["muted"])
        cursor += 24
        cursor = fonts.draw_wrapped(draw, value, fonts.load_font(20), (x + 28, cursor, right - 24, min(bottom - 24, cursor + 78)), theme["ink"], 4)
        cursor += 14
    draw.text((x + 28, bottom - 36), "岚坊提案稿 · 文字由字体绘制", font=fonts.load_font(14), fill=theme["muted"])


def _windows(draw: ImageDraw.ImageDraw, origin: tuple[int, int], cols: int, rows: int, cell: tuple[int, int], gap: int, glass: tuple[int, int, int], frame: tuple[int, int, int]) -> None:
    x0, y0 = origin
    cw, ch = cell
    for row in range(rows):
        for col in range(cols):
            x = x0 + col * (cw + gap)
            y = y0 + row * (ch + gap)
            draw.rounded_rectangle((x, y, x + cw, y + ch), 3, fill=frame)
            draw.rectangle((x + 4, y + 4, x + cw - 4, y + ch - 4), fill=glass)


def render_storefront(brand: str, industry: str, style: str, material: str, mood: str, extra: str, subtitle: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    night = _night(mood, variant)
    image = _vgradient((1500, 920), (18, 22, 34) if night else (176, 208, 222), (48, 36, 40) if night else (244, 236, 220))
    draw = ImageDraw.Draw(image)
    facade = INDUSTRY_TINT.get(industry) or mix(theme["ink"], theme["paper"], 0.45)
    if night:
        facade = mix(facade, (0, 0, 0), 0.28)
    draw.rectangle((0, 760, 1060, 920), fill=(42, 40, 38) if night else (186, 170, 148))
    draw.rectangle((150, 300, 910, 790), fill=facade)
    draw.rectangle((130, 268, 930, 318), fill=theme["accent"])
    glass = (242, 196, 120) if night else (186, 206, 214)
    frame = mix(facade, (0, 0, 0), 0.35)
    _windows(draw, (210, 360), 3, 2, (150, 92), 22, glass, frame)
    draw.rounded_rectangle((470, 600, 610, 790), 6, fill=theme["ink"])
    draw.rectangle((486, 628, 594, 742), fill=mix(theme["accent"], (255, 255, 255), 0.25))
    plate = render_sign_plate(brand, material or "亚克力发光字", theme, (760, 118))
    image.paste(plate, (150, 168), plate)
    _spec(
        draw,
        (1060, 0, 1500, 920),
        brand,
        [
            ("场景", "门头招牌"),
            ("行业", _blank(industry, "未填写")),
            ("风格", style),
            ("工艺", _blank(material, "待定")),
            ("氛围", _blank(mood, "白天" if not night else "夜景")),
            ("副标题", _blank(subtitle, "无")),
            ("说明", _blank(extra, "先定店名和工艺，再往现场照片上贴。")),
        ],
        theme,
    )
    return image


def _wall_theme_name(style: str, industry: str, extra: str, mood: str) -> str:
    blob = "".join([style or "", industry or "", extra or "", mood or ""])
    if "党" in blob or style == "党建红":
        return "党建"
    if any(word in blob for word in ("校园", "学校", "教育")):
        return "校园"
    if "社区" in blob:
        return "社区"
    if any(word in blob for word in ("法治", "司法")):
        return "法治"
    return "企业"


def render_wall(title: str, org: str, theme_name: str, panels: list[dict] | None, style: str = "") -> Image.Image:
    theme = WALL_THEMES.get(theme_name) or WALL_THEMES["企业"]
    image = Image.new("RGB", SIZES["culture_wall"], theme["bg"])
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 96, 1000), fill=theme["rail"])
    org_text = _blank(org, "岚坊")[:10]
    cursor = 36
    org_font = fonts.load_font(26, True)
    for ch in org_text:
        draw.text((30, cursor), ch, font=org_font, fill=theme["title"])
        cursor += 40
    heading = _blank(title, "文化墙")
    title_font = fonts.fit_font(draw, heading, 1500, 64, True, 28)
    draw.text((128, 36), heading, font=title_font, fill=theme["title"])
    if style != "极简":
        draw.rectangle((128, 118, 280, 126), fill=theme["gold"])
    items = []
    for panel in (panels or [])[:8]:
        items.append((_blank(panel.get("title", ""), "栏目"), _blank(panel.get("body", ""), "正文待填")))
    if not items:
        items = list(DEFAULT_PANELS.get(theme_name) or DEFAULT_PANELS["企业"])
    count = len(items)
    cols = 1 if count == 1 else 2 if count <= 4 else 3
    rows = (count + cols - 1) // cols
    left, top, right, bottom = 128, 160, 1760, 960
    gap = 16
    cell_w = (right - left - gap * (cols - 1)) / cols
    cell_h = (bottom - top - gap * (rows - 1)) / rows
    title_font = fonts.load_font(28, True)
    body_font = fonts.load_font(20)
    for index, (name, body) in enumerate(items):
        col, row = index % cols, index // cols
        x = left + col * (cell_w + gap)
        y = top + row * (cell_h + gap)
        box = (x, y, x + cell_w, y + cell_h)
        draw.rounded_rectangle(box, 12, fill=theme["panel"])
        draw.rectangle((x, y, x + 8, y + cell_h), fill=theme["gold"])
        text_right = x + cell_w - 20
        if any(word in name for word in ("风采", "照片", "影像", "活动")):
            photo = (x + cell_w * 0.58, y + 18, x + cell_w - 16, y + cell_h - 16)
            draw.rounded_rectangle(photo, 8, fill=(228, 222, 212))
            draw.text((photo[0] + 12, (photo[1] + photo[3]) / 2 - 10), "照片", font=fonts.load_font(18), fill=theme["muted"])
            text_right = photo[0] - 12
        draw.text((x + 22, y + 16), name, font=title_font, fill=theme["body"])
        fonts.draw_wrapped(draw, body, body_font, (x + 22, y + 62, text_right, y + cell_h - 16), theme["muted"], 6)
    return image


def render_sign_system(brand: str, style: str, material: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = Image.new("RGB", SIZES["sign_system"], theme["paper"])
    draw = ImageDraw.Draw(image)
    draw.text((48, 36), "标识应用", font=fonts.load_font(28, True), fill=theme["muted"])
    draw.text((48, 78), brand, font=fonts.fit_font(draw, brand, 900, 64, True, 28), fill=theme["ink"])
    # 立牌
    draw.rectangle((120, 250, 168, 760), fill=theme["ink"])
    plate = render_sign_plate(brand, material or "铝单板", theme, (280, 72))
    image.paste(plate, (64, 300), plate)
    # 墙牌
    draw.rounded_rectangle((460, 280, 980, 520), 8, fill=mix(theme["paper"], theme["ink"], 0.08))
    wall = render_sign_plate(brand, material or "亚克力发光字", theme, (420, 110))
    image.paste(wall, (510, 340), wall)
    # 吊牌
    draw.line((1180, 220, 1180, 300), fill=theme["ink"], width=3)
    hang = render_sign_plate(brand[:1], material or "亚克力发光字", theme, (160, 160))
    image.paste(hang, (1100, 300), hang)
    labels = (("落地立牌", 150, 780), ("墙面铭牌", 640, 560), ("吊牌", 1148, 490))
    for text, x, y in labels:
        draw.text((x, y), text, font=fonts.load_font(18), fill=theme["muted"])
    _footer(image, "岚坊提案稿  ·  标识先统一名字，再拆分立牌、墙牌和吊牌", theme)
    return image


def render_event(brand: str, subtitle: str, style: str, extra: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = Image.new("RGB", SIZES["event"], theme["ink"])
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 520, 760), fill=theme["accent"])
    draw.rectangle((520, 0, 548, 760), fill=theme["gold"])
    fonts.draw_centered(draw, "活动", fonts.load_font(28, True), 260, 180, theme["paper"], 400)
    fonts.draw_centered(draw, brand, fonts.fit_font(draw, brand, 440, 72, True, 28), 260, 300, theme["paper"], 440)
    fonts.draw_centered(draw, _blank(subtitle, "主视觉"), fonts.load_font(28), 260, 430, theme["paper"], 420)
    draw.text((600, 180), "物料方向", font=fonts.load_font(22), fill=theme["gold"])
    fonts.draw_wrapped(
        draw,
        _blank(extra, "横版主视觉可以裁成易拉宝、背景板和朋友圈海报。先定标题，再补时间和地点。"),
        fonts.load_font(32, True),
        (600, 240, 1720, 620),
        theme["paper"],
        10,
    )
    _footer(image, "岚坊提案稿  ·  活动物料", theme)
    return image


def render_packaging(brand: str, material: str, style: str, subtitle: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = Image.new("RGB", SIZES["packaging"], theme["paper"])
    draw = ImageDraw.Draw(image)
    draw.polygon([(430, 250), (760, 250), (980, 140), (650, 140)], fill=mix(theme["accent"], (255, 255, 255), 0.35))
    draw.polygon([(760, 250), (980, 140), (980, 560), (760, 690)], fill=mix(theme["accent"], (0, 0, 0), 0.25))
    draw.rectangle((430, 250, 760, 690), fill=theme["accent"])
    font = fonts.fit_font(draw, brand, 280, 54, True, 20)
    tw = fonts.text_width(draw, brand, font)
    draw.text((595 - tw / 2, 420), brand, font=font, fill=theme["paper"])
    draw.text((48, 48), "包装草案", font=fonts.load_font(28, True), fill=theme["ink"])
    fonts.draw_wrapped(draw, _blank(subtitle, _blank(material, "正面先放品牌名，侧面再补规格。")), fonts.load_font(22), (48, 110, 400, 240), theme["muted"], 6)
    _footer(image, "岚坊提案稿  ·  包装正面文字保持正向，方便改字", theme)
    return image


def render_ecommerce(brand: str, subtitle: str, extra: str, style: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = Image.new("RGB", SIZES["ecommerce"], theme["paper"])
    draw = ImageDraw.Draw(image)
    draw.ellipse((360, 180, 840, 660), fill=mix(theme["paper"], theme["accent"], 0.16))
    draw.rounded_rectangle((470, 280, 730, 620), 24, fill=theme["accent"])
    font = fonts.fit_font(draw, brand[:6], 220, 42, True, 18)
    tw = fonts.text_width(draw, brand[:6], font)
    draw.text((600 - tw / 2, 420), brand[:6], font=font, fill=theme["paper"])
    draw.text((80, 80), brand, font=fonts.fit_font(draw, brand, 1040, 64, True, 28), fill=theme["ink"])
    points = [part.strip() for part in (extra or "看得到名字\n说得清材质\n留得出价格").split("\n") if part.strip()][:3]
    y = 860
    for point in points:
        draw.rounded_rectangle((80, y, 1120, y + 70), 12, fill=mix(theme["paper"], theme["accent"], 0.08))
        draw.text((108, y + 18), point[:28], font=fonts.load_font(26), fill=theme["ink"])
        y += 86
    if subtitle:
        draw.text((80, 170), subtitle[:24], font=fonts.load_font(22), fill=theme["muted"])
    return image


def render_poster(brand: str, subtitle: str, extra: str, style: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = Image.new("RGB", SIZES["poster"], theme["paper"])
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1080, 980), fill=theme["accent"])
    draw.rectangle((0, 940, 1080, 1000), fill=theme["gold"])
    font = fonts.fit_font(draw, brand, 900, 108, True, 36)
    fonts.draw_centered(draw, brand, font, 540, 430, theme["paper"], 900)
    fonts.draw_centered(draw, _blank(subtitle, "海报方向"), fonts.load_font(32), 540, 620, theme["paper"], 860)
    fonts.draw_wrapped(draw, _blank(extra, "把时间、地点和一句邀请写在下面。上面只留品牌或活动名。"), fonts.load_font(30), (80, 1080, 820, 1480), theme["ink"], 10)
    draw.ellipse((900, 1120, 990, 1210), outline=theme["accent"], width=3)
    seal = fonts.load_font(36, True)
    sw = fonts.text_width(draw, "岚", seal)
    draw.text((945 - sw / 2, 1148), "岚", font=seal, fill=theme["accent"])
    _footer(image, "岚坊提案稿  ·  海报", theme)
    return image


def _emblem(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], brand: str, theme: dict, light: bool) -> None:
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ink = theme["paper"] if not light else theme["ink"]
    draw.ellipse(box, outline=ink, width=6)
    draw.arc((x0 + 18, y0 + 18, x1 - 18, y1 - 18), 200, 20, fill=theme["gold"], width=4)
    initial = _blank(brand, "岚")[:1]
    font = fonts.load_font(64, True)
    tw = fonts.text_width(draw, initial, font)
    draw.text((cx - tw / 2, cy - 36), initial, font=font, fill=ink)


def render_logo(brand: str, style: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = Image.new("RGB", SIZES["logo"], theme["paper"])
    draw = ImageDraw.Draw(image)
    draw.text((72, 56), "标志草案", font=fonts.load_font(22), fill=theme["muted"])
    _emblem(draw, (470, 160, 730, 420), brand, theme, True)
    font = fonts.fit_font(draw, brand, 900, 72, True, 28)
    tw = fonts.text_width(draw, brand, font)
    draw.text((600 - tw / 2, 470), brand, font=font, fill=theme["ink"])
    draw.rounded_rectangle((120, 680, 540, 1040), 16, fill=theme["ink"])
    draw.rounded_rectangle((660, 680, 1080, 1040), 16, fill=theme["paper"], outline=theme["ink"], width=2)
    _emblem(draw, (250, 760, 410, 920), brand, theme, False)
    small = fonts.fit_font(draw, brand, 360, 36, True, 16)
    sw = fonts.text_width(draw, brand, small)
    draw.text((330 - sw / 2, 940), brand, font=small, fill=theme["paper"])
    _emblem(draw, (790, 760, 950, 920), brand, theme, True)
    sw = fonts.text_width(draw, brand, small)
    draw.text((870 - sw / 2, 940), brand, font=small, fill=theme["ink"])
    _footer(image, "岚坊提案稿  ·  深色和浅色各放一次，方便看清楚", theme)
    return image


def render_ip(brand: str, style: str, subtitle: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = Image.new("RGB", SIZES["ip"], theme["paper"])
    draw = ImageDraw.Draw(image)
    draw.ellipse((430, 180, 770, 520), fill=theme["accent"])
    draw.ellipse((500, 260, 575, 335), fill=theme["paper"])
    draw.ellipse((625, 260, 700, 335), fill=theme["paper"])
    draw.ellipse((528, 292, 552, 316), fill=theme["ink"])
    draw.ellipse((648, 292, 672, 316), fill=theme["ink"])
    draw.polygon([(600, 340), (560, 410), (640, 410)], fill=theme["gold"])
    draw.rounded_rectangle((470, 500, 730, 980), 80, fill=mix(theme["accent"], theme["ink"], 0.25))
    draw.line((500, 620, 300, 860), fill=theme["accent"], width=28)
    draw.line((700, 620, 900, 860), fill=theme["accent"], width=28)
    font = fonts.fit_font(draw, brand, 900, 64, True, 28)
    tw = fonts.text_width(draw, brand, font)
    draw.text((600 - tw / 2, 1080), brand, font=font, fill=theme["ink"])
    fonts.draw_centered(draw, _blank(subtitle, "吉祥物草图，先定轮廓和颜色"), fonts.load_font(24), 600, 1200, theme["muted"], 800)
    _footer(image, "岚坊提案稿  ·  IP 只是方向，不是定稿形象", theme)
    return image


def render_display(brand: str, style: str, material: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = Image.new("RGB", SIZES["display"], mix(theme["paper"], theme["accent"], 0.08))
    draw = ImageDraw.Draw(image)
    draw.ellipse((180, 760, 1220, 900), fill=mix(theme["ink"], theme["paper"], 0.75))
    draw.arc((260, 180, 1140, 860), 200, 340, fill=theme["accent"], width=36)
    draw.rectangle((420, 430, 980, 470), fill=theme["gold"])
    plate = render_sign_plate(brand, material or "灯箱布", theme, (460, 92))
    image.paste(plate, (470, 500), plate)
    draw.rectangle((250, 620, 330, 800), fill=theme["ink"])
    draw.rectangle((1070, 620, 1150, 800), fill=theme["ink"])
    _footer(image, "岚坊提案稿  ·  美陈看气氛和名字的位置", theme)
    return image


def render_landscape(brand: str, style: str, variant: int, accents: list[str] | None) -> Image.Image:
    theme = _theme(style, variant, accents)
    image = _vgradient(SIZES["landscape"], (186, 214, 206), (232, 220, 196))
    draw = ImageDraw.Draw(image)
    draw.ellipse((80, 80, 260, 260), fill=(255, 236, 170))
    draw.polygon([(0, 700), (1500, 760), (1500, 900), (0, 900)], fill=(126, 156, 110))
    draw.polygon([(180, 640), (420, 640), (300, 430)], fill=(42, 110, 78))
    draw.polygon([(1040, 650), (1320, 650), (1180, 400)], fill=(28, 96, 70))
    draw.rounded_rectangle((620, 360, 900, 470), 12, fill=theme["accent"])
    draw.rounded_rectangle((660, 470, 860, 700), 8, fill=mix(theme["accent"], theme["ink"], 0.3))
    font = fonts.fit_font(draw, brand, 240, 32, True, 14)
    tw = fonts.text_width(draw, brand, font)
    draw.text((760 - tw / 2, 390), brand, font=font, fill=theme["paper"])
    _footer(image, "岚坊提案稿  ·  景观小品先看尺度，不代替施工图", theme)
    return image


def render_scene(
    scene: str,
    brand: str,
    industry: str = "",
    style: str = "新中式",
    material: str = "",
    mood: str = "",
    extra: str = "",
    subtitle: str = "",
    variant: int = 0,
    accents: list[str] | None = None,
) -> Image.Image:
    if scene not in SIZES:
        raise ValueError("不支持的场景")
    if style not in STYLES and style not in THEMES:
        style = "新中式"
    brand = _blank(brand, "未命名品牌")
    material = material if material in MATERIALS or material else material
    if scene == "storefront":
        return render_storefront(brand, industry, style, material, mood, extra, subtitle, variant, accents)
    if scene == "culture_wall":
        return render_wall(brand, brand, _wall_theme_name(style, industry, extra, mood), None, style)
    if scene == "sign_system":
        return render_sign_system(brand, style, material, variant, accents)
    if scene == "event":
        return render_event(brand, subtitle, style, extra, variant, accents)
    if scene == "packaging":
        return render_packaging(brand, material, style, subtitle, variant, accents)
    if scene == "ecommerce":
        return render_ecommerce(brand, subtitle, extra, style, variant, accents)
    if scene == "poster":
        return render_poster(brand, subtitle, extra, style, variant, accents)
    if scene == "logo":
        return render_logo(brand, style, variant, accents)
    if scene == "ip":
        return render_ip(brand, style, subtitle, variant, accents)
    if scene == "display":
        return render_display(brand, style, material, variant, accents)
    return render_landscape(brand, style, variant, accents)
