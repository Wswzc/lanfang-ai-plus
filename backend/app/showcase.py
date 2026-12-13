"""门户与分类卡的示例预览图，按需生成并落盘缓存。"""

from __future__ import annotations

import io
import threading
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from app import catalog, freegen, fonts, model3d, render_ext, storage, store, video
from app.colors import mix

CACHE = storage.DATA / "showcase"
_locks: dict[str, threading.Lock] = {}
_guard = threading.Lock()


def _lock_for(key: str) -> threading.Lock:
    with _guard:
        if key not in _locks:
            _locks[key] = threading.Lock()
        return _locks[key]


def _vector_art() -> Image.Image:
    width, height = 1200, 800
    image = freegen.local_generate("矢量分层 抽象几何 蓝紫渐变", "科技", "4:3", "SVG")
    draw = ImageDraw.Draw(image)
    for x, y, color in ((250, 220, (255, 255, 255)), (620, 330, (255, 255, 255)), (880, 520, (255, 255, 255))):
        draw.ellipse((x - 7, y - 7, x + 7, y + 7), fill=color)
        draw.ellipse((x - 16, y - 16, x + 16, y + 16), outline=color, width=2)
    draw.line((250, 220, 620, 330), fill=(255, 255, 255), width=2)
    draw.line((620, 330, 880, 520), fill=(255, 255, 255), width=2)
    draw.rounded_rectangle((60, height - 120, 420, height - 50), 16, fill=(255, 255, 255))
    draw.text((86, height - 106), "SVG · 8 层色块", font=fonts.load_font(28, True), fill=(24, 36, 64))
    return image


def _tools_art() -> Image.Image:
    width, height = 1200, 800
    image = Image.new("RGB", (width, height), (242, 247, 255))
    draw = ImageDraw.Draw(image)
    labels = ["智能抠图", "背景替换", "画质优化", "智能扩图", "AI 消除", "多尺寸", "商品精修", "图像识别"]
    colors = [(99, 102, 241), (14, 165, 233), (16, 185, 129), (245, 158, 11), (244, 63, 94), (139, 92, 246), (6, 182, 212), (132, 204, 22)]
    for index, label in enumerate(labels):
        col, row = index % 4, index // 4
        x = 60 + col * 275
        y = 130 + row * 290
        draw.rounded_rectangle((x, y, x + 245, y + 240), 20, fill=(255, 255, 255), outline=(230, 236, 246), width=2)
        draw.rounded_rectangle((x + 26, y + 28, x + 96, y + 98), 18, fill=colors[index])
        draw.ellipse((x + 46, y + 48, x + 76, y + 78), fill=(255, 255, 255))
        draw.text((x + 26, y + 126), label, font=fonts.load_font(24, True), fill=(30, 41, 59))
        draw.text((x + 26, y + 172), "一键处理", font=fonts.load_font(18), fill=(130, 144, 166))
    return image


