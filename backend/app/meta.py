"""前端用的场景、工艺和工具清单。"""

from __future__ import annotations

SCENES = [
    {"id": "storefront", "name": "门头招牌", "hint": "店名、工艺和昼夜氛围"},
    {"id": "culture_wall", "name": "文化墙", "hint": "企业、党建、校园、社区版式"},
    {"id": "sign_system", "name": "标识标牌", "hint": "立牌、墙牌和吊牌同一套名字"},
    {"id": "event", "name": "活动物料", "hint": "横版主视觉"},
    {"id": "packaging", "name": "包装", "hint": "盒型示意和正面文字"},
    {"id": "ecommerce", "name": "电商主图", "hint": "方图和卖点"},
    {"id": "poster", "name": "海报", "hint": "竖版活动或品牌海报"},
    {"id": "logo", "name": "LOGO", "hint": "标志和字标草案"},
    {"id": "ip", "name": "IP形象", "hint": "吉祥物草图"},
    {"id": "display", "name": "美陈装置", "hint": "拱门和装置草案"},
    {"id": "landscape", "name": "景观小品", "hint": "广场里的小型装置"},
]

STYLES = ["新中式", "极简", "国潮", "科技", "轻奢", "工业", "童趣", "党建红", "清新", "复古"]

MATERIALS = [
    "不锈钢发光字",
    "亚克力发光字",
    "铝单板",
    "PVC字",
    "灯箱布",
    "雪弗板雕刻",
    "木纹饰面",
    "玻璃贴膜",
    "UV打印",
    "霓虹灯管",
]

INDUSTRIES = ["餐饮", "零售", "教育", "医疗", "政务", "文旅", "企业", "社区", "美妆", "汽修"]

SPACES = [
    {"id": "lobby", "name": "大厅"},
    {"id": "corridor", "name": "走廊"},
    {"id": "office", "name": "办公室"},
    {"id": "campus", "name": "校园"},
    {"id": "exhibition", "name": "展厅"},
    {"id": "community", "name": "社区"},
]

LIGHTINGS = [
    {"id": "day", "name": "白天"},
    {"id": "warm", "name": "暖光"},
    {"id": "gallery", "name": "射灯"},
]

WALL_THEMES = ["企业", "党建", "校园", "社区", "法治"]

TOOLS = [
    {"id": "remove_bg", "name": "智能抠图", "group": "背景", "hint": "白底用边缘色，复杂背景用 GrabCut"},
    {"id": "replace_bg", "name": "背景替换", "group": "背景", "hint": "换成纯色、棚拍渐变或另一张图"},
    {"id": "remove_shadow", "name": "去阴影", "group": "光影", "hint": "压平大面积明暗"},
    {"id": "add_shadow", "name": "加阴影", "group": "光影", "hint": "给主体加一层投影"},
    {"id": "relight", "name": "全能打光", "group": "光影", "hint": "加一道从上到下的光"},
    {"id": "resize", "name": "尺寸调整", "group": "画质", "hint": "改成主图、海报或门头常用尺寸"},
    {"id": "enhance", "name": "画质优化", "group": "画质", "hint": "放大并锐化"},
    {"id": "repair", "name": "图片修复", "group": "画质", "hint": "磨掉细噪点后再轻轻锐化"},
    {"id": "straighten", "name": "商品回正", "group": "商品", "hint": "把歪掉的主体转正"},
    {"id": "retouch", "name": "商品精修", "group": "商品", "hint": "磨皮式双边滤波，保留边缘"},
    {"id": "recolor", "name": "全能改色", "group": "色彩", "hint": "改有色彩区域的色相"},
    {"id": "palette", "name": "智能配色", "group": "色彩", "hint": "提取主色"},
    {"id": "lineart", "name": "线稿提取", "group": "结构", "hint": "铅笔画式线稿"},
    {"id": "photo_to_flat", "name": "实景转平面", "group": "结构", "hint": "压成少量色块"},
    {"id": "structure_fx", "name": "结构特效", "group": "结构", "hint": "浮雕、网点和边缘光"},
    {"id": "inpaint_blank", "name": "填充空白", "group": "画面", "hint": "向外扩一圈并用邻域补边"},
    {"id": "merge", "name": "多图合一", "group": "画面", "hint": "两张图并排"},
    {"id": "try_on", "name": "服装试穿示意", "group": "画面", "hint": "没有模型时只出位置示意"},
    {"id": "recognize", "name": "图像识别", "group": "画面", "hint": "尺寸、主色、明暗和画面类型"},
    {"id": "flip", "name": "水平翻转", "group": "背景", "hint": "镜像画面，检查文字方向"},
    {"id": "upscale", "name": "高清放大", "group": "画质", "hint": "2× / 4× 超分，文字边缘更清楚"},
    {"id": "expand", "name": "智能扩图", "group": "画面", "hint": "向外扩一圈并用邻域补边"},
    {"id": "erase", "name": "AI 消除", "group": "画面", "hint": "框选区域做内容填充，去掉杂物或水印"},
    {"id": "multi_size", "name": "多尺寸导出", "group": "画质", "hint": "一次导出方图、竖图、横版和朋友圈尺寸"},
    {"id": "collage", "name": "在线拼图", "group": "画面", "hint": "2-4 张图拼成带留白的版面"},
    {"id": "colorize", "name": "老照片上色", "group": "画质", "hint": "按明暗映射肤色与暖色，可继续精修"},
]

