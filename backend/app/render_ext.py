"""扩展场景渲染器：把 37 类广告设计类型落到可预览的本地提案稿。"""

from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFilter

from app import catalog, fonts
from app.colors import mix, parse_color
from app.render_design import (
    THEMES,
    _blank,
    _footer,
    _night,
    _theme,
    _vgradient,
    _wall_theme_name,
    render_event,
    render_ip,
    render_landscape,
    render_logo,
    render_packaging,
    render_sign_plate,
    render_sign_system,
    render_storefront,
    render_wall,
)

PRINT_KINDS = {
    "poster", "namecard", "flyer", "leaflet", "brochure", "calendar", "badge",
    "sticker", "menu", "car", "elevator", "highway", "inkjet", "photo", "lightbox",
    "board", "rollup",
}


def _center(draw: ImageDraw.ImageDraw, text: str, font, cx: float, y: float, fill, max_width: float) -> None:
    fonts.draw_centered(draw, text, font, cx, y, fill, max_width)


def _chip(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, fg, bg) -> None:
    x, y = xy
    font = fonts.load_font(16)
    width = int(fonts.text_width(draw, text, font)) + 26
    draw.rounded_rectangle((x, y, x + width, y + 34), 17, fill=bg)
    draw.text((x + 13, y + 8), text, font=font, fill=fg)


def _rule(draw: ImageDraw.ImageDraw, x: int, y: int, width: int, color, height: int = 4) -> None:
    draw.rectangle((x, y, x + width, y + height), fill=color)


def _scallop(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill) -> None:
    x0, y0, x1, y1 = box
    step = 18
    for x in range(x0, x1, step):
        draw.ellipse((x, y0 - 8, x + step, y0 + 8), fill=fill)
        draw.ellipse((x, y1 - 8, x + step, y1 + 8), fill=fill)
    for y in range(y0, y1, step):
        draw.ellipse((x0 - 8, y, x0 + 8, y + step), fill=fill)
        draw.ellipse((x1 - 8, y, x1 + 8, y + step), fill=fill)


def render_relief_wall(brand: str, subtitle: str, style: str, material: str, extra: str, variant: int, accents) -> Image.Image:
    theme = _theme(style, variant, accents)
    width, height = 1600, 900
    image = _vgradient((width, height), mix(theme["ink"], (0, 0, 0), 0.28), mix(theme["ink"], theme["accent"], 0.18))
    draw = ImageDraw.Draw(image)
    # 洗墙光
    glow = Image.new("RGB", (width, height), (0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.polygon([(250, 0), (1350, 0), (1180, 780), (420, 780)], fill=(58, 52, 44))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    image = Image.blend(image, Image.blend(image, glow, 0.55), 0.7)
    draw = ImageDraw.Draw(image)
    # 石材分缝
    for y in range(120, 860, 120):
        draw.line((0, y, width, y), fill=mix(theme["ink"], (255, 255, 255), 0.08), width=2)
    for x in range(0, width, 400):
        draw.line((x, 0, x, height), fill=mix(theme["ink"], (255, 255, 255), 0.05), width=2)
    # 立体浮雕板
    board = (210, 180, 1390, 690)
    draw.rounded_rectangle((board[0] + 18, board[1] + 24, board[2] + 18, board[3] + 24), 18, fill=mix(theme["ink"], (0, 0, 0), 0.35))
    draw.rounded_rectangle(board, 18, fill=mix(theme["accent"], theme["ink"], 0.35), outline=theme["gold"], width=5)
    draw.rounded_rectangle((board[0] + 22, board[1] + 22, board[2] - 22, board[3] - 22), 10, outline=mix(theme["gold"], (255, 255, 255), 0.25), width=2)
    font = fonts.fit_font(draw, brand, 900, 128, True, 48)
    tw = fonts.text_width(draw, brand, font)
    tx, ty = (width - tw) / 2, 290
    for offset, alpha in ((10, 0.35), (6, 0.45), (3, 0.55)):
        shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).text((tx + offset, ty + offset), brand, font=font, fill=(0, 0, 0, int(255 * alpha)))
        image = Image.alpha_composite(image.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(2))).convert("RGB")
    draw = ImageDraw.Draw(image)
    draw.text((tx, ty), brand, font=font, fill=mix(theme["gold"], (255, 255, 255), 0.55))
    _center(draw, _blank(subtitle, "让品牌被看见"), fonts.load_font(40), width / 2, 470, theme["paper"], 900)
    _rule(draw, int(width / 2) - 70, 560, 140, theme["gold"], 3)
    _center(draw, _blank(extra, "石材 / 金属 / 发光字组合，适合门厅与企业展厅。"), fonts.load_font(26), width / 2, 610, mix(theme["paper"], theme["ink"], 0.25), 980)
    # 射灯
    for x in (480, 800, 1120):
        draw.line((x, 0, x + 40, 150), fill=mix(theme["gold"], (255, 255, 255), 0.4), width=6)
        draw.ellipse((x + 26, 132, x + 54, 160), fill=(255, 240, 200))
    _footer(image, "岚坊提案稿 · 浮雕墙 / 材质：{}".format(_blank(material, "石材 + 金属")), theme)
    return image


