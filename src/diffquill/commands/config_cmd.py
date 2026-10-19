# 吕正旗策划制作，grok负责实现

from __future__ import annotations

import argparse
import sys

from diffquill.config import config_path, load_config, save_config

ALLOWED = ("provider", "model", "language", "base_url", "api_key_env")


def run_config(args: argparse.Namespace) -> int:
    if args.config_action == "show":
        cfg = load_config()
        print(f"config file: {config_path()}")
        for key in ALLOWED:
            print(f"  {key} = {cfg.get(key)}")
        return 0

    if args.config_action == "set":
        if args.key not in ALLOWED:
            keys = ", ".join(ALLOWED)
            print(
                f"error: unknown key '{args.key}'. choose from: {keys}",
                file=sys.stderr,
            )
            return 1
        if args.key == "provider" and args.value.lower() not in (
            "openai",
            "openai_compat",
            "compatible",
            "gemini",
            "ollama",
            "fake",
        ):
            print("error: provider must be openai | gemini | ollama | fake", file=sys.stderr)
            return 1
        if args.key == "language" and args.value.lower() not in ("en", "zh", "zh-cn", "zh_cn"):
            print("error: language must be en or zh", file=sys.stderr)
            return 1
        path = save_config({args.key: args.value})
        print(f"updated {args.key} in {path}")
        return 0

    print("usage: diffquill config show | diffquill config set <key> <value>", file=sys.stderr)
    return 1
