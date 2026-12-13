"""视频生成的本地分镜与动态预览。接入视频服务时可由外部完成。"""

from __future__ import annotations

import io

from PIL import Image, ImageDraw, ImageFilter

from app import fonts
from app.colors import mix
from app.render_design import render_sign_plate

KINDS = {
    "digital_human": {
        "name": "数字人",
        "tag": "AI 口播",
        "scenes": [
            ("开场", "数字人正面出镜，报出品牌与门店位置。"),
            ("讲解", "镜头推近，介绍主推产品或服务。"),
            ("卖点", "屏幕侧边弹出三条卖点与价格。"),
            ("行动", "回到正面，提示到店或私信咨询。"),
        ],
    },
    "viral_remake": {
        "name": "爆款复刻",
        "tag": "结构复刻",
        "scenes": [
            ("钩子", "前三秒用反差画面留住注意力。"),
            ("对比", "左右分屏展示前后变化。"),
            ("细节", "特写产品与使用过程。"),
            ("转化", "评论区置顶活动信息。"),
        ],
    },
    "keyframe_anim": {
        "name": "首尾帧动画",
        "tag": "首尾帧",
        "scenes": [
            ("首帧", "上传起始画面，确定构图。"),
            ("过渡", "加入推拉与光影变化。"),
            ("转场", "主体放大并切换背景。"),
            ("尾帧", "落在品牌 LOGO 与联系方式。"),
        ],
    },
    "live_clip": {
        "name": "直播切片",
        "tag": "高光剪辑",
        "scenes": [
            ("高光", "截取情绪最高、信息最密的一段。"),
            ("字幕", "自动放大关键词并加字幕条。"),
            ("产品", "插入商品卡与价格贴片。"),
            ("收尾", "引导关注与下一场直播预约。"),
        ],
    },
}

ACCENTS = {
    "digital_human": (234, 179, 8),
    "viral_remake": (14, 165, 233),
    "keyframe_anim": (139, 92, 246),
    "live_clip": (100, 116, 139),
}


def _person(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: float, color) -> None:
    draw.ellipse((cx - 42 * scale, cy - 150 * scale, cx + 42 * scale, cy - 66 * scale), fill=color)
    draw.rounded_rectangle((cx - 92 * scale, cy - 60 * scale, cx + 92 * scale, cy + 120 * scale), int(50 * scale), fill=color)


