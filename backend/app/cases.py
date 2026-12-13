"""岚坊自有示范案例；所有名称与说明均为虚构提案。"""

from __future__ import annotations

from app import catalog, render_ext

CASES = [
    {"id": "tea-store", "title": "山岚茶铺 · 门头方向", "scene": "storefront", "brand": "山岚茶铺", "industry": "餐饮", "style": "新中式", "material": "木纹饰面", "mood": "傍晚暖光", "subtitle": "一盏山茶", "extra": "木格栅与暖白字，保留手作感", "description": "以木纹、暖光和清晰店名构成小型茶饮门店提案。"},
    {"id": "campus-wall", "title": "青禾书院 · 校园文化墙", "scene": "culture_wall", "brand": "青禾书院", "industry": "教育", "style": "清新", "material": "UV打印", "mood": "明亮", "subtitle": "向阳生长", "extra": "校园文化墙，校训与活动照片留白", "description": "使用轻量栏目结构示意校训、活动和师生风采。"},
    {"id": "market-poster", "title": "午后集市 · 活动海报", "scene": "poster", "brand": "午后集市", "industry": "文旅", "style": "复古", "material": "纸张", "mood": "热闹", "subtitle": "周末见面吧", "extra": "摊位、美食、日期与地点信息", "description": "复古配色的周末市集主视觉草案。"},
    {"id": "studio-sign", "title": "北岸造物 · 标识系统", "scene": "signage", "brand": "北岸造物", "industry": "零售", "style": "极简", "material": "亚克力发光字", "mood": "克制", "subtitle": "手作生活", "extra": "立牌、墙牌和吊牌统一字形", "description": "一组品牌名称和应用位置的视觉示意。"},
    {"id": "honey-pack", "title": "林间蜜作 · 包装草案", "scene": "packaging", "brand": "林间蜜作", "industry": "零售", "style": "轻奢", "material": "纸盒", "mood": "自然", "subtitle": "山野花蜜", "extra": "蜂蜜礼盒，突出原料和产地", "description": "用暖色与简洁文字展示包装正面层级。"},
    {"id": "clinic-sign", "title": "澄心诊所 · 门头方向", "scene": "storefront", "brand": "澄心诊所", "industry": "医疗", "style": "极简", "material": "亚克力发光字", "mood": "白天", "subtitle": "社区健康服务", "extra": "蓝绿色识别，入口信息清楚", "description": "面向社区医疗服务的门头示意，重点呈现易读性。"},
    {"id": "tea-menu", "title": "山岚茶铺 · 今日茶单", "scene": "menu", "brand": "山岚茶铺", "industry": "餐饮", "style": "新中式", "material": "牛皮纸", "mood": "安静", "subtitle": "今日茶单", "extra": "茶饮 / 甜点 / 套餐，价格右对齐", "description": "用留白与细分隔线整理菜品与价格。"},
    {"id": "beian-logo", "title": "北岸造物 · LOGO 草案", "scene": "logo", "brand": "北岸造物", "industry": "零售", "style": "极简", "material": "", "mood": "克制", "subtitle": "手作生活", "extra": "图形 + 字标，深浅两版", "description": "以圆形符号和清晰字标构成的标志方向。"},
    {"id": "tech-booth", "title": "远山科技 · 标准展台", "scene": "booth", "brand": "远山科技", "industry": "企业", "style": "科技", "material": "木结构", "mood": "专业", "subtitle": "智造未来", "extra": "接待台、展示屏与储物间", "description": "明确品牌墙、屏幕与接待台分区的展位示意。"},
    {"id": "island-trip", "title": "山海文旅 · 海岛邀约", "scene": "travel_poster", "brand": "山海文旅", "industry": "文旅", "style": "清新", "material": "", "mood": "晴朗", "subtitle": "去看海吧", "extra": "三天两夜海岛慢行，报名截止 12.20", "description": "用海面、日光与行程信息构成的旅行海报。"},
    {"id": "mall-banner", "title": "星河广场 · 会员日 Banner", "scene": "banner", "brand": "星河广场", "industry": "零售", "style": "科技", "material": "", "mood": "热烈", "subtitle": "年末会员日", "extra": "横版 Banner，左侧文案，右侧产品", "description": "横版焦点图的比例与信息层级示意。"},
    {"id": "wedding-install", "title": "白露婚礼 · 仪式区美陈", "scene": "wedding_installation", "brand": "白露婚礼", "industry": "文旅", "style": "轻奢", "material": "花艺", "mood": "温柔", "subtitle": "白露为霜", "extra": "户外婚礼拱门，米白花艺与暖灯", "description": "低饱和花艺与暖灯构成的仪式区方向。"},
]


def list_cases() -> list[dict]:
    return [dict(item, preview="/api/cases/{}/image".format(item["id"])) for item in CASES]


def get_case(case_id: str) -> dict:
    for item in CASES:
        if item["id"] == case_id:
            return dict(item)
    raise KeyError(case_id)


def render(case_id: str):
    item = get_case(case_id)
    if catalog.get(item["scene"]) is None:
        raise KeyError(case_id)
    return render_ext.render_feature(
        item["scene"], item["brand"], item["industry"], item["style"], item["material"],
        item["mood"], item["extra"], item["subtitle"], 0,
    )