def _print_base(kind: str, size: tuple[int, int], theme: dict, label: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", size, theme["paper"])
    draw = ImageDraw.Draw(image)
    draw.text((46, 40), label, font=fonts.load_font(20), fill=theme["muted"])
    _chip(draw, (46, 76), kind, theme["paper"], theme["accent"])
    return image, draw


def render_print(
    kind: str,
    size: tuple[int, int],
    brand: str,
    industry: str,
    style: str,
    material: str,
    mood: str,
    extra: str,
    subtitle: str,
    variant: int,
    accents,
) -> Image.Image:
    theme = _theme(style, variant, accents)
    width, height = size
    label_map = {item["id"]: item["name"] for item in catalog.FEATURES}
    label = label_map.get(kind, "平面设计")
    image, draw = _print_base(label, (width, height), theme, "岚坊提案稿 · {}".format(label))
    ink, paper, accent, gold, muted = theme["ink"], theme["paper"], theme["accent"], theme["gold"], theme["muted"]

    if kind == "poster":
        draw.rectangle((0, 0, width, 940), fill=accent)
        draw.rectangle((0, 900, width, 940), fill=gold)
        _center(draw, _blank(subtitle, "活动主视觉"), fonts.load_font(30), width / 2, 150, paper, width - 160)
        _center(draw, brand, fonts.fit_font(draw, brand, width - 160, 112, True, 44), width / 2, 470, paper, width - 160)
        draw.ellipse((width - 190, 180, width - 90, 280), outline=paper, width=3)
        _center(draw, "0{}".format(variant + 1), fonts.load_font(34, True), width - 140, 215, paper, 80)
        fonts.draw_wrapped(draw, _blank(extra, "把时间、地点和一句邀请写在下面。"), fonts.load_font(29), (70, 1010, width - 70, 1290), ink, 10)
        draw.rounded_rectangle((70, 1310, 360, 1370), 8, fill=ink)
        _center(draw, "扫码报名", fonts.load_font(22), 215, 1328, paper, 260)
        _footer(image, "岚坊提案稿 · 海报", theme)
        return image

    if kind in ("flyer", "leaflet"):
        draw.rectangle((0, 0, width, 420), fill=accent)
        _chip(draw, (46, 54), "三折页" if kind == "flyer" else "单页", paper, mix(accent, ink, 0.25))
        fonts.draw_wrapped(draw, brand, fonts.fit_font(draw, brand, width - 100, 92, True, 38), (46, 190, width - 46, 320), paper, 8)
        _center(draw, _blank(subtitle, "服务一览"), fonts.load_font(26), width / 2, 350, mix(paper, accent, 0.2), width - 100)
        cards = [("服务范围", _blank(extra, "把服务拆成三条，客户更容易读懂。")), ("适合人群", "附近门店、筹备开业的经营者"), ("联系方式", "电话 / 微信 / 到店咨询")]
        y = 470
        for title, body in cards:
            draw.rounded_rectangle((46, y, width - 46, y + 250), 14, fill=mix(paper, accent, 0.06), outline=mix(paper, ink, 0.08), width=2)
            draw.rectangle((46, y, 58, y + 250), fill=gold)
            draw.text((82, y + 28), title, font=fonts.load_font(26, True), fill=ink)
            fonts.draw_wrapped(draw, body, fonts.load_font(24), (82, y + 82, width - 78, y + 220), muted, 8)
            y += 285
        draw.rounded_rectangle((46, height - 230, width - 46, height - 70), 14, fill=ink)
        _center(draw, "现在预约 · 免费整理一版方向", fonts.load_font(26, True), width / 2, height - 165, paper, width - 140)
        _footer(image, "岚坊提案稿 · {}".format(label), theme)
        return image

    if kind == "brochure":
        draw.rectangle((0, 0, 640, height), fill=ink)
        draw.rectangle((640, 0, 660, height), fill=gold)
        _center(draw, brand, fonts.fit_font(draw, brand, 460, 78, True, 34), 320, 380, paper, 480)
        _center(draw, _blank(subtitle, "品牌画册"), fonts.load_font(26), 320, 500, mix(paper, ink, 0.28), 420)
        draw.text((90, height - 110), "BRAND BOOK  /  0{}".format(variant + 1), font=fonts.load_font(18), fill=mix(paper, ink, 0.35))
        for index in range(3):
            x = 720 + index * 290
            draw.rounded_rectangle((x, 120, x + 260, 560), 10, fill=mix(paper, accent, 0.08))
            draw.polygon([(x + 30, 470), (x + 120, 320), (x + 180, 400), (x + 230, 330), (x + 230, 530), (x + 30, 530)], fill=mix(accent, paper, 0.35))
            draw.text((x, 590), ["项目背景", "视觉策略", "应用场景"][index], font=fonts.load_font(24, True), fill=ink)
            fonts.draw_wrapped(draw, ["把品牌故事讲清楚，避免堆砌形容词。", "统一颜色、字体和图形语言，让每一页都能独立成立。", "列出常用物料尺寸与工艺，方便后续制作。"][index],
                               fonts.load_font(19), (x, 630, x + 260, 780), muted, 7)
        draw.text((720, 850), _blank(extra, "画册跨页 · 左图右文"), font=fonts.load_font(20), fill=muted)
        _footer(image, "岚坊提案稿 · 画册", theme)
        return image

    if kind == "calendar":
        head = 210
        draw.rectangle((0, 0, width, head), fill=accent)
        draw.text((56, 44), "年度台历", font=fonts.load_font(24), fill=mix(paper, accent, 0.2))
        draw.text((56, 90), brand, font=fonts.fit_font(draw, brand, width - 300, 66, True, 30), fill=paper)
        draw.text((width - 260, 92), "2026", font=fonts.load_font(58, True), fill=gold)
        cols, rows = 4, 3
        cell_w, cell_h = (width - 120) / cols, (height - head - 140) / rows
        for index in range(12):
            col, row = index % cols, index // cols
            x = 60 + col * cell_w
            y = head + 20 + row * cell_h
            draw.rounded_rectangle((x + 8, y + 8, x + cell_w - 16, y + cell_h - 16), 8, fill=mix(paper, accent, 0.05), outline=mix(paper, ink, 0.08))
            draw.text((x + 26, y + 24), "{:02d}".format(index + 1), font=fonts.load_font(30, True), fill=accent)
            draw.text((x + 26, y + 70), "月", font=fonts.load_font(16), fill=muted)
            for line in range(2):
                draw.line((x + 86, y + 40 + line * 22, x + cell_w - 32, y + 40 + line * 22), fill=mix(paper, ink, 0.12), width=3)
        _footer(image, "岚坊提案稿 · 台历", theme)
        return image

    if kind == "namecard":
        image = _vgradient((width, height), mix(paper, ink, 0.04), mix(paper, accent, 0.16))
        draw = ImageDraw.Draw(image)
        draw.text((60, 46), "名片 · 正反两面", font=fonts.load_font(22), fill=muted)
        # 正面
        draw.rounded_rectangle((86, 190, 706, 620), 18, fill=ink)
        draw.rounded_rectangle((110, 214, 682, 596), 12, outline=mix(gold, paper, 0.2), width=2)
        draw.text((150, 270), brand, font=fonts.fit_font(draw, brand, 460, 62, True, 26), fill=paper)
        draw.text((150, 350), _blank(subtitle, "手作生活"), font=fonts.load_font(24), fill=mix(paper, ink, 0.35))
        draw.ellipse((540, 420, 650, 530), outline=gold, width=3)
        draw.text((568, 455), brand[:1], font=fonts.load_font(40, True), fill=gold)
        # 背面
        draw.rounded_rectangle((734, 280, 1354, 710), 18, fill=paper, outline=mix(paper, ink, 0.12), width=2)
        draw.text((784, 330), brand, font=fonts.load_font(30, True), fill=ink)
        _rule(draw, 784, 386, 80, accent, 4)
        rows = [("联系人", "林之遥"), ("电话", "138 0000 0000"), ("邮箱", "hello@example.com"), ("地址", "城市 · 街区 · 门牌")]
        y = 424
        for key, value in rows:
            draw.text((784, y), key, font=fonts.load_font(16), fill=muted)
            draw.text((884, y - 3), value, font=fonts.load_font(20), fill=ink)
            y += 52
        draw.rounded_rectangle((1180, 620, 1290, 660), 4, fill=ink)
        draw.text((1180, 680), "二维码位", font=fonts.load_font(15), fill=muted)
        draw.text((60, 810), _blank(extra, "建议：正面只留标志，信息集中在背面。"), font=fonts.load_font(20), fill=muted)
        return image

    if kind == "badge":
        draw.rectangle((0, 0, width, 190), fill=accent)
        draw.text((56, 50), "工牌 / 胸卡", font=fonts.load_font(26), fill=paper)
        draw.text((56, 96), brand, font=fonts.fit_font(draw, brand, 700, 62, True, 28), fill=paper)
        for index, x in enumerate((150, 780)):
            draw.line((x + 290, 0, x + 290, 150), fill=mix(ink, paper, 0.35), width=8)
            draw.rounded_rectangle((x, 210, x + 580, 760), 18, fill=paper, outline=mix(paper, ink, 0.15), width=2)
            draw.rounded_rectangle((x + 24, 236, x + 556, 286), 12, fill=mix(accent, paper, 0.82))
            if index == 0:
                draw.ellipse((x + 220, 320, x + 360, 460), fill=mix(accent, paper, 0.75))
                draw.text((x + 262, 360), brand[:1], font=fonts.load_font(56, True), fill=accent)
                _center(draw, brand, fonts.fit_font(draw, brand, 480, 42, True, 20), x + 290, 520, ink, 500)
                _center(draw, "设计师 / DESIGNER", fonts.load_font(18), x + 290, 585, muted, 480)
                draw.rounded_rectangle((x + 150, 640, x + 430, 680), 6, fill=ink)
                _center(draw, "NO. 0{}".format(variant + 1), fonts.load_font(17), x + 290, 648, paper, 260)
            else:
                for line in range(4):
                    draw.line((x + 60, 350 + line * 56, x + 520, 350 + line * 56), fill=mix(paper, ink, 0.14), width=12)
                draw.rounded_rectangle((x + 380, 560, x + 520, 700), 6, fill=ink)
                _center(draw, "QR", fonts.load_font(22, True), x + 450, 615, paper, 120)
        draw.text((150, 820), _blank(extra, "正面放姓名与岗位，背面放二维码与须知。"), font=fonts.load_font(20), fill=muted)
        return image

    if kind == "sticker":
        image = Image.new("RGB", (width, height), mix(paper, accent, 0.06))
        draw = ImageDraw.Draw(image)
        draw.text((46, 40), "不干胶 / 模切贴纸", font=fonts.load_font(20), fill=muted)
        positions = [(300, 380, 250, accent), (760, 350, 210, ink), (640, 760, 230, gold)]
        for cx, cy, radius, color in positions:
            _scallop(draw, (cx - radius, cy - radius, cx + radius, cy + radius), color)
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=color)
            draw.ellipse((cx - radius + 22, cy - radius + 22, cx + radius - 22, cy + radius - 22), outline=mix(color, paper, 0.45), width=3)
            text = brand if radius > 220 else brand[:1]
            font = fonts.fit_font(draw, text, radius * 1.3, 46 if radius > 220 else 90, True, 18)
            tw = fonts.text_width(draw, text, font)
            draw.text((cx - tw / 2, cy - getattr(font, "size", 30) / 2 - 4), text, font=font, fill=paper)
        draw.text((46, height - 120), _blank(extra, "圆形模切 · 封口贴 / 品牌贴 / 外卖贴"), font=fonts.load_font(22), fill=muted)
        return image

    if kind == "menu":
        draw.rectangle((0, 0, width, 300), fill=ink)
        draw.text((70, 58), "今日茶单", font=fonts.load_font(26), fill=mix(paper, ink, 0.35))
        draw.text((70, 112), brand, font=fonts.fit_font(draw, brand, width - 140, 76, True, 32), fill=paper)
        draw.text((width - 240, 140), _blank(subtitle, "MENU"), font=fonts.load_font(22), fill=gold)
        sections = [
            ("茶饮", [("山岚乌龙", "22"), ("桂花冷萃", "26"), ("陈皮白茶", "24"), ("手作奶盖", "28")]),
            ("甜点", [("栗子蛋糕", "32"), ("米香布丁", "18"), ("季节果挞", "26")]),
            ("套餐", [("一人茶席", "58"), ("双人茶叙", "108")]),
        ]
        y = 360
        for title, rows in sections:
            draw.text((70, y), title, font=fonts.load_font(26, True), fill=accent)
            _rule(draw, 70, y + 44, 80, gold, 3)
            y += 82
            for name, price in rows:
                draw.text((70, y), name, font=fonts.load_font(22), fill=ink)
                draw.text((width - 170, y), "¥ " + price, font=fonts.load_font(22, True), fill=ink)
                start = 70 + int(fonts.text_width(draw, name, fonts.load_font(22))) + 18
                for x in range(start, width - 200, 14):
                    draw.line((x, y + 26, x + 4, y + 26), fill=mix(paper, ink, 0.25), width=2)
                y += 62
            y += 26
        draw.text((70, height - 120), _blank(extra, "价格与规格以门店当日为准。"), font=fonts.load_font(19), fill=muted)
        return image

    if kind == "car":
        image = _vgradient((width, height), (196, 218, 235), (238, 232, 218))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 660, width, height), fill=(96, 96, 100))
        for x in range(0, width, 180):
            draw.rectangle((x + 40, 760, x + 150, 772), fill=(220, 220, 216))
        draw.rounded_rectangle((210, 300, 1390, 700), 40, fill=paper, outline=(160, 164, 168), width=4)
        draw.rounded_rectangle((300, 250, 700, 360), 30, fill=mix(paper, accent, 0.12))
        draw.rounded_rectangle((760, 250, 1160, 360), 30, fill=mix(paper, accent, 0.12))
        draw.rectangle((210, 470, 1390, 560), fill=accent)
        draw.text((280, 488), brand, font=fonts.fit_font(draw, brand, 620, 50, True, 24), fill=paper)
        draw.text((1090, 490), "138 0000 0000", font=fonts.load_font(28, True), fill=paper)
        draw.ellipse((360, 650, 500, 790), fill=(38, 38, 40))
        draw.ellipse((1100, 650, 1240, 790), fill=(38, 38, 40))
        draw.ellipse((400, 690, 460, 750), fill=(180, 180, 184))
        draw.ellipse((1140, 690, 1200, 750), fill=(180, 180, 184))
        draw.text((270, 830), _blank(subtitle, "车身腰线 ")+"  ·  " + _blank(extra, "电话与二维码放在后轮上方"), font=fonts.load_font(20), fill=(240, 240, 236))
        return image

    if kind == "elevator":
        draw.rectangle((0, 0, width, height), fill=mix(ink, paper, 0.35))
        draw.rectangle((70, 60, width - 70, height - 120), fill=mix(ink, paper, 0.12))
        draw.rectangle((110, 100, width - 110, height - 170), fill=paper)
        draw.rectangle((110, 100, width - 110, 260), fill=accent)
        draw.text((150, 132), "电梯框架", font=fonts.load_font(22), fill=paper)
        draw.text((150, 172), brand, font=fonts.fit_font(draw, brand, width - 320, 48, True, 20), fill=paper)
        draw.ellipse((width / 2 - 180, 380, width / 2 + 180, 740), fill=mix(accent, paper, 0.72))
        draw.text((width / 2 - 60, 500), brand[:1], font=fonts.load_font(120, True), fill=accent)
        _center(draw, _blank(subtitle, "家门口的健康顾问"), fonts.load_font(30, True), width / 2, 820, ink, width - 260)
        fonts.draw_wrapped(draw, _blank(extra, "电话、地址和营业时间放在画面下方。"), fonts.load_font(21), (170, 900, width - 170, 1090), muted, 7)
        draw.rounded_rectangle((170, 1130, 520, 1200), 8, fill=ink)
        _center(draw, "扫码咨询", fonts.load_font(22), 345, 1150, paper, 320)
        _footer(image, "岚坊提案稿 · 电梯广告", theme)
        return image

    if kind == "highway":
        image = _vgradient((width, height), (150, 200, 238), (238, 236, 224))
        draw = ImageDraw.Draw(image)
        draw.ellipse((1180, 80, 1340, 240), fill=(255, 246, 214))
        draw.polygon([(0, 640), (420, 500), (760, 660), (1180, 520), (1600, 650), (1600, 900), (0, 900)], fill=(126, 156, 116))
        draw.polygon([(0, 760), (1600, 720), (1600, 900), (0, 900)], fill=(84, 88, 82))
        for x in (420, 1120):
            draw.rectangle((x, 400, x + 26, 860), fill=(96, 100, 104))
            draw.line((x - 60, 500, x + 40, 430), fill=(96, 100, 104), width=10)
        draw.rectangle((170, 150, 1430, 520), fill=paper)
        draw.rectangle((170, 150, 1430, 520), outline=(70, 74, 78), width=6)
        draw.rectangle((170, 150, 1430, 300), fill=accent)
        draw.text((230, 184), brand, font=fonts.fit_font(draw, brand, 760, 70, True, 28), fill=paper)
        draw.text((230, 350), _blank(subtitle, "向上生长"), font=fonts.load_font(62, True), fill=ink)
        draw.text((230, 440), _blank(extra, "八个字以内，远距离可读"), font=fonts.load_font(24), fill=muted)
        draw.text((1100, 420), "400-000-0000", font=fonts.load_font(28, True), fill=accent)
        return image

    if kind == "inkjet":
        draw.rectangle((0, 0, width, height), fill=(196, 198, 200))
        for x in range(0, width, 220):
            draw.rectangle((x, 0, x + 8, height), fill=(168, 172, 176))
        draw.rectangle((80, 90, width - 80, height - 90), fill=paper)
        draw.rectangle((80, 90, width - 80, 260), fill=accent)
        draw.text((130, 128), "商场围挡 · 喷绘", font=fonts.load_font(22), fill=paper)
        draw.text((130, 170), brand, font=fonts.fit_font(draw, brand, 900, 56, True, 24), fill=paper)
        draw.text((130, 340), _blank(subtitle, "新店预售"), font=fonts.load_font(72, True), fill=ink)
        fonts.draw_wrapped(draw, _blank(extra, "开业时间、地址和权益放在醒目位置。"), fonts.load_font(28), (130, 460, 980, 640), muted, 10)
        draw.rounded_rectangle((1050, 380, 1450, 620), 12, fill=mix(accent, paper, 0.85))
        draw.text((1100, 420), "开业时间", font=fonts.load_font(22), fill=ink)
        draw.text((1100, 470), "12.20", font=fonts.load_font(56, True), fill=accent)
        draw.text((1100, 550), "周六 10:00", font=fonts.load_font(20), fill=muted)
        draw.text((130, 760), "8m × 3m 围挡示意 · 实际以现场测量为准", font=fonts.load_font(18), fill=(240, 240, 236))
        return image

    if kind == "photo":
        draw.rectangle((0, 0, width, height), fill=mix(ink, paper, 0.25))
        draw.rectangle((90, 80, width - 90, height - 80), fill=paper)
        draw.rectangle((120, 110, width - 120, height - 110), fill=mix(accent, paper, 0.35))
        draw.polygon([(120, 700), (420, 380), (640, 560), (860, 340), (1280, 700), (1280, 890), (120, 890)], fill=mix(accent, ink, 0.28))
        draw.ellipse((980, 210, 1100, 330), fill=(255, 244, 204))
        draw.text((160, 150), brand, font=fonts.fit_font(draw, brand, 620, 58, True, 26), fill=paper)
        draw.text((160, 740), _blank(subtitle, "住进风景里"), font=fonts.load_font(46, True), fill=paper)
        draw.text((160, 810), _blank(extra, "酒店大堂写真画面 · 室内灯片"), font=fonts.load_font(20), fill=mix(paper, ink, 0.2))
        draw.text((90, height - 56), "写真布 / 背胶画面 · 以实际打样颜色为准", font=fonts.load_font(17), fill=(240, 240, 236))
        return image

    if kind == "lightbox":
        image = Image.new("RGB", (width, height), (16, 20, 28))
        draw = ImageDraw.Draw(image)
        for x in range(0, width, 160):
            draw.line((x, 0, x, height), fill=(26, 30, 40), width=2)
        draw.rectangle((0, 760, width, height), fill=(28, 30, 36))
        draw.rounded_rectangle((190, 140, 890, 980), 18, fill=(20, 22, 28), outline=(60, 62, 70), width=4)
        draw.rounded_rectangle((230, 180, 850, 940), 10, fill=mix(accent, (0, 0, 0), 0.15))
        glow = Image.new("RGB", (width, height), (0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        gdraw.rounded_rectangle((230, 180, 850, 940), 10, fill=accent)
        image = Image.blend(image, glow.filter(ImageFilter.GaussianBlur(70)), 0.35)
        draw = ImageDraw.Draw(image)
        _center(draw, brand, fonts.fit_font(draw, brand, 520, 70, True, 30), 540, 400, paper, 540)
        _center(draw, _blank(subtitle, "深夜也出炉"), fonts.load_font(28), 540, 520, paper, 480)
        draw.ellipse((430, 650, 650, 870), outline=paper, width=3)
        draw.text((520, 740), brand[:1], font=fonts.load_font(64, True), fill=paper)
        draw.text((190, 1020), "立式灯箱 · 夜间发光示意", font=fonts.load_font(22), fill=(180, 184, 192))
        return image

    if kind == "board":
        draw.rectangle((0, 0, width, height), fill=(238, 236, 230))
        draw.rectangle((80, 60, width - 80, height - 80), fill=paper, outline=mix(paper, ink, 0.12), width=3)
        draw.rectangle((80, 60, width - 80, 210), fill=accent)
        draw.text((130, 92), "校园开放日", font=fonts.load_font(24), fill=mix(paper, accent, 0.2))
        draw.text((130, 132), brand, font=fonts.fit_font(draw, brand, 900, 52, True, 22), fill=paper)
        cols = [("活动流程", ["09:00 签到", "09:30 校园参观", "10:30 课程体验", "11:30 咨询答疑"]),
                ("路线指引", ["签到台 → 展厅", "展厅 → 教学楼", "教学楼 → 操场", "操场 → 咨询区"]),
                ("咨询方式", ["招生办：一层 102", "电话：0000-000000", "时间：周一至周五", "扫码预约到校"])]
        col_w = (width - 260) / 3
        for index, (title, rows) in enumerate(cols):
            x = 130 + index * col_w
            draw.rounded_rectangle((x, 280, x + col_w - 30, 740), 12, fill=mix(paper, accent, 0.05), outline=mix(paper, ink, 0.07))
            draw.text((x + 26, 310), title, font=fonts.load_font(26, True), fill=ink)
            _rule(draw, x + 26, 358, 58, gold, 3)
            for row_index, row in enumerate(rows):
                draw.text((x + 26, 400 + row_index * 62), row, font=fonts.load_font(20), fill=muted)
        draw.text((130, 790), _blank(extra, "展板信息按「流程 / 路线 / 咨询」三栏排。"), font=fonts.load_font(19), fill=muted)
        return image

    if kind == "rollup":
        image = Image.new("RGB", (width, height), mix(paper, ink, 0.08))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, height - 120, width, height), fill=(50, 52, 56))
        draw.rectangle((60, 40, width - 60, height - 120), fill=paper, outline=mix(paper, ink, 0.12), width=3)
        draw.rectangle((60, 40, width - 60, 300), fill=accent)
        _center(draw, "易拉宝", fonts.load_font(22), width / 2, 70, paper, 300)
        _center(draw, brand, fonts.fit_font(draw, brand, width - 200, 62, True, 26), width / 2, 160, paper, width - 200)
        _center(draw, _blank(subtitle, "来自山野的甜"), fonts.load_font(26), width / 2, 246, paper, width - 180)
        draw.ellipse((width / 2 - 130, 360, width / 2 + 130, 620), fill=mix(accent, paper, 0.72))
        draw.text((width / 2 - 40, 440), brand[:1], font=fonts.load_font(80, True), fill=accent)
        points = [item.strip() for item in _blank(extra, "门店现烤\n礼盒可选\n到店试吃").split("\n") if item.strip()][:3]
        y = 670
        for point in points:
            draw.rounded_rectangle((100, y, width - 100, y + 62), 8, fill=mix(paper, accent, 0.08))
            draw.text((126, y + 16), point, font=fonts.load_font(22), fill=ink)
            y += 78
        draw.rounded_rectangle((100, 950, width - 100, 1030), 10, fill=ink)
        _center(draw, "扫码领取到店礼", fonts.load_font(22), width / 2, 972, paper, width - 240)
        draw.text((60, 1100), "80 × 200cm 展架 · 底部配重底座", font=fonts.load_font(17), fill=muted)
        return image

    _footer(image, "岚坊提案稿 · {}".format(label), theme)
    return image