def render_frame(kind: str, brand: str, subtitle: str, index: int, width: int = 1280, height: int = 720) -> Image.Image:
    accent = ACCENTS.get(kind, (0, 214, 255))
    image = Image.new("RGB", (width, height), (14, 18, 30))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        draw.line((0, y, width, y), fill=mix((20, 26, 42), (8, 10, 18), y / height))
    # 背景光
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((width * 0.2, -180, width * 0.8, height * 0.7), fill=accent + (46,))
    image = Image.alpha_composite(image.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(90))).convert("RGB")
    draw = ImageDraw.Draw(image)

    if kind == "viral_remake":
        for side in (0, 1):
            x = 90 + side * 570
            draw.rounded_rectangle((x, 120, x + 500, 600), 24, fill=(28, 34, 50), outline=(70, 80, 104), width=3)
            draw.rounded_rectangle((x + 26, 160, x + 474, 540), 14, fill=mix(accent, (18, 22, 34), 0.35 + side * 0.3))
            _person(draw, x + 250, 430, 1.0, mix((220, 210, 200), accent, 0.2 + side * 0.3))
            draw.text((x + 40, 570), "Before" if side == 0 else "After", font=fonts.load_font(24, True), fill=(230, 236, 248))
    elif kind == "keyframe_anim":
        for side, label in ((0, "首帧 A"), (1, "尾帧 B")):
            x = 100 + side * 570
            draw.rounded_rectangle((x, 150, x + 500, 560), 18, fill=(30, 36, 54), outline=(80, 90, 116), width=3)
            draw.ellipse((x + 150, 230, x + 350, 430), fill=mix(accent, (30, 36, 54), 0.35 + side * 0.3))
            draw.text((x + 34, 500), label, font=fonts.load_font(24, True), fill=(220, 230, 246))
        draw.line((620, 360, 720, 360), fill=(255, 255, 255), width=4)
        draw.polygon([(720, 344), (750, 360), (720, 376)], fill=(255, 255, 255))
    elif kind == "live_clip":
        for row in range(2):
            for col in range(3):
                x = 90 + col * 380
                y = 130 + row * 250
                draw.rounded_rectangle((x, y, x + 340, y + 210), 14, fill=(30, 36, 54), outline=(70, 80, 104), width=2)
                draw.ellipse((x + 120, y + 40, x + 220, y + 140), fill=mix(accent, (30, 36, 54), 0.2 + 0.2 * col))
                draw.text((x + 18, y + 170), "片段 {:02d}".format(row * 3 + col + 1), font=fonts.load_font(16), fill=(180, 194, 218))
    else:
        # 数字人 / 口播
        draw.rounded_rectangle((0, height - 90, width, height), fill=(10, 12, 20))
        draw.ellipse((width / 2 - 260, 120, width / 2 + 260, 640), fill=(26, 32, 48))
        _person(draw, width // 2, 570, 1.7, mix((223, 214, 202), accent, 0.12))
        # 桌面
        draw.rectangle((width / 2 - 360, 620, width / 2 + 360, 650), fill=(60, 66, 84))
        draw.rounded_rectangle((width / 2 - 300, 650, width / 2 + 300, 700), 12, fill=(38, 44, 62))
        # 声波
        for i in range(18):
            h = 12 + abs((i * 37 + index * 23) % 46)
            draw.rounded_rectangle((width / 2 + 330 + i * 12, 380 - h, width / 2 + 336 + i * 12, 380 + h), 3, fill=accent)
        # 补光灯
        draw.ellipse((110, 150, 290, 330), outline=(255, 238, 196), width=10)
        draw.ellipse((140, 180, 260, 300), fill=(255, 244, 210))
        # 提词屏
        draw.rounded_rectangle((950, 150, 1200, 360), 10, fill=(20, 26, 40), outline=(70, 82, 108), width=2)
        for line in range(5):
            draw.line((980, 190 + line * 30, 1160 - (line % 3) * 30, 190 + line * 30), fill=(80, 96, 124), width=8)

    # 品牌条与字幕
    plate = render_sign_plate(brand or "岚坊", "亚克力发光字", {"ink": (22, 26, 40), "paper": (255, 250, 240), "gold": accent, "accent": accent}, (300, 58))
    image.paste(plate, (54, 44), plate)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((54, 116, 250, 152), 18, fill=accent)
    draw.text((70, 122), KINDS.get(kind, {}).get("tag", "AI 视频"), font=fonts.load_font(16, True), fill=(8, 14, 24))
    draw.rounded_rectangle((60, height - 82, width - 60, height - 28), 10, fill=(0, 0, 0))
    caption = subtitle or KINDS.get(kind, {}).get("scenes", [("", "示例字幕")])[0][1]
    draw.text((86, height - 70), "0{} · {}".format(index + 1, caption[:34]), font=fonts.load_font(25), fill=(240, 244, 252))
    draw.text((width - 240, 54), "AI 分镜示意", font=fonts.load_font(17), fill=(150, 166, 194))
    return image


def storyboard(kind: str, brand: str, prompt: str, duration: int = 15) -> list[dict]:
    data = KINDS.get(kind, KINDS["digital_human"])
    scenes = data["scenes"]
    total = max(6, min(60, int(duration or 15)))
    step = total / len(scenes)
    result = []
    for index, (title, visual) in enumerate(scenes):
        result.append({
            "index": index + 1,
            "time": "{:.1f}s - {:.1f}s".format(index * step, (index + 1) * step),
            "title": title,
            "visual": visual,
            "caption": "{}{}".format(brand or "品牌", prompt and "｜" + prompt[:24] or ""),
        })
    return result


def make_gif(frames: list[Image.Image]) -> bytes:
    small = [frame.resize((640, 360), Image.Resampling.LANCZOS) for frame in frames]
    sequence = []
    for index, frame in enumerate(small):
        sequence.append(frame)
        if index + 1 < len(small):
            blend = Image.blend(frame, small[index + 1], 0.5)
            sequence.append(blend)
    buffer = io.BytesIO()
    sequence[0].save(buffer, format="GIF", save_all=True, append_images=sequence[1:], duration=700, loop=0, optimize=True)
    return buffer.getvalue()


def generate(kind: str, brand: str, prompt: str, duration: int = 15) -> dict:
    if kind not in KINDS:
        raise ValueError("不支持的视频类型")
    frames = [render_frame(kind, brand, prompt, index) for index in range(4)]
    return {
        "frames": frames,
        "gif": make_gif(frames),
        "storyboard": storyboard(kind, brand, prompt, duration),
        "kind": kind,
        "name": KINDS[kind]["name"],
    }
