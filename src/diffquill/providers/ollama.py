# 吕正旗策划制作，grok负责实现

from __future__ import annotations

from typing import Optional

import httpx

from diffquill.providers.base import Provider, ProviderError


class OllamaProvider(Provider):
    def __init__(self, model: str, base_url: str, api_key: Optional[str] = None):
        self.model = model or "llama3.2"
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def complete(self, system: str, user: str) -> str:
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        try:
            with httpx.Client(timeout=120.0) as client:
                resp = client.post(url, json=payload, headers=headers)
        except httpx.HTTPError as exc:
            raise ProviderError(f"Ollama request failed: {exc}") from exc
        if resp.status_code >= 400:
            raise ProviderError(f"Ollama error {resp.status_code}: {resp.text[:400]}")
        data = resp.json()
        try:
            return data["message"]["content"].strip()
        except (KeyError, TypeError, AttributeError) as exc:
            raise ProviderError("unexpected Ollama response shape") from exc