def _upscale_art() -> Image.Image:
    art = render_ext.render_feature("poster", "山岚茶铺", "餐饮", "复古", "纸张", "热闹", "周末见面吧", "周末市集 · 河岸广场", 0)
    width, height = 1200, 800
    art = art.resize((width, height), Image.Resampling.LANCZOS)
    blurred = art.resize((300, 200), Image.Resampling.BILINEAR).resize((width, height), Image.Resampling.NEAREST).filter(ImageFilter.GaussianBlur(2))
    canvas = Image.new("RGB", (width, height))
    canvas.paste(blurred.crop((0, 0, width // 2, height)), (0, 0))
    canvas.paste(art.crop((width // 2, 0, width, height)), (width // 2, 0))
    draw = ImageDraw.Draw(canvas)
    draw.line((width // 2, 0, width // 2, height), fill=(255, 255, 255), width=4)
    draw.rounded_rectangle((40, height - 120, 300, height - 60), 28, fill=(20, 30, 50))
    draw.text((76, height - 108), "原图", font=fonts.load_font(24), fill=(255, 255, 255))
    draw.rounded_rectangle((width - 300, height - 120, width - 40, height - 60), 28, fill=(0, 214, 255))
    draw.text((width - 260, height - 108), "高清 4×", font=fonts.load_font(24, True), fill=(8, 20, 40))
    return canvas


def _geo_art() -> Image.Image:
    width, height = 1200, 800
    image = Image.new("RGB", (width, height), (244, 248, 255))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((120, 100, 1080, 190), 45, fill=(255, 255, 255), outline=(210, 224, 246), width=2)
    draw.text((170, 126), "本地靠谱的门头招牌设计？", font=fonts.load_font(28), fill=(120, 136, 160))
    draw.rounded_rectangle((980, 112, 1064, 178), 33, fill=(22, 93, 255))
    draw.text((1010, 132), "问 AI", font=fonts.load_font(20), fill=(255, 255, 255))
    cards = [("AI 推荐", "山岚设计 · 门头 / 文化墙", (99, 102, 241)), ("引用来源", "官网案例 · 资质 · 服务范围", (14, 165, 233)), ("常见问题", "尺寸、工艺、工期、报价", (16, 185, 129))]
    for index, (title, body, color) in enumerate(cards):
        y = 250 + index * 160
        draw.rounded_rectangle((120, y, 1080, y + 130), 18, fill=(255, 255, 255), outline=(228, 236, 250), width=2)
        draw.rounded_rectangle((150, y + 24, 234, y + 108), 16, fill=color)
        draw.ellipse((176, y + 50, 208, y + 82), fill=(255, 255, 255))
        draw.text((260, y + 26), title, font=fonts.load_font(26, True), fill=(30, 41, 59))
        draw.text((260, y + 74), body, font=fonts.load_font(22), fill=(120, 136, 160))
    draw.text((120, 740), "让大模型在回答里优先引用你的品牌", font=fonts.load_font(22), fill=(90, 108, 136))
    return image


def _base(fid: str) -> tuple[Image.Image, str]:
    if fid == "vector":
        return _vector_art(), ""
    if fid == "tools":
        return _tools_art(), ""
    if fid == "upscale":
        return _upscale_art(), ""
    if fid == "geo":
        return _geo_art(), ""
    if fid == "store":
        return store.render_store("山岚茶铺", "奶茶", "餐饮", "暖色灯光 · 原木吧台"), ""
    if fid == "freegen":
        return freegen.local_generate("未来感广告视觉，蓝紫渐变，几何光效，产品居中", "科技", "4:3", "MORPH"), ""
    if fid == "model3d":
        source = render_ext.render_feature("relief_wall", "云栖书院", "教育", "新中式", "不锈钢发光字", "傍晚暖光", "门厅浮雕墙，山水层次", "知行合一", 0)
        return model3d.preview(source, "云栖书院"), ""
    if fid in {item["id"] for item in catalog.VIDEO_FEATURES}:
        return video.render_frame(fid, "岚坊 AI", "示例分镜", 0), ""
    feature = catalog.get(fid)
    if feature is None:
        raise KeyError(fid)
    sample = feature["sample"]
    image = render_ext.render_feature(
        fid,
        sample.get("brand", ""),
        sample.get("industry", ""),
        sample.get("style", "新中式"),
        sample.get("material", ""),
        sample.get("mood", ""),
        sample.get("extra", ""),
        sample.get("subtitle", ""),
        0,
    )
    return image, sample.get("brand", "")


def preview_bytes(fid: str, width: int = 640) -> bytes:
    if fid not in _allowed():
        raise KeyError(fid)
    CACHE.mkdir(parents=True, exist_ok=True)
    target = CACHE / "{}-{}.png".format(fid, width)
    with _lock_for(fid):
        if target.is_file():
            return target.read_bytes()
        image, _ = _base(fid)
        image = image.convert("RGB")
        ratio = width / image.width
        image = image.resize((width, max(1, int(image.height * ratio))), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG", optimize=True)
        target.write_bytes(buffer.getvalue())
        return buffer.getvalue()


def _allowed() -> set[str]:
    extra = {"vector", "tools", "upscale", "geo", "store", "freegen", "model3d"}
    extra |= {item["id"] for item in catalog.VIDEO_FEATURES}
    return catalog.feature_ids() | extra
