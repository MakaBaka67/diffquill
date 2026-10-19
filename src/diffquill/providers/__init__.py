# 吕正旗策划制作，grok负责实现

from __future__ import annotations

from typing import Any, Dict

from diffquill.providers.base import Provider, ProviderError
from diffquill.providers.fake import FakeProvider
from diffquill.providers.gemini import GeminiProvider
from diffquill.providers.ollama import OllamaProvider
from diffquill.providers.openai_compat import OpenAICompatProvider


def build_provider(cfg: Dict[str, Any], api_key: str | None = None) -> Provider:
    name = str(cfg.get("provider", "openai")).lower()
    model = str(cfg.get("model", "gpt-4o-mini"))
    base_url = str(cfg.get("base_url") or "")

    if name == "fake":
        return FakeProvider()
    if name in ("openai", "openai_compat", "compatible"):
        return OpenAICompatProvider(
            api_key=api_key or "",
            model=model,
            base_url=base_url or "https://api.openai.com/v1",
        )
    if name == "gemini":
        return GeminiProvider(api_key=api_key or "", model=model)
    if name == "ollama":
        return OllamaProvider(
            model=model,
            base_url=base_url or "http://127.0.0.1:11434",
            api_key=api_key,
        )
    raise ProviderError(f"unknown provider: {name}")


__all__ = ["Provider", "ProviderError", "build_provider", "FakeProvider"]