def render_vi(brand: str, subtitle: str, style: str, extra: str, variant: int, accents) -> Image.Image:
    theme = _theme(style, variant, accents)
    width, height = 1600, 1100
    image = Image.new("RGB", (width, height), mix(theme["paper"], theme["ink"], 0.03))
    draw = ImageDraw.Draw(image)
    draw.text((60, 46), "品牌视觉基础规范 / VI", font=fonts.load_font(22), fill=theme["muted"])
    draw.text((60, 82), brand, font=fonts.fit_font(draw, brand, 900, 70, True, 30), fill=theme["ink"])
    # 标志
    draw.rounded_rectangle((60, 200, 500, 560), 14, fill=theme["ink"])
    draw.ellipse((210, 290, 350, 430), outline=theme["gold"], width=6)
    draw.text((256, 322), brand[:1], font=fonts.load_font(70, True), fill=theme["paper"])
    draw.text((130, 490), "主标志 / 横版", font=fonts.load_font(18), fill=mix(theme["paper"], theme["ink"], 0.3))
    draw.rounded_rectangle((530, 200, 970, 560), 14, fill=theme["paper"], outline=mix(theme["paper"], theme["ink"], 0.12), width=2)
    draw.rounded_rectangle((580, 260, 920, 500), 10, fill=mix(theme["accent"], theme["paper"], 0.9))
    draw.text((650, 330), brand, font=fonts.fit_font(draw, brand, 260, 44, True, 20), fill=theme["ink"])
    draw.text((600, 520), "反白应用", font=fonts.load_font(18), fill=theme["muted"])
    # 标准色
    draw.rounded_rectangle((1000, 200, 1540, 560), 14, fill=theme["paper"], outline=mix(theme["paper"], theme["ink"], 0.12), width=2)
    draw.text((1030, 228), "标准色", font=fonts.load_font(20, True), fill=theme["ink"])
    colors = [theme["accent"], theme["ink"], theme["gold"], mix(theme["accent"], theme["paper"], 0.55)]
    for index, color in enumerate(colors):
        x = 1030 + index * 122
        draw.rounded_rectangle((x, 280, x + 100, 400), 8, fill=color)
        draw.text((x, 412), "#{:02X}{:02X}{:02X}".format(*color), font=fonts.load_font(14), fill=theme["muted"])
    # 字体
    draw.rounded_rectangle((60, 600, 770, 940), 14, fill=theme["paper"], outline=mix(theme["paper"], theme["ink"], 0.12), width=2)
    draw.text((90, 626), "中文字体", font=fonts.load_font(19), fill=theme["muted"])
    draw.text((90, 664), brand, font=fonts.load_font(58, True), fill=theme["ink"])
    draw.text((90, 744), "思源黑体 / 标题 600", font=fonts.load_font(22), fill=theme["muted"])
    draw.text((90, 786), "正文使用 400，行距 1.6，避免一行超过 28 字。", font=fonts.load_font(19), fill=theme["muted"])
    draw.text((90, 860), "用于门头、画册、包装与线上物料。", font=fonts.load_font(19), fill=theme["muted"])
    # 应用
    draw.rounded_rectangle((800, 600, 1540, 940), 14, fill=theme["accent"])
    draw.text((830, 626), "基础应用", font=fonts.load_font(20), fill=mix(theme["paper"], theme["accent"], 0.2))
    for index, title in enumerate(("名片", "信封", "纸袋")):
        x = 840 + index * 230
        draw.rounded_rectangle((x, 680, x + 190, 850), 8, fill=mix(theme["paper"], theme["accent"], 0.12))
        draw.text((x + 24, 704), brand, font=fonts.load_font(18, True), fill=theme["paper"])
        draw.line((x + 24, 748, x + 160, 748), fill=mix(theme["paper"], theme["accent"], 0.4), width=2)
        draw.text((x + 24, 800), title, font=fonts.load_font(16), fill=mix(theme["paper"], theme["accent"], 0.25))
    draw.text((60, 980), _blank(extra, "VI 先确定标志、标准色和字体，再扩展到物料。"), font=fonts.load_font(20), fill=theme["muted"])
    _footer(image, "岚坊提案稿 · VI 基础规范", theme)
    return image


