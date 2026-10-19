# 吕正旗策划制作，grok负责实现

from __future__ import annotations

import httpx

from diffquill.providers.base import Provider, ProviderError


class OpenAICompatProvider(Provider):
    def __init__(self, api_key: str, model: str, base_url: str):
        if not api_key:
            raise ProviderError(
                "API key missing — set OPENAI_API_KEY or DIFFQUILL_API_KEY "
                "(or the env named in config api_key_env)"
            )
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")

    def complete(self, system: str, user: str) -> str:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(url, json=payload, headers=headers)
        except httpx.HTTPError as exc:
            raise ProviderError(f"OpenAI-compatible request failed: {exc}") from exc
        if resp.status_code >= 400:
            raise ProviderError(f"OpenAI-compatible error {resp.status_code}: {resp.text[:400]}")
        data = resp.json()
        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            raise ProviderError("unexpected OpenAI-compatible response shape") from exc
