# 吕正旗策划制作，grok负责实现

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from diffquill.config import load_config, resolve_api_key
from diffquill.gitutil import (
    GitError,
    list_repo_files,
    repo_root,
    sample_file_contents,
)
from diffquill.prompts import readme_system, readme_user
from diffquill.providers import ProviderError, build_provider


def run_readme(args: argparse.Namespace) -> int:
    cfg = load_config()
    language = args.lang or cfg.get("language", "en")
    if args.provider:
        cfg["provider"] = args.provider

    try:
        root = repo_root()
        files = list_repo_files(root)
    except GitError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    samples = sample_file_contents(files, root)
    file_list = "\n".join(f"- {f}" for f in files[:200])
    project_name = root.name

    try:
        provider = build_provider(cfg, api_key=resolve_api_key(cfg))
    except ProviderError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    try:
        draft = provider.complete(
            readme_system(str(language)),
            readme_user(file_list, samples, project_name),
        ).strip()
    except ProviderError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    target = Path(args.output) if args.output else root / "README.md"

    if args.dry_run:
        print(draft)
        print(f"\n(dry-run) would write {target}")
        return 0

    if target.exists() and not args.force:
        print(f"{target} already exists.")
        answer = input("Overwrite? [y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            print("aborted — pass --force to overwrite without asking")
            return 1

    target.write_text(draft + ("\n" if not draft.endswith("\n") else ""), encoding="utf-8")
    print(f"wrote {target}")
    return 0
