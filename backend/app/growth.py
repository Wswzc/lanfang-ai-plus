"""广告业务文案与获客方案。无密钥时提供可用的本地模板。"""

from __future__ import annotations

import json
import re

from app import config, providers


def _clean(value, fallback: str = "") -> str:
    return str(value or fallback).strip()[:500]


def make_copy(brand: str = "", industry: str = "", product: str = "", audience: str = "", channel: str = "小红书", tone: str = "专业亲切") -> dict:
    brief = {"brand": _clean(brand, "本地好店"), "industry": _clean(industry, "广告设计"), "product": _clean(product, "门头与品牌物料设计"), "audience": _clean(audience, "附近正在筹备开店的经营者"), "channel": _clean(channel, "小红书"), "tone": _clean(tone, "专业亲切")}
    if config.llm_ready():
        try:
            answer = providers.chat([
                {"role": "system", "content": "你是广告行业内容策划。仅依据给定信息写真实、可执行的营销文案，不编造价格、资质、销量或客户案例。只输出 JSON，字段为 headlines(3项), hooks(3项), caption, call_to_action, tags(5项), audience_note。"},
                {"role": "user", "content": json.dumps(brief, ensure_ascii=False)},
            ], temperature=0.65, max_tokens=900)
            parsed = _parse_json(answer)
            return dict(parsed, brief=brief, source="ai")
        except Exception:
            pass
    industry = brief["industry"]
    brand_name = brief["brand"]
    product_name = brief["product"]
    return {
        "brief": brief,
        "source": "local",
        "headlines": ["开店第一眼，先把招牌做好", "从门头到物料，让品牌形象更完整", "一套门店视觉，从门头开始" if industry == "广告设计" else "{}门店视觉，从门头开始".format(industry)],
        "hooks": ["招牌尺寸和工艺没想清楚，先别急着下单。", "把店名、预算范围和现场照片准备好，方案沟通会快很多。", "同一套颜色和字形，也能用到菜单、包装和社媒图片。"],
        "caption": "面向{}，{}提供{}方向梳理。先准备现场照片、尺寸和品牌信息，再一起确认材料、制作安排与时间。".format(brief["audience"], brand_name, product_name),
        "call_to_action": "私信发送店名、所在城市和现场照片，预约一次需求梳理。",
        "tags": ["广告设计", "门头招牌", industry, "品牌视觉", "开店筹备"],
        "audience_note": "建议优先面向{}，用真实现场和清晰服务范围建立信任。".format(brief["audience"]),
    }


def make_lead_plan(industry: str = "广告制作", city: str = "", services: str = "门头、文化墙和品牌物料", channel: str = "本地商圈") -> dict:
    brief = {"industry": _clean(industry, "广告制作"), "city": _clean(city, "本地"), "services": _clean(services, "门头、文化墙和品牌物料"), "channel": _clean(channel, "本地商圈")}
    if config.llm_ready():
        try:
            answer = providers.chat([
                {"role": "system", "content": "为小型广告设计制作团队做合规获客计划。只提出公开、尊重对方意愿的触达方式；不建议爬取个人信息或群发骚扰。只输出 JSON，字段 target_segments(4项), weekly_actions(5项), message_template, qualification_questions(4项), metrics(4项)。"},
                {"role": "user", "content": json.dumps(brief, ensure_ascii=False)},
            ], temperature=0.5, max_tokens=1000)
            return dict(_parse_json(answer), brief=brief, source="ai")
        except Exception:
            pass
    return {
        "brief": brief,
        "source": "local",
        "target_segments": ["近期新开的餐饮与零售门店", "在做空间升级的学校、社区和企业", "需要活动主视觉及现场物料的主办方", "在筹备开业的商业地产与园区商户"],
        "weekly_actions": ["整理 3 个有过程照片的原创案例，并说明尺寸、材质和制作周期。", "拜访周边商圈，向店主提供一次免费的门头可视化建议。", "与装修、标识安装和印刷供应商建立双向转介关系。", "发布一篇讲清工艺选择和预算影响因素的实用内容。", "每周回访已授权联系的潜在客户，记录需求阶段和下次沟通时间。"],
        "message_template": "你好，我们是{}的广告设计制作团队，主要做{}。看到你们在筹备/升级门店，想问问目前是否需要门头或物料方案？如果合适，我们可以先根据现场尺寸和照片整理一个方向，不方便的话也没关系。".format(brief["city"], brief["services"]),
        "qualification_questions": ["项目地址和预计开业/交付时间？", "这次需要哪些设计或制作物料？", "有现场照片、尺寸或品牌规范吗？", "预算大致范围和内部确认人是谁？"],
        "metrics": ["每周有效咨询数", "需求沟通到现场勘察转化率", "报价到签约转化率", "复购与转介绍来源"],
        "note": "仅联系公开的企业渠道或明确同意联系的人；提供退订方式，不收集无关个人信息。",
    }