def render_installation(kind: str, brand: str, subtitle: str, style: str, material: str, extra: str, variant: int, accents) -> Image.Image:
    theme = _theme(style, variant, accents)
    mode = kind.split(":", 1)[-1] if ":" in kind else "default"
    width, height = 1400, 980
    palettes = {
        "wedding": ((250, 244, 238), (226, 202, 190), (196, 152, 132), (250, 236, 226)),
        "meeting": ((16, 20, 34), (40, 44, 70), theme["accent"], (226, 232, 244)),
        "event": (mix(theme["paper"], theme["accent"], 0.2), mix(theme["accent"], theme["paper"], 0.4), theme["accent"], theme["ink"]),
        "default": (mix(theme["paper"], theme["ink"], 0.08), mix(theme["ink"], theme["accent"], 0.3), theme["accent"], theme["paper"]),
    }
    bg, floor, accent, ink = palettes.get(mode, palettes["default"])
    image = _vgradient((width, height), mix(bg, (255, 255, 255), 0.25), mix(bg, theme["ink"], 0.25))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 720, width, height), fill=mix(floor, theme["ink"], 0.35))
    for y in range(740, height, 34):
        draw.line((0, y, width, y), fill=mix(floor, theme["ink"], 0.55), width=2)
    # 拱门
    arch_box = (330, 180, 1070, 800)
    draw.arc(arch_box, 180, 360, fill=accent, width=54)
    draw.line((330, 490, 330, 800), fill=accent, width=54)
    draw.line((1070, 490, 1070, 800), fill=accent, width=54)
    draw.ellipse((250, 620, 380, 750), fill=accent)
    draw.ellipse((1020, 620, 1150, 750), fill=accent)
    # 灯带
    for index in range(9):
        x = 390 + index * 78
        draw.ellipse((x, 250, x + 14, 264), fill=(255, 244, 206))
        draw.line((x + 6, 264, x + 6, 330), fill=mix(accent, (255, 255, 255), 0.3), width=2)
    # 中心标牌
    plate = render_sign_plate(brand, material or "亚克力", theme, (460, 100))
    image.paste(plate, (470, 400), plate)
    _center(draw, _blank(subtitle, "节日主题美陈"), fonts.load_font(30), width / 2, 540, ink, 700)
    fonts.draw_wrapped(draw, _blank(extra, "先定拍照点，再安排灯带与花艺。"), fonts.load_font(21), (470, 600, 1050, 690), mix(ink, theme["paper"], 0.2), 7)
    # 花艺 / 道具
    if mode == "wedding":
        for x, y, r in ((280, 760, 44), (340, 810, 34), (1080, 770, 40), (1010, 820, 30)):
            draw.ellipse((x - r, y - r, x + r, y + r), fill=(248, 226, 218))
    elif mode == "meeting":
        draw.rectangle((170, 600, 1230, 660), fill=mix(theme["accent"], theme["ink"], 0.3))
        draw.rectangle((300, 700, 1100, 760), fill=mix(theme["ink"], (255, 255, 255), 0.1))
    else:
        for x in (200, 1180):
            draw.rectangle((x, 680, x + 22, 860), fill=theme["ink"])
            draw.ellipse((x - 30, 620, x + 52, 704), fill=mix(theme["accent"], theme["ink"], 0.2))
    _footer(image, "岚坊提案稿 · {}".format({"wedding": "婚礼美陈", "meeting": "会议美陈", "event": "活动美陈"}.get(mode, "美陈")), theme)
    return image


