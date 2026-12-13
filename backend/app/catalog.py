"""广告设计功能目录：分类、设计类型、示例 brief 与入口卡。"""

from __future__ import annotations

from app import meta


def _item(
    fid: str,
    name: str,
    cat: str,
    desc: str,
    family: str,
    size: tuple[int, int],
    sample: dict,
    accent: str,
    hint: str = "",
) -> dict:
    return {
        "id": fid,
        "name": name,
        "cat": cat,
        "desc": desc,
        "hint": hint or desc,
        "family": family,
        "size": [size[0], size[1]],
        "sample": sample,
        "accent": accent,
    }


CATEGORIES = [
    {"id": "culture", "name": "文化建设", "desc": "浮雕墙、文化墙、景观小品、门头招牌", "icon": "wall"},
    {"id": "print", "name": "图文广告类", "desc": "海报、名片、折页、单页、画册、台历等平面设计", "icon": "print"},
    {"id": "brand", "name": "品牌视觉类", "desc": "LOGO、VI、IP形象", "icon": "brand"},
    {"id": "exhibition", "name": "活动展陈类", "desc": "美陈、活动美陈、会议美陈、婚礼美陈、展台", "icon": "booth"},
    {"id": "signage", "name": "标识标牌", "desc": "立牌、墙牌、吊牌与导视系统", "icon": "sign"},
    {"id": "event_material", "name": "活动物料类", "desc": "主视觉、背景板、邀请函与现场物料", "icon": "event"},
    {"id": "packaging", "name": "包装", "desc": "礼盒、手提袋、瓶贴与包装正面", "icon": "pack"},
    {"id": "ecommerce", "name": "电商、新媒体", "desc": "电商主图、Banner、直播背景、朋友圈海报", "icon": "shop"},
]

