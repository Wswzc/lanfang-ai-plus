"""读取环境变量和 .env。"""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_dotenv() -> None:
    path = ROOT / ".env"
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_dotenv()


def _env(*names: str) -> str:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return ""


def image_key() -> str:
    return _env("IMAGE_API_KEY", "OPENAI_API_KEY")


def image_base() -> str:
    return (_env("IMAGE_API_BASE", "OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")


def image_model() -> str:
    return _env("IMAGE_MODEL") or "gpt-image-1"


def llm_key() -> str:
    return _env("LLM_API_KEY", "OPENAI_API_KEY")


def llm_base() -> str:
    return (_env("LLM_API_BASE", "OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")


def llm_model() -> str:
    return _env("LLM_MODEL") or "gpt-4o-mini"


def upscale_base() -> str:
    return _env("UPSCALE_API_BASE").rstrip("/")


def upscale_key() -> str:
    return _env("UPSCALE_API_KEY")


def upscale_ready() -> bool:
    return bool(upscale_base() and upscale_key())


def image_ready() -> bool:
    return bool(image_key())


def llm_ready() -> bool:
    return bool(llm_key())
