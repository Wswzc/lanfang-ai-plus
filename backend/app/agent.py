"""面向广告设计任务的轻量工具调用助手。"""

from __future__ import annotations

import json
import re
from typing import Any

from app import config, growth, providers

TOOLS = [
    {"type": "function", "function": {"name": "make_marketing_copy", "description": "为广告设计或门店品牌生成营销文案", "parameters": {"type": "object", "properties": {"brand": {"type": "string"}, "industry": {"type": "string"}, "product": {"type": "string"}, "audience": {"type": "string"}, "channel": {"type": "string"}}, "required": ["industry"]}}},
    {"type": "function", "function": {"name": "plan_leads", "description": "为广告设计制作团队制定合规获客计划", "parameters": {"type": "object", "properties": {"industry": {"type": "string"}, "city": {"type": "string"}, "services": {"type": "string"}, "channel": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "explain_tools", "description": "介绍平台可用的设计与图片处理能力", "parameters": {"type": "object", "properties": {"task": {"type": "string"}}}}},
]


def _execute(name: str, args: dict) -> dict:
    if name == "make_marketing_copy":
        return growth.make_copy(**args)
    if name == "plan_leads":
        return growth.make_lead_plan(**args)
    if name == "explain_tools":
        return {"tools": ["11 类广告场景提案", "文化墙空间透视合成", "19 种图片处理", "图片转 SVG 色块", "品牌营销文案", "本地获客计划"], "task": args.get("task", "")}
    raise ValueError("未知工具：{}".format(name))


def _heuristic(message: str, context: dict) -> dict:
    lowered = message.lower()
    if any(word in message for word in ("获客", "客户", "线索", "推广计划", "怎么找客户")):
        result = growth.make_lead_plan(
            industry=context.get("industry", "广告制作"), city=context.get("city", ""),
            services=context.get("services", "门头、文化墙和品牌物料"), channel=context.get("channel", "本地商圈"),
        )
        return {"reply": "我按广告设计制作团队的情况整理了一份获客计划，重点放在公开渠道、商圈合作和自愿咨询。", "tool_calls": [{"name": "plan_leads", "arguments": result}], "source": result["source"]}
    if any(word in message for word in ("文案", "标题", "推广", "小红书", "朋友圈", "营销")):
        result = growth.make_copy(
            brand=context.get("brand", ""), industry=context.get("industry", "广告设计"),
            product=context.get("product", context.get("services", "门头与品牌物料设计")),
            audience=context.get("audience", "附近门店经营者"), channel=context.get("channel", "小红书"),
        )
        return {"reply": "已为你整理标题、开场句和一段可编辑的发布文案。", "tool_calls": [{"name": "make_marketing_copy", "arguments": result}], "source": result["source"]}
    if any(word in lowered or word in message for word in ("工具", "能做什么", "怎么用", "能力")):
        result = _execute("explain_tools", {"task": message})
        return {"reply": "岚坊可以从设计提案、空间预览、图片处理和获客文案几个方向帮你。", "tool_calls": [{"name": "explain_tools", "arguments": result}], "source": "local"}
    return {"reply": "可以告诉我品牌名、行业和使用场景。我能帮你整理设计 brief、生成获客文案，或规划图片处理步骤。", "tool_calls": [], "source": "local"}


def respond(message: str, context: dict | None = None) -> dict:
    message = str(message or "").strip()[:2000]
    context = context or {}
    if not message:
        raise ValueError("请先输入你的问题")
    if config.llm_ready():
        try:
            messages = [
                {"role": "system", "content": "你是岚坊广告设计工作台的中文助手。优先调用提供的业务工具处理营销文案、获客和能力介绍问题。不要声称已生成图片；图片设计请指导用户使用工作台。回答简洁、具体，不编造事实。"},
                {"role": "user", "content": "用户问题：{}\n背景：{}".format(message, json.dumps(context, ensure_ascii=False))},
            ]
            model_message = providers.chat_with_tools(messages, TOOLS)
            calls = model_message.get("tool_calls") or []
            results = []
            if calls:
                messages.append(model_message)
            for index, call in enumerate(calls):
                function = call.get("function", {})
                if index >= 3:
                    result = {"error": "单次对话最多执行 3 项业务工具。"}
                    results.append({"name": function.get("name", "tool"), **result})
                else:
                    try:
                        args = json.loads(function.get("arguments") or "{}")
                        result = _execute(function.get("name", ""), args)
                        results.append({"name": function.get("name"), "arguments": result})
                    except Exception as exc:
                        result = {"error": str(exc)}
                        results.append({"name": function.get("name", "tool"), **result})
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.get("id", ""),
                    "content": json.dumps(result, ensure_ascii=False),
                })
            if calls:
                final_message = providers.chat_with_tools(messages, TOOLS)
                reply = final_message.get("content") or "我已处理这项请求，结果已整理在下方。"
            else:
                reply = model_message.get("content") or "我已处理这项请求。"
            return {"reply": reply, "tool_calls": results, "source": "ai"}
        except Exception:
            pass
    return _heuristic(message, context)