FEATURES = [
    _item("culture_wall", "文化墙", "culture", "企业、党建、校园、社区版式", "wall", (1800, 1000),
          {"brand": "远山科技", "industry": "企业", "style": "科技", "material": "UV打印", "subtitle": "让价值观被看见", "extra": "企业展厅文化墙，栏目清晰，留出团队照片位置", "mood": "明亮"}, "#8b5cf6"),
    _item("relief_wall", "浮雕墙", "culture", "石材、金属与发光字的立体墙面", "relief", (1600, 900),
          {"brand": "云栖书院", "industry": "教育", "style": "新中式", "material": "不锈钢发光字", "subtitle": "知行合一", "extra": "门厅浮雕墙，山水层次，暖光洗墙", "mood": "傍晚暖光"}, "#6366f1"),
    _item("landscape", "景观小品", "culture", "广场、园区与入口的小型装置", "landscape", (1500, 900),
          {"brand": "青禾公园", "industry": "文旅", "style": "清新", "material": "铝单板", "subtitle": "在城市里散步", "extra": "公园入口景观标识，绿植环绕，夜间可发光", "mood": "晴天"}, "#10b981"),
    _item("storefront", "门头招牌", "culture", "店名、工艺和昼夜氛围", "storefront", (1500, 920),
          {"brand": "山岚茶铺", "industry": "餐饮", "style": "新中式", "material": "木纹饰面", "subtitle": "一盏山茶", "extra": "木格栅与暖白字，保留手作感", "mood": "傍晚暖光"}, "#f59e0b"),
    _item("poster", "海报", "print", "活动、品牌与节点海报", "print:poster", (1080, 1440),
          {"brand": "午后集市", "industry": "文旅", "style": "复古", "material": "纸张", "subtitle": "周末见面吧", "extra": "周六 14:00 · 河岸广场 · 手作与咖啡", "mood": "热闹"}, "#ef4444"),
    _item("namecard", "名片", "print", "正反两面与工艺说明", "print:namecard", (1440, 900),
          {"brand": "北岸造物", "industry": "零售", "style": "极简", "material": "棉纸", "subtitle": "手作生活", "extra": "正面留白，背面信息分区；烫金工艺", "mood": "克制"}, "#0ea5e9"),
    _item("flyer", "折页", "print", "三折页的信息层级", "print:flyer", (1200, 1600),
          {"brand": "澄心诊所", "industry": "医疗", "style": "极简", "material": "铜版纸", "subtitle": "社区健康服务", "extra": "三折页：服务项目、医生介绍、联系方式", "mood": "干净"}, "#14b8a6"),
    _item("leaflet", "单页", "print", "单页传单与派发物料", "print:leaflet", (1200, 1600),
          {"brand": "拾光健身", "industry": "零售", "style": "科技", "material": "铜版纸", "subtitle": "从今天开始", "extra": "新店开业单页，体验课与到店礼", "mood": "有活力"}, "#f97316"),
    _item("brochure", "画册", "print", "跨页版式与图片编排", "print:brochure", (1600, 1100),
          {"brand": "山海文旅", "industry": "文旅", "style": "轻奢", "material": "哑粉纸", "subtitle": "山海之间", "extra": "品牌画册跨页，左图右文，留白充足", "mood": "安静"}, "#64748b"),
    _item("calendar", "台历", "print", "十二个月份与品牌露出", "print:calendar", (1400, 1000),
          {"brand": "林间蜜作", "industry": "零售", "style": "清新", "material": "艺术纸", "subtitle": "山野花蜜", "extra": "桌面台历，季度主题，底部品牌信息", "mood": "自然"}, "#22c55e"),
    _item("badge", "工牌/胸卡", "print", "姓名、岗位与挂绳", "print:badge", (1440, 900),
          {"brand": "岚坊设计", "industry": "企业", "style": "极简", "material": "亚克力", "subtitle": "设计师", "extra": "工牌正反面，挂绳配色，含二维码位", "mood": "专业"}, "#3b82f6"),
    _item("sticker", "不干胶(贴纸)", "print", "模切形状与品牌符号", "print:sticker", (1200, 1200),
          {"brand": "野莓面包", "industry": "餐饮", "style": "童趣", "material": "不干胶", "subtitle": "刚出炉", "extra": "圆形模切贴纸，封口贴与品牌贴", "mood": "温暖"}, "#ec4899"),
    _item("menu", "菜单", "print", "菜品分区与价格排版", "print:menu", (1200, 1600),
          {"brand": "山岚茶铺", "industry": "餐饮", "style": "新中式", "material": "牛皮纸", "subtitle": "今日茶单", "extra": "茶饮 / 甜点 / 套餐三个分区，价格右对齐", "mood": "安静"}, "#d97706"),
    _item("car_sticker", "车贴", "print", "车身腰线与品牌信息", "print:car", (1600, 900),
          {"brand": "风行搬家", "industry": "企业", "style": "工业", "material": "车贴", "subtitle": "随叫随到", "extra": "厢式货车侧面车贴，电话与二维码", "mood": "醒目"}, "#0284c7"),
    _item("elevator_ad", "电梯广告", "print", "电梯框架与等候场景", "print:elevator", (1080, 1440),
          {"brand": "澄心诊所", "industry": "医疗", "style": "极简", "material": "灯箱片", "subtitle": "家门口的健康顾问", "extra": "电梯框架海报，电话与地址清晰", "mood": "干净"}, "#06b6d4"),
    _item("highway", "高炮", "print", "户外大牌与远视距阅读", "print:highway", (1600, 900),
          {"brand": "云栖书院", "industry": "教育", "style": "国潮", "material": "喷绘布", "subtitle": "向上生长", "extra": "高速高炮广告，八个字以内，远距离可读", "mood": "晴朗"}, "#eab308"),
    _item("inkjet", "喷绘", "print", "大幅面围挡与楼体广告", "print:inkjet", (1600, 900),
          {"brand": "拾光健身", "industry": "零售", "style": "科技", "material": "喷绘布", "subtitle": "新店预售", "extra": "商场围挡喷绘，开业时间与地址", "mood": "有活力"}, "#8b5cf6"),
    _item("photo_print", "写真", "print", "室内灯片与背胶画面", "print:photo", (1400, 1000),
          {"brand": "山海文旅", "industry": "文旅", "style": "轻奢", "material": "写真布", "subtitle": "住进风景里", "extra": "酒店大堂写真画面，画面干净，文字克制", "mood": "安静"}, "#0d9488"),
    _item("lightbox", "灯箱", "print", "发光灯箱与夜间效果", "print:lightbox", (1080, 1440),
          {"brand": "野莓面包", "industry": "餐饮", "style": "复古", "material": "灯箱布", "subtitle": "深夜也出炉", "extra": "街边立式灯箱，夜间发光，暖色氛围", "mood": "夜晚"}, "#f43f5e"),
    _item("display_board", "展板", "print", "活动展板与信息分区", "print:board", (1600, 900),
          {"brand": "青禾书院", "industry": "教育", "style": "清新", "material": "雪弗板", "subtitle": "校园开放日", "extra": "开放日展板：流程、路线、咨询方式", "mood": "明亮"}, "#84cc16"),
    _item("rollup", "易拉宝/展架", "print", "竖版展架与活动信息", "print:rollup", (900, 1600),
          {"brand": "林间蜜作", "industry": "零售", "style": "清新", "material": "易拉宝", "subtitle": "来自山野的甜", "extra": "门店易拉宝，产品卖点与到店礼", "mood": "自然"}, "#16a34a"),
    _item("logo", "LOGO", "brand", "标志与字标草案", "logo", (1200, 1200),
          {"brand": "北岸造物", "industry": "零售", "style": "极简", "material": "", "subtitle": "手作生活", "extra": "图形 + 字标组合，深浅两版", "mood": "克制"}, "#111827"),
    _item("vi", "VI", "brand", "基础应用与规范示意", "vi", (1600, 1100),
          {"brand": "远山科技", "industry": "企业", "style": "科技", "material": "", "subtitle": "向远而行", "extra": "标志、标准色、字体与名片应用", "mood": "理性"}, "#2563eb"),
    _item("ip", "IP形象", "brand", "吉祥物轮廓与配色", "ip", (1200, 1500),
          {"brand": "云栖书院", "industry": "教育", "style": "童趣", "material": "", "subtitle": "书院小猫", "extra": "校园吉祥物，亲和、易做成玩偶", "mood": "活泼"}, "#f97316"),
    _item("installation", "美陈", "exhibition", "商场中庭与节点装置", "installation", (1400, 980),
          {"brand": "星河广场", "industry": "零售", "style": "轻奢", "material": "亚克力", "subtitle": "冬日星河", "extra": "商场中庭美陈，拱门与灯带，适合拍照", "mood": "节日"}, "#a855f7"),
    _item("event_installation", "活动美陈", "exhibition", "快闪与活动现场装置", "installation:event", (1400, 980),
          {"brand": "野莓面包", "industry": "餐饮", "style": "童趣", "material": "雪弗板", "subtitle": "面包快闪", "extra": "快闪店入口装置，面包造型与拍照点", "mood": "热闹"}, "#fb7185"),
    _item("meeting_installation", "会议美陈", "exhibition", "签到、舞台与氛围布置", "installation:meeting", (1400, 980),
          {"brand": "远山科技", "industry": "企业", "style": "科技", "material": "桁架", "subtitle": "年度发布会", "extra": "会议签到区与舞台背景，蓝紫光效", "mood": "正式"}, "#4f46e5"),
    _item("wedding_installation", "婚礼美陈", "exhibition", "仪式区与花艺拱门", "installation:wedding", (1400, 980),
          {"brand": "白露婚礼", "industry": "文旅", "style": "轻奢", "material": "花艺", "subtitle": "白露为霜", "extra": "户外婚礼拱门，米白花艺与暖灯", "mood": "温柔"}, "#f9a8d4"),
    _item("booth", "展台", "exhibition", "展位结构与品牌露出", "booth", (1600, 1000),
          {"brand": "远山科技", "industry": "企业", "style": "科技", "material": "木结构", "subtitle": "智造未来", "extra": "标准展位，接待台、展示屏与储物间", "mood": "专业"}, "#0ea5e9"),
    _item("signage", "标识标牌", "signage", "立牌、墙牌与导视", "sign_system", (1500, 920),
          {"brand": "北岸造物", "industry": "零售", "style": "极简", "material": "亚克力发光字", "subtitle": "手作生活", "extra": "立牌、墙牌和吊牌统一字形", "mood": "克制"}, "#0f766e"),
    _item("event_material", "活动物料", "event_material", "主视觉、背景板与邀请函", "event", (1800, 760),
          {"brand": "午后集市", "industry": "文旅", "style": "复古", "material": "KT板", "subtitle": "周末见面吧", "extra": "横版主视觉，可裁成易拉宝与朋友圈海报", "mood": "热闹"}, "#f59e0b"),
    _item("packaging", "包装", "packaging", "盒型、手提袋与正面文字", "packaging", (1400, 980),
          {"brand": "林间蜜作", "industry": "零售", "style": "轻奢", "material": "纸盒", "subtitle": "山野花蜜", "extra": "蜂蜜礼盒，突出原料和产地", "mood": "自然"}, "#b45309"),
    _item("ecommerce", "电商主图", "ecommerce", "方图、卖点与价格区", "ecom:square", (1200, 1200),
          {"brand": "林间蜜作", "industry": "零售", "style": "轻奢", "material": "", "subtitle": "山野花蜜", "extra": "主图卖点：原产地 / 0 添加 / 礼盒装", "mood": "干净"}, "#f97316"),
    _item("banner", "Banner 图", "ecommerce", "横版焦点图与活动入口", "ecom:banner", (1600, 600),
          {"brand": "星河广场", "industry": "零售", "style": "科技", "material": "", "subtitle": "年末会员日", "extra": "横版 Banner，左侧文案，右侧产品", "mood": "热烈"}, "#2563eb"),
    _item("live_bg", "直播背景", "ecommerce", "竖版直播间与货架", "ecom:live", (1080, 1440),
          {"brand": "山岚茶铺", "industry": "餐饮", "style": "清新", "material": "", "subtitle": "今晚八点开播", "extra": "直播间背景，产品陈列与优惠信息", "mood": "温暖"}, "#ec4899"),
    _item("moments_poster", "朋友圈海报", "ecommerce", "方图与转发文案", "ecom:moments", (1080, 1080),
          {"brand": "拾光健身", "industry": "零售", "style": "科技", "material": "", "subtitle": "月卡限时", "extra": "朋友圈海报，价格与二维码位", "mood": "有活力"}, "#f43f5e"),
    _item("travel_poster", "旅游邀约海报", "ecommerce", "风景、行程与报名信息", "ecom:travel", (1080, 1440),
          {"brand": "山海文旅", "industry": "文旅", "style": "清新", "material": "", "subtitle": "去看海吧", "extra": "三天两夜海岛行程，报名截止日期", "mood": "晴朗"}, "#0891b2"),
]