def render_booth(brand: str, subtitle: str, style: str, material: str, extra: str, variant: int, accents) -> Image.Image:
    theme = _theme(style, variant, accents)
    width, height = 1600, 1000
    image = _vgradient((width, height), mix(theme["ink"], (255, 255, 255), 0.55), mix(theme["ink"], (0, 0, 0), 0.25))
    draw = ImageDraw.Draw(image)
    # 地面
    draw.polygon([(0, 760), (1600, 760), (1600, 1000), (0, 1000)], fill=mix(theme["ink"], (255, 255, 255), 0.18))
    for x in range(-200, 1800, 120):
        draw.line((800, 760, x, 1000), fill=mix(theme["ink"], (255, 255, 255), 0.28), width=2)
    # 背墙
    draw.polygon([(170, 160), (1430, 160), (1430, 700), (170, 700)], fill=mix(theme["paper"], theme["accent"], 0.06))
    draw.rectangle((170, 160, 1430, 300), fill=theme["accent"])
    draw.text((220, 196), brand, font=fonts.fit_font(draw, brand, 760, 62, True, 28), fill=theme["paper"])
    draw.text((220, 282), _blank(subtitle, "智造未来"), font=fonts.load_font(24), fill=mix(theme["paper"], theme["accent"], 0.2))
    # 屏幕
    draw.rectangle((900, 340, 1380, 620), fill=theme["ink"])
    for index in range(3):
        draw.rectangle((930, 380 + index * 76, 1350, 404 + index * 76), fill=mix(theme["accent"], theme["paper"], 0.2 + index * 0.2))
    # 展台
    draw.polygon([(280, 700), (760, 700), (820, 830), (230, 830)], fill=mix(theme["paper"], theme["ink"], 0.12))
    draw.polygon([(230, 830), (820, 830), (820, 900), (230, 900)], fill=mix(theme["paper"], theme["ink"], 0.28))
    plate = render_sign_plate(brand, material or "亚克力", theme, (360, 62))
    image.paste(plate, (330, 720), plate)
    # 射灯
    for x in (350, 800, 1250):
        draw.line((x, 0, x + 50, 170), fill=mix(theme["accent"], (255, 255, 255), 0.4), width=5)
        draw.ellipse((x + 38, 155, x + 62, 179), fill=(255, 244, 210))
    fonts.draw_wrapped(draw, _blank(extra, "展位按「品牌墙 — 屏幕 — 接待台」三段布置，动线留出 1.2 米。"), fonts.load_font(21), (220, 880, 1380, 950), theme["paper"], 7)
    _footer(image, "岚坊提案稿 · 展台", theme)
    return image