TOOL_GROUPS = [
    {"id": "edit", "name": "图片在线编辑", "desc": "背景一键替换、智能配色、翻转", "tools": ["replace_bg", "remove_bg", "palette", "recolor", "flip"], "accent": "#6366f1"},
    {"id": "quality", "name": "画质优化修复", "desc": "AI 变清晰、老照片修复、模糊图片转高清", "tools": ["upscale", "enhance", "repair", "colorize"], "accent": "#0ea5e9"},
    {"id": "modify", "name": "内容智能修改", "desc": "AI 改图、AI 消除、多文本批量替换", "tools": ["erase", "expand", "inpaint_blank", "try_on"], "accent": "#f59e0b"},
    {"id": "format", "name": "格式与图层处理", "desc": "转线稿、实景转平面、矢量分层", "tools": ["lineart", "photo_to_flat"], "accent": "#8b5cf6"},
    {"id": "size", "name": "尺寸扩展处理", "desc": "智能扩图、尺寸一键调整、多尺寸设计", "tools": ["multi_size", "resize", "expand"], "accent": "#14b8a6"},
    {"id": "analyze", "name": "图像识别与分析", "desc": "物体识别、场景识别、配色提取", "tools": ["recognize", "palette"], "accent": "#ec4899"},
    {"id": "product", "name": "商品专题处理", "desc": "商品精修、一键摆正、全能打光、结构特效", "tools": ["retouch", "straighten", "relight", "add_shadow", "remove_shadow", "structure_fx"], "accent": "#f97316"},
    {"id": "batch", "name": "多图批量处理", "desc": "在线拼图、图片拼接、多图合一", "tools": ["collage", "merge"], "accent": "#22c55e"},
]

FX_MODES = [
    {"id": "emboss", "name": "浮雕"},
    {"id": "halftone", "name": "网点"},
    {"id": "glow", "name": "边缘光"},
]


def payload() -> dict:
    return {
        "scenes": SCENES,
        "styles": STYLES,
        "materials": MATERIALS,
        "industries": INDUSTRIES,
        "spaces": SPACES,
        "lightings": LIGHTINGS,
        "wall_themes": WALL_THEMES,
        "tools": TOOLS,
        "tool_groups": TOOL_GROUPS,
        "fx_modes": FX_MODES,
    }