VIDEO_FEATURES = [
    {"id": "digital_human", "name": "数字人", "desc": "输入文案，生成数字人口播视频", "accent": "#eab308", "hint": "口播、讲解、门店介绍", "duration": "15s"},
    {"id": "viral_remake", "name": "爆款复刻", "desc": "参考热门视频结构，复刻节奏与镜头", "accent": "#0ea5e9", "hint": "对标拆解、脚本复刻", "duration": "20s"},
    {"id": "keyframe_anim", "name": "首尾帧动画", "desc": "上传首尾帧，生成过渡动画", "accent": "#8b5cf6", "hint": "产品转场、LOGO 动效", "duration": "6s"},
    {"id": "live_clip", "name": "直播切片", "desc": "从直播回放里剪出高光片段", "accent": "#64748b", "hint": "高光识别、字幕包装", "duration": "30s"},
]

FEATURED = [
    {"id": "culture_wall", "title": "文化墙材质效果 · 报价", "desc": "矢量图 → 3D 效果图 → CAD 施工图 → 材质报价", "route": "#/studio/culture_wall", "size": "large", "tone": "violet", "badge": "热门"},
    {"id": "vector", "title": "图片转矢量 / 分层", "desc": "上传 PNG / JPG，一键转为 SVG 矢量 / 分层图", "route": "#/vector", "size": "large", "tone": "blue", "badge": ""},
    {"id": "freegen", "title": "自由创作生图", "desc": "根据文本描述，生成对应的图片", "route": "#/freegen", "size": "large", "tone": "indigo", "badge": ""},
    {"id": "tools", "title": "AI 实用工具", "desc": "汇聚多种 AI 创作技能，自由组合打造专属工作流", "route": "#/tools", "size": "small", "tone": "mint", "badge": ""},
    {"id": "upscale", "title": "图片转高清", "desc": "上传 PNG / JPG，一键转为高清格式", "route": "#/upscale", "size": "small", "tone": "sky", "badge": ""},
    {"id": "store", "title": "店铺一键装修", "desc": "上传店铺户型图，一键生成装修效果图", "route": "#/store", "size": "small", "tone": "pink", "badge": ""},
    {"id": "geo", "title": "AI 智能获客", "desc": "抢占 AI 问答流量入口，让全平台大模型优先推荐你的品牌", "route": "#/geo", "size": "small", "tone": "purple", "badge": ""},
    {"id": "model3d", "title": "效果图转 3D 模型", "desc": "支持文化墙、景观小品、门头、展台类空间效果转 3D 模型", "route": "#/model3d", "size": "small", "tone": "slate", "badge": ""},
]

