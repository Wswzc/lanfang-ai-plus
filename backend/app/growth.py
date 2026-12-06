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


def _parse_json(text: str) -> dict:
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("AI 没有返回有效 JSON")
    data = json.loads(match.group(0))
    if not isinstance(data, dict):
        raise ValueError("AI 返回格式不正确")
    return data