def render_ecom(kind: str, brand: str, subtitle: str, extra: str, style: str, variant: int, accents) -> Image.Image:
    theme = _theme(style, variant, accents)
    mode = kind.split(":", 1)[-1] if ":" in kind else "square"
    sizes = {"square": (1200, 1200), "banner": (1600, 600), "live": (1080, 1440), "moments": (1080, 1080), "travel": (1080, 1440)}
    width, height = sizes.get(mode, sizes["square"])
    if mode == "banner":
        image = _vgradient((width, height), mix(theme["ink"], theme["accent"], 0.35), theme["ink"])
        draw = ImageDraw.Draw(image)
        draw.text((80, 90), brand, font=fonts.fit_font(draw, brand, 620, 58, True, 26), fill=theme["paper"])
        draw.text((80, 170), _blank(subtitle, "年末会员日"), font=fonts.load_font(64, True), fill=mix(theme["gold"], (255, 255, 255), 0.25))
        draw.text((80, 270), _blank(extra, "全场好物 · 会员专享"), font=fonts.load_font(26), fill=mix(theme["paper"], theme["ink"], 0.25))
        draw.rounded_rectangle((80, 370, 360, 460), 12, fill=theme["accent"])
        _center(draw, "立即查看 →", fonts.load_font(24, True), 220, 394, theme["paper"], 260)
        draw.ellipse((1030, 80, 1510, 540), fill=mix(theme["accent"], theme["paper"], 0.35))
        draw.rounded_rectangle((1160, 170, 1380, 460), 22, fill=theme["paper"])
        draw.text((1210, 260), brand[:2], font=fonts.load_font(52, True), fill=theme["accent"])
        _footer(image, "岚坊提案稿 · Banner", theme)
        return image
    if mode == "live":
        image = Image.new("RGB", (width, height), mix(theme["paper"], theme["accent"], 0.08))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, width, 210), fill=theme["accent"])
        draw.text((60, 54), "直播中", font=fonts.load_font(26, True), fill=theme["paper"])
        draw.ellipse((60, 120, 84, 144), fill=(255, 90, 90))
        draw.text((100, 114), "今晚 20:00", font=fonts.load_font(22), fill=theme["paper"])
        draw.text((60, 240), brand, font=fonts.fit_font(draw, brand, width - 120, 58, True, 26), fill=theme["ink"])
        draw.text((60, 320), _blank(subtitle, "今晚八点开播"), font=fonts.load_font(40, True), fill=theme["accent"])
        for index in range(2):
            y = 430 + index * 330
            draw.rounded_rectangle((60, y, width - 60, y + 290), 14, fill=theme["paper"], outline=mix(theme["paper"], theme["ink"], 0.1), width=2)
            draw.rounded_rectangle((90, y + 30, 310, y + 260), 10, fill=mix(theme["accent"], theme["paper"], 0.82))
            draw.text((140, y + 100), brand[:1], font=fonts.load_font(74, True), fill=theme["accent"])
            draw.text((340, y + 50), ["招牌茶饮礼盒", "门店同款茶点"][index], font=fonts.load_font(28, True), fill=theme["ink"])
            draw.text((340, y + 110), "直播专享价", font=fonts.load_font(20), fill=theme["muted"])
            draw.text((340, y + 150), "¥ 88", font=fonts.load_font(44, True), fill=theme["accent"])
            draw.rounded_rectangle((340, y + 220, 560, y + 268), 24, fill=theme["ink"])
            _center(draw, "点击购买", fonts.load_font(19), 450, y + 232, theme["paper"], 200)
        draw.text((60, 1130), _blank(extra, "直播间背景 · 预留主播站位与商品贴片"), font=fonts.load_font(20), fill=theme["muted"])
        _footer(image, "岚坊提案稿 · 直播背景", theme)
        return image
    if mode == "moments":
        image = Image.new("RGB", (width, height), theme["paper"])
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, width, 620), fill=theme["accent"])
        draw.ellipse((680, -120, 1180, 380), fill=mix(theme["accent"], theme["paper"], 0.18))
        draw.text((70, 90), brand, font=fonts.fit_font(draw, brand, 700, 54, True, 24), fill=theme["paper"])
        draw.text((70, 200), _blank(subtitle, "月卡限时"), font=fonts.load_font(82, True), fill=theme["paper"])
        draw.text((70, 330), _blank(extra, "新客到店再减 50 元"), font=fonts.load_font(30), fill=mix(theme["paper"], theme["accent"], 0.2))
        draw.text((70, 430), "¥ 199", font=fonts.load_font(96, True), fill=theme["gold"])
        draw.text((430, 500), "/ 月", font=fonts.load_font(28), fill=mix(theme["paper"], theme["accent"], 0.3))
        for index, row in enumerate(("不限次数", "私教体验", "到店礼包")):
            y = 690 + index * 82
            draw.rounded_rectangle((70, y, 560, y + 60), 8, fill=mix(theme["paper"], theme["accent"], 0.08))
            draw.text((94, y + 14), row, font=fonts.load_font(24), fill=theme["ink"])
        draw.rounded_rectangle((760, 700, 1010, 950), 8, fill=theme["ink"])
        _center(draw, "二维码位", fonts.load_font(22), 885, 805, theme["paper"], 200)
        draw.text((70, 990), "朋友圈海报 · 1080 × 1080", font=fonts.load_font(18), fill=theme["muted"])
        return image
    if mode == "travel":
        image = _vgradient((width, height), (150, 206, 226), (244, 232, 206))
        draw = ImageDraw.Draw(image)
        draw.ellipse((720, 90, 910, 280), fill=(255, 244, 196))
        draw.polygon([(0, 700), (330, 430), (620, 700), (900, 470), (1080, 700), (1080, 930), (0, 930)], fill=(90, 148, 140))
        draw.polygon([(0, 800), (1080, 760), (1080, 1000), (0, 1000)], fill=(84, 172, 190))
        for y in range(820, 1000, 26):
            draw.line((40, y, 1040, y - 6), fill=(206, 236, 240), width=3)
        draw.text((70, 90), brand, font=fonts.fit_font(draw, brand, 620, 52, True, 24), fill=(255, 255, 255))
        draw.text((70, 980), _blank(subtitle, "去看海吧"), font=fonts.load_font(76, True), fill=(28, 46, 54))
        draw.text((70, 1090), _blank(extra, "三天两夜 · 海岛慢行 · 报名截止 12.20"), font=fonts.load_font(24), fill=(42, 66, 72))
        draw.rounded_rectangle((70, 1190, 420, 1280), 12, fill=theme["accent"])
        _center(draw, "立即报名", fonts.load_font(26, True), 245, 1216, theme["paper"], 320)
        draw.text((70, 1330), "旅游邀约海报 · 竖版", font=fonts.load_font(18), fill=(60, 84, 88))
        return image
    # square
    image = Image.new("RGB", (width, height), theme["paper"])
    draw = ImageDraw.Draw(image)
    draw.ellipse((270, 220, 930, 880), fill=mix(theme["accent"], theme["paper"], 0.84))
    draw.rounded_rectangle((480, 300, 720, 760), 30, fill=theme["accent"])
    draw.text((540, 420), brand[:2], font=fonts.load_font(54, True), fill=theme["paper"])
    draw.text((80, 80), brand, font=fonts.fit_font(draw, brand, 900, 60, True, 26), fill=theme["ink"])
    draw.text((80, 158), _blank(subtitle, "山野花蜜"), font=fonts.load_font(28), fill=theme["muted"])
    points = [part.strip() for part in _blank(extra, "原产地 / 0 添加 / 礼盒装").replace("、", "\n").replace("，", "\n").split("\n") if part.strip()][:3]
    y = 920
    for point in points:
        draw.rounded_rectangle((80, y, 1120, y + 72), 12, fill=mix(theme["paper"], theme["accent"], 0.08))
        draw.text((110, y + 18), point[:30], font=fonts.load_font(26), fill=theme["ink"])
        y += 82
    draw.text((80, 1090), "电商主图 · 卖点不超过三条", font=fonts.load_font(18), fill=theme["muted"])
    return image


