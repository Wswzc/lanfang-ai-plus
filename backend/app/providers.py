"""OpenAI-compatible provider adapters. Local rendering remains the fallback."""

from __future__ import annotations

import base64
import io
import json
from typing import Any

import httpx
from PIL import Image

from app import config


class ProviderError(RuntimeError):
    pass


def _headers(key: str) -> dict[str, str]:
    return {"Authorization": "Bearer " + key}


def image_generate(prompt: str, size: str = "1024x1024") -> Image.Image:
    if not config.image_ready():
        raise ProviderError("图像服务未配置 API 密钥")
    # GPT Image models return base64 by default and reject the legacy
    # response_format parameter. Sending it can trigger an unnecessary retry.
    payload = {"model": config.image_model(), "prompt": prompt, "size": size, "n": 1}
    try:
        response = httpx.post(config.image_base() + "/images/generations", headers=_headers(config.image_key()), json=payload, timeout=180)
        response.raise_for_status()
        row = response.json()["data"][0]
        if row.get("b64_json"):
            raw = base64.b64decode(row["b64_json"])
        elif row.get("url"):
            download = httpx.get(row["url"], timeout=90, follow_redirects=True)
            download.raise_for_status()
            raw = download.content
        else:
            raise ProviderError("图像服务没有返回图片内容")
        image = Image.open(io.BytesIO(raw))
        image.load()
        return image.convert("RGB")
    except ProviderError:
        raise
    except Exception as exc:
        raise ProviderError("图像服务调用失败：{}".format(_error_message(exc))) from exc


def image_edit(image: Image.Image, prompt: str) -> Image.Image:
    if not config.image_ready():
        raise ProviderError("图像服务未配置 API 密钥")
    data = io.BytesIO()
    image.convert("RGB").save(data, format="PNG")
    files = {"image": ("source.png", data.getvalue(), "image/png")}
    payload = {"model": config.image_model(), "prompt": prompt, "n": "1", "size": "1024x1024"}
    try:
        response = httpx.post(config.image_base() + "/images/edits", headers=_headers(config.image_key()), data=payload, files=files, timeout=180)
        response.raise_for_status()
        row = response.json()["data"][0]
        raw = base64.b64decode(row["b64_json"]) if row.get("b64_json") else httpx.get(row["url"], timeout=90).content
        result = Image.open(io.BytesIO(raw))
        result.load()
        return result.convert("RGB")
    except Exception as exc:
        raise ProviderError("图像编辑调用失败：{}".format(_error_message(exc))) from exc


def _post_chat(base: str, key: str, payload: dict[str, Any]) -> dict[str, Any]:
    """兼容不同 OpenAI-like 服务：token 字段和 temperature 的差异自动重试。"""
    url = base.rstrip("/") + "/chat/completions"
    response = httpx.post(url, headers=_headers(key), json=payload, timeout=90)
    if response.status_code == 400:
        retry = dict(payload)
        text = response.text.lower()
        if "max_tokens" in text and "max_completion_tokens" in text:
            retry.pop("max_tokens", None)
            retry["max_completion_tokens"] = payload.get("max_tokens", 1200)
        elif "temperature" in text:
            retry.pop("temperature", None)
        if retry != payload:
            response = httpx.post(url, headers=_headers(key), json=retry, timeout=90)
    response.raise_for_status()
    return response.json()


def chat(messages: list[dict[str, str]], temperature: float = 0.7, max_tokens: int = 1200) -> str:
    if not config.llm_ready():
        raise ProviderError("对话服务未配置 API 密钥")
    payload = {"model": config.llm_model(), "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    try:
        data = _post_chat(config.llm_base(), config.llm_key(), payload)
        return str(data["choices"][0]["message"].get("content") or "").strip()
    except Exception as exc:
        raise ProviderError("对话服务调用失败：{}".format(_error_message(exc))) from exc


def chat_with_tools(messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> dict[str, Any]:
    if not config.llm_ready():
        raise ProviderError("对话服务未配置 API 密钥")
    payload = {"model": config.llm_model(), "messages": messages, "tools": tools, "tool_choice": "auto", "temperature": 0.2, "max_tokens": 1200}
    try:
        data = _post_chat(config.llm_base(), config.llm_key(), payload)
        return data["choices"][0]["message"]
    except Exception as exc:
        raise ProviderError("AI 工具调度失败：{}".format(_error_message(exc))) from exc


def _error_message(exc: Exception) -> str:
    if isinstance(exc, httpx.HTTPStatusError):
        try:
            detail = exc.response.json().get("error", {}).get("message")
            if detail:
                return str(detail)[:240]
        except Exception:
            pass
        return "HTTP {}".format(exc.response.status_code)
    return str(exc)[:240] or exc.__class__.__name__