RATIOS = [
    {"id": "smart", "name": "智能（按场景）"},
    {"id": "1:1", "name": "1:1 方图"},
    {"id": "4:3", "name": "4:3 横图"},
    {"id": "3:4", "name": "3:4 竖图"},
    {"id": "16:9", "name": "16:9 横版"},
    {"id": "9:16", "name": "9:16 竖版"},
]

GUIDE = [
    {"step": "01", "title": "选择设计类型", "body": "从文化建设、图文广告、品牌视觉等分类里选一个场景，系统会自动带出推荐尺寸和示例 brief。"},
    {"step": "02", "title": "填写品牌与要求", "body": "品牌名、行业、风格、材质和补充说明越具体，排版和文案越贴近可落地的方案。"},
    {"step": "03", "title": "生成并挑选方向", "body": "每次可出 1-4 个方向，切换查看后下载 PNG；开启 AI 生图后会先出视觉稿再套排版。"},
    {"step": "04", "title": "进入制作前复核", "body": "确认尺寸、工艺、材质、版权与文案事实，再交给制作或施工方。"},
]

FEATURE_INDEX = {item["id"]: item for item in FEATURES}


def get(feature_id: str) -> dict | None:
    return FEATURE_INDEX.get(feature_id)


def feature_ids() -> set[str]:
    return set(FEATURE_INDEX)


def list_features(cat: str | None = None) -> list[dict]:
    if cat:
        return [item for item in FEATURES if item["cat"] == cat]
    return list(FEATURES)


def payload() -> dict:
    data = meta.payload()
    data.update(
        {
            "categories": CATEGORIES,
            "features": FEATURES,
            "videos": VIDEO_FEATURES,
            "featured": FEATURED,
            "ratios": RATIOS,
            "guide": GUIDE,
            "scenes": [{"id": item["id"], "name": item["name"], "hint": item["desc"]} for item in FEATURES],
        }
    )
    return data