def render_feature(
    feature_id: str,
    brand: str,
    industry: str = "",
    style: str = "新中式",
    material: str = "",
    mood: str = "",
    extra: str = "",
    subtitle: str = "",
    variant: int = 0,
    accents=None,
) -> Image.Image:
    feature = catalog.get(feature_id)
    if feature is None:
        raise ValueError("不支持的设计类型")
    brand = _blank(brand, "未命名品牌")
    family = feature["family"]
    size = tuple(feature["size"])
    if family == "wall":
        theme_name = _wall_theme_name(style, industry, extra, mood)
        return render_wall(brand, brand, theme_name, None, style)
    if family == "relief":
        return render_relief_wall(brand, subtitle, style, material, extra, variant, accents)
    if family == "landscape":
        return render_landscape(brand, style, variant, accents)
    if family == "storefront":
        return render_storefront(brand, industry, style, material, mood, extra, subtitle, variant, accents)
    if family.startswith("print:"):
        return render_print(family.split(":", 1)[1], size, brand, industry, style, material, mood, extra, subtitle, variant, accents)
    if family == "logo":
        return render_logo(brand, style, variant, accents)
    if family == "vi":
        return render_vi(brand, subtitle, style, extra, variant, accents)
    if family == "ip":
        return render_ip(brand, style, subtitle, variant, accents)
    if family.startswith("installation"):
        return render_installation(family, brand, subtitle, style, material, extra, variant, accents)
    if family == "booth":
        return render_booth(brand, subtitle, style, material, extra, variant, accents)
    if family == "sign_system":
        return render_sign_system(brand, style, material, variant, accents)
    if family == "event":
        return render_event(brand, subtitle, style, extra, variant, accents)
    if family == "packaging":
        return render_packaging(brand, material, style, subtitle, variant, accents)
    if family.startswith("ecom:"):
        return render_ecom(family, brand, subtitle, extra, style, variant, accents)
    raise ValueError("这个设计类型还没有渲染器")
