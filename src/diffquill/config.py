# 吕正旗策划制作，grok负责实现

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib  # type: ignore

DEFAULTS: Dict[str, Any] = {
    "provider": "openai",
    "model": "gpt-4o-mini",
    "language": "en",
    "base_url": "https://api.openai.com/v1",
    "api_key_env": "OPENAI_API_KEY",
}


def config_path() -> Path:
    override = os.environ.get("DIFFQUILL_CONFIG")
    if override:
        return Path(override)
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg) if xdg else Path.home() / ".config"
    return base / "diffquill" / "config.toml"


def _load_toml(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    with path.open("rb") as fh:
        data = tomllib.load(fh)
    return data if isinstance(data, dict) else {}


def load_config() -> Dict[str, Any]:
    cfg = dict(DEFAULTS)
    cfg.update(_load_toml(config_path()))
    if os.environ.get("DIFFQUILL_PROVIDER"):
        cfg["provider"] = os.environ["DIFFQUILL_PROVIDER"]
    if os.environ.get("DIFFQUILL_MODEL"):
        cfg["model"] = os.environ["DIFFQUILL_MODEL"]
    if os.environ.get("DIFFQUILL_LANGUAGE"):
        cfg["language"] = os.environ["DIFFQUILL_LANGUAGE"]
    if os.environ.get("DIFFQUILL_BASE_URL"):
        cfg["base_url"] = os.environ["DIFFQUILL_BASE_URL"]
    if os.environ.get("DIFFQUILL_API_KEY_ENV"):
        cfg["api_key_env"] = os.environ["DIFFQUILL_API_KEY_ENV"]
    return cfg


def save_config(updates: Dict[str, Any]) -> Path:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    current = _load_toml(path)
    current.update({k: v for k, v in updates.items() if v is not None})
    lines = ["# diffquill config — keys stay in env vars, not here", ""]
    for key in ("provider", "model", "language", "base_url", "api_key_env"):
        if key in current:
            val = current[key]
            if isinstance(val, str):
                lines.append(f'{key} = "{val}"')
            else:
                lines.append(f"{key} = {val}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def resolve_api_key(cfg: Dict[str, Any]) -> Optional[str]:
    provider = str(cfg.get("provider", "openai")).lower()
    env_name = cfg.get("api_key_env")
    candidates = []
    if env_name:
        candidates.append(str(env_name))
    candidates.append("DIFFQUILL_API_KEY")
    if provider in ("openai", "openai_compat", "compatible"):
        candidates.append("OPENAI_API_KEY")
    elif provider == "gemini":
        candidates.extend(["GEMINI_API_KEY", "GOOGLE_API_KEY"])
    elif provider == "ollama":
        candidates.append("OLLAMA_API_KEY")
    for name in candidates:
        val = os.environ.get(name)
        if val:
            return val
    return None