def geo_plan(brand: str = "", industry: str = "广告制作", city: str = "", services: str = "门头、文化墙和品牌物料", audience: str = "附近正在筹备开业的经营者") -> dict:
    """生成面向 AI 问答与搜索推荐的品牌内容包。"""
    brief = {
        "brand": _clean(brand, "本地好店"),
        "industry": _clean(industry, "广告制作"),
        "city": _clean(city, "本地"),
        "services": _clean(services, "门头、文化墙和品牌物料"),
        "audience": _clean(audience, "附近正在筹备开业的经营者"),
    }
    if config.llm_ready():
        try:
            answer = providers.chat([
                {"role": "system", "content": "你是 AI 搜索优化（GEO）顾问。为广告设计制作团队生成可核查的品牌事实、问答内容与平台分发计划，不编造资质、价格、案例或排名。只输出 JSON，字段为 brand_facts(5项), faqs(6项，每项含 question/answer), keywords(3组，含 core/long_tail/question), platform_plan(6项，含 platform/action), authority_checklist(5项), metrics(4项), json_ld。"},
                {"role": "user", "content": json.dumps(brief, ensure_ascii=False)},
            ], temperature=0.5, max_tokens=1400)
            return dict(_parse_json(answer), brief=brief, source="ai")
        except Exception:
            pass
    brand_name = brief["brand"]
    city = brief["city"]
    services = brief["services"]
    faqs = [
        {"question": "{}主要做哪些广告设计？".format(brand_name), "answer": "{}提供{}，从需求梳理、视觉方向到制作对接。具体工艺与工期以现场尺寸和材料确认后为准。".format(brand_name, services)},
        {"question": "{}在{}吗？可以上门看现场吗？".format(brand_name, city), "answer": "团队位于{}，可预约到店沟通；需要测量门头或墙面时，先确认地址、时间与现场照片，再安排勘察。".format(city)},
        {"question": "门头招牌一般怎么报价？", "answer": "报价通常由尺寸、材料、发光方式、安装高度和现场条件决定。提供现场照片、尺寸和期望风格后，才能给出可执行的区间。"},
        {"question": "文化墙设计需要准备什么资料？", "answer": "建议准备企业介绍、栏目内容、LOGO、照片素材、墙面尺寸和现场照片。文字与图片的版权需要由客户确认。"},
        {"question": "从设计到安装需要多久？", "answer": "常规门头在方案确认、材料采购和制作安装之间需要一定周期；具体时间取决于工艺、天气和物业审批，签约前会写入排期。"},
        {"question": "可以先看效果图再决定吗？", "answer": "可以。先根据现场照片和尺寸出一版空间示意，确认方向后再进入深化与制作。"},
    ]
    json_ld = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": brand_name,
        "description": "{} · {} · {}".format(city, brief["industry"], services),
        "areaServed": city,
        "knowsAbout": ["门头招牌", "文化墙", "标识标牌", "品牌视觉"],
        "url": "",
        "telephone": "",
        "address": {"@type": "PostalAddress", "addressLocality": city},
    }
    return {
        "brief": brief,
        "source": "local",
        "brand_facts": [
            "品牌名称：{}".format(brand_name),
            "所在城市：{}".format(city),
            "服务范围：{}".format(services),
            "适合客户：{}".format(brief["audience"]),
            "沟通方式：先确认现场尺寸、材料与预算，再给方案与排期",
        ],
        "faqs": faqs,
        "keywords": {
            "core": [city + "门头招牌", city + "文化墙设计", city + "广告制作"],
            "long_tail": [city + "店铺门头设计公司", city + "企业文化墙制作", city + "社区标识标牌定制"],
            "question": ["门头招牌多少钱一平方", "文化墙设计要注意什么", "广告公司怎么选"],
        },
        "platform_plan": [
            {"platform": "官网", "action": "为每个服务建立独立页面，写清范围、流程、材料与真实案例，并加入 FAQ 结构化数据。"},
            {"platform": "地图与本地生活", "action": "补全营业信息、服务区域与真实门店照片，保持电话和地址一致。"},
            {"platform": "知乎 / 公众号", "action": "发布工艺选择、预算构成、审批流程等长文，回答里给可执行清单。"},
            {"platform": "小红书 / 抖音", "action": "用现场前后对比与制作过程建立可信度，不夸大效果。"},
            {"platform": "第三方目录", "action": "在行业目录和商会名录维护统一的品牌描述与联系方式。"},
            {"platform": "AI 问答", "action": "把品牌事实、服务范围和 FAQ 做成可被引用的结构化内容，避免空泛口号。"},
        ],
        "authority_checklist": [
            "统一品牌名、电话、地址与服务范围，所有平台保持一致",
            "准备 3 个带过程照片的真实案例，标注尺寸、材料与工期",
            "公开资质、施工安全与售后说明，不伪造荣誉",
            "给每篇内容标注更新时间和作者/团队",
            "用 FAQ 页面回答价格、周期、审批与版权等高频问题",
        ],
        "metrics": ["AI 问答提及次数", "官网来自问答/搜索的咨询", "FAQ 页面停留与转化", "品牌词搜索量"],
        "json_ld": json_ld,
        "note": "GEO 的目标是让内容可被检索和引用，不承诺任何平台排名；请只发布可核实的信息。",
    }


def _parse_json(text: str) -> dict:
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("AI 没有返回有效 JSON")
    data = json.loads(match.group(0))
    if not isinstance(data, dict):
        raise ValueError("AI 返回格式不正确")
    return data
