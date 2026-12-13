"""面向广告设计任务的多轮工具调用助手。"""

from __future__ import annotations

import json
from typing import Any

from app import catalog, config, growth, image_ops, providers, render_ext, storage

TOOLS = [
    {"type": "function", "function": {"name": "generate_design", "description": "为广告场景生成一版可预览的设计提案图，返回图片地址", "parameters": {"type": "object", "properties": {"feature": {"type": "string", "description": "设计类型 id，如 poster/storefront/culture_wall/logo/menu/ecommerce"}, "brand": {"type": "string"}, "industry": {"type": "string"}, "style": {"type": "string"}, "material": {"type": "string"}, "subtitle": {"type": "string"}, "extra": {"type": "string"}}, "required": ["feature", "brand"]}}},
    {"type": "function", "function": {"name": "make_marketing_copy", "description": "为广告设计或门店品牌生成营销文案", "parameters": {"type": "object", "properties": {"brand": {"type": "string"}, "industry": {"type": "string"}, "product": {"type": "string"}, "audience": {"type": "string"}, "channel": {"type": "string"}}, "required": ["industry"]}}},
    {"type": "function", "function": {"name": "plan_leads", "description": "为广告设计制作团队制定合规获客计划", "parameters": {"type": "object", "properties": {"industry": {"type": "string"}, "city": {"type": "string"}, "services": {"type": "string"}, "channel": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "geo_plan", "description": "生成面向 AI 问答与搜索推荐的品牌内容包（GEO）", "parameters": {"type": "object", "properties": {"brand": {"type": "string"}, "industry": {"type": "string"}, "city": {"type": "string"}, "services": {"type": "string"}, "audience": {"type": "string"}}, "required": ["brand"]}}},
    {"type": "function", "function": {"name": "recommend_tools", "description": "根据任务推荐平台内的图片与设计工具", "parameters": {"type": "object", "properties": {"task": {"type": "string"}}, "required": ["task"]}}},
    {"type": "function", "function": {"name": "video_storyboard", "description": "为数字人、爆款复刻、首尾帧动画或直播切片写分镜脚本", "parameters": {"type": "object", "properties": {"kind": {"type": "string"}, "brand": {"type": "string"}, "topic": {"type": "string"}, "duration": {"type": "integer"}}, "required": ["brand"]}}},
]

TOOL_LABELS = {
    "generate_design": "设计提案",
    "make_marketing_copy": "营销文案",
    "plan_leads": "获客计划",
    "geo_plan": "AI 获客内容包",
    "recommend_tools": "工具推荐",
    "video_storyboard": "视频分镜",
}

FEATURE_ALIASES = {
    "门头": "storefront", "门头招牌": "storefront", "招牌": "storefront",
    "文化墙": "culture_wall", "浮雕": "relief_wall", "景观": "landscape",
    "海报": "poster", "名片": "namecard", "折页": "flyer", "单页": "leaflet",
    "画册": "brochure", "台历": "calendar", "工牌": "badge", "贴纸": "sticker",
    "菜单": "menu", "车贴": "car_sticker", "电梯": "elevator_ad", "高炮": "highway",
    "喷绘": "inkjet", "写真": "photo_print", "灯箱": "lightbox", "展板": "display_board",
    "易拉宝": "rollup", "展架": "rollup", "logo": "logo", "标志": "logo", "vi": "vi",
    "ip": "ip", "美陈": "installation", "展台": "booth", "标识": "signage",
    "包装": "packaging", "电商": "ecommerce", "banner": "banner", "直播背景": "live_bg",
    "朋友圈": "moments_poster", "旅游": "travel_poster", "活动物料": "event_material",
}

TOOL_HINTS = {
    "抠图": ["remove_bg", "replace_bg"],
    "背景": ["replace_bg", "remove_bg"],
    "高清": ["upscale", "enhance"],
    "模糊": ["upscale", "repair"],
    "老照片": ["colorize", "repair", "upscale"],
    "扩图": ["expand", "inpaint_blank"],
    "消除": ["erase", "inpaint_blank"],
    "水印": ["erase"],
    "尺寸": ["multi_size", "resize"],
    "拼图": ["collage", "merge"],
    "线稿": ["lineart"],
    "配色": ["palette", "recolor"],
    "商品": ["retouch", "straighten", "add_shadow"],
    "打光": ["relight"],
    "矢量化": ["vectorize"],
}


def _feature_id(value: str) -> str:
    value = (value or "").strip()
    if value in catalog.FEATURE_INDEX:
        return value
    lowered = value.lower()
    if lowered in catalog.FEATURE_INDEX:
        return lowered
    for key, fid in FEATURE_ALIASES.items():
        if key in value.lower():
            return fid
    return "poster"


def _execute(name: str, args: dict) -> dict:
    if name == "generate_design":
        fid = _feature_id(args.get("feature", ""))
        feature = catalog.get(fid)
        image = render_ext.render_feature(
            fid,
            args.get("brand", ""),
            args.get("industry", ""),
            args.get("style", feature["sample"].get("style", "新中式")),
            args.get("material", feature["sample"].get("material", "")),
            feature["sample"].get("mood", ""),
            args.get("extra", ""),
            args.get("subtitle", ""),
            0,
        )
        url = storage.save_image(image, "design")
        storage.remember("design", {"scene": fid, "brand": args.get("brand", ""), "style": args.get("style", ""), "image": url, "count": 1})
        return {"image": url, "feature": fid, "feature_name": feature["name"], "width": image.width, "height": image.height}
    if name == "make_marketing_copy":
        return growth.make_copy(**args)
    if name == "plan_leads":
        return growth.make_lead_plan(**args)
    if name == "geo_plan":
        return growth.geo_plan(**args)
    if name == "recommend_tools":
        task = str(args.get("task", ""))
        tools = []
        for key, names in TOOL_HINTS.items():
            if key in task:
                tools.extend(item for item in names if item not in tools)
        if not tools:
            tools = ["remove_bg", "replace_bg", "upscale", "palette", "multi_size"]
        names = {item["id"]: item["name"] for item in catalog.payload()["tools"]}
        return {"task": task, "tools": [{"id": item, "name": names.get(item, item)} for item in tools[:6]]}
    if name == "video_storyboard":
        from app import video

        kind = args.get("kind", "digital_human")
        if kind not in video.KINDS:
            kind = "digital_human"
        return {"kind": kind, "storyboard": video.storyboard(kind, args.get("brand", ""), args.get("topic", ""), int(args.get("duration", 15) or 15))}
    raise ValueError("未知工具：{}".format(name))


def _heuristic(message: str, context: dict) -> dict:
    lowered = message.lower()
    brand = context.get("brand", "")
    industry = context.get("industry", "广告设计")
    if any(word in message for word in ("获客", "客户", "线索", "推广计划", "怎么找客户")):
        result = growth.make_lead_plan(industry=context.get("industry", "广告制作"), city=context.get("city", ""), services=context.get("services", "门头、文化墙和品牌物料"), channel=context.get("channel", "本地商圈"))
        return {"reply": "我按广告设计制作团队的情况整理了一份获客计划，重点放在公开渠道、商圈合作和自愿咨询。", "tool_calls": [{"name": "plan_leads", "arguments": result}], "source": result["source"]}
    if any(word in message for word in ("AI 问答", "智能获客", "GEO", "被推荐", "搜索优化")):
        result = growth.geo_plan(brand=brand, industry=industry, city=context.get("city", ""), services=context.get("services", "门头、文化墙和品牌物料"))
        return {"reply": "我整理了一份可被 AI 问答引用的品牌内容包，包含品牌事实、FAQ、关键词和平台分发计划。", "tool_calls": [{"name": "geo_plan", "arguments": result}], "source": result["source"]}
    if any(word in message for word in ("视频", "数字人", "直播切片", "爆款复刻", "分镜")):
        kind = "digital_human"
        if "直播" in message:
            kind = "live_clip"
        elif "爆款" in message or "复刻" in message:
            kind = "viral_remake"
        elif "首尾帧" in message or "动画" in message:
            kind = "keyframe_anim"
        result = _execute("video_storyboard", {"kind": kind, "brand": brand or "品牌", "topic": message[:80]})
        return {"reply": "分镜脚本已经整理好，可以到视频生成页选择「{}」直接生成动态预览。".format(result["kind"]), "tool_calls": [{"name": "video_storyboard", "arguments": result}], "source": "local"}
    if any(word in message for word in ("文案", "标题", "推广", "小红书", "朋友圈", "营销")):
        result = growth.make_copy(brand=brand, industry=industry, product=context.get("product", context.get("services", "门头与品牌物料设计")), audience=context.get("audience", "附近门店经营者"), channel=context.get("channel", "小红书"))
        return {"reply": "已为你整理标题、开场句和一段可编辑的发布文案。", "tool_calls": [{"name": "make_marketing_copy", "arguments": result}], "source": result["source"]}
    keywords = ("设计", "门头", "文化墙", "海报", "菜单", "logo", "标志", "包装", "展台", "banner", "朋友圈", "灯箱", "画册", "名片", "展架", "电商")
    if any(word in lowered or word in message for word in keywords):
        fid = _feature_id(message)
        result = _execute("generate_design", {"feature": fid, "brand": brand or "示例品牌", "industry": industry, "style": context.get("style", "新中式"), "extra": message[:120]})
        return {"reply": "我先按「{}」出一版方向，文字由字体绘制，可以继续在工作台调整 brief。".format(result["feature_name"]), "tool_calls": [{"name": "generate_design", "arguments": result}], "source": "local"}
    if any(word in lowered or word in message for word in ("工具", "能做什么", "怎么用", "能力")):
        result = _execute("recommend_tools", {"task": message})
        return {"reply": "岚坊可以从设计提案、空间预览、图片处理、视频分镜和获客内容几个方向帮你。", "tool_calls": [{"name": "recommend_tools", "arguments": result}], "source": "local"}
    return {"reply": "可以告诉我品牌名、行业和使用场景。我能帮你出一版设计方向、写营销文案、规划获客内容，或推荐合适的图片工具。", "tool_calls": [], "source": "local"}


def respond(message: str, context: dict | None = None) -> dict:
    message = str(message or "").strip()[:2000]
    context = context or {}
    if not message:
        raise ValueError("请先输入你的问题")
    if config.llm_ready():
        try:
            messages = [
                {"role": "system", "content": "你是岚坊 AI 广告设计工作台的助手。根据用户需求调用业务工具：设计提案、营销文案、获客计划、GEO 内容包、工具推荐、视频分镜。设计图由本地字体排版生成，不要声称调用外部绘图模型。回答简洁、具体，不编造价格、资质或案例。"},
                {"role": "user", "content": "用户问题：{}\n背景：{}".format(message, json.dumps(context, ensure_ascii=False))},
            ]
            results = []
            for round_index in range(4):
                model_message = providers.chat_with_tools(messages, TOOLS)
                calls = model_message.get("tool_calls") or []
                if not calls:
                    reply = model_message.get("content") or "我已处理这项请求。"
                    return {"reply": reply, "tool_calls": results, "source": "ai"}
                messages.append({
                    "role": "assistant",
                    "content": model_message.get("content") or "",
                    "tool_calls": calls,
                })
                for index, call in enumerate(calls[:3]):
                    function = call.get("function", {})
                    try:
                        args = json.loads(function.get("arguments") or "{}")
                        result = _execute(function.get("name", ""), args)
                        results.append({"name": function.get("name"), "arguments": result})
                    except Exception as exc:
                        result = {"error": str(exc)}
                        results.append({"name": function.get("name", "tool"), "error": str(exc)})
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call.get("id", ""),
                        "content": json.dumps(result, ensure_ascii=False)[:12000],
                    })
            try:
                reply = providers.chat(messages, temperature=0.4, max_tokens=800)
            except Exception:
                reply = "任务已经处理，结果整理在下方卡片里。"
            return {"reply": reply or "任务已经处理，结果整理在下方卡片里。", "tool_calls": results, "source": "ai"}
        except Exception:
            pass
    return _heuristic(message, context)
