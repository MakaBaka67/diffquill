# 吕正旗策划制作，grok负责实现

from __future__ import annotations

import httpx

from diffquill.providers.base import Provider, ProviderError


class GeminiProvider(Provider):
    def __init__(self, api_key: str, model: str):
        if not api_key:
            raise ProviderError("API key missing — set GEMINI_API_KEY or GOOGLE_API_KEY")
        self.api_key = api_key
        self.model = model or "gemini-1.5-flash"

    def complete(self, system: str, user: str) -> str:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        payload = {
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": 0.2},
        }
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(url, params={"key": self.api_key}, json=payload)
        except httpx.HTTPError as exc:
            raise ProviderError(f"Gemini request failed: {exc}") from exc
        if resp.status_code >= 400:
            raise ProviderError(f"Gemini error {resp.status_code}: {resp.text[:400]}")
        data = resp.json()
        try:
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts).strip()
            if not text:
                raise KeyError("empty")
            return text
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("unexpected Gemini response shape") from exc
