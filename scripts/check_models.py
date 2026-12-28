#!/usr/bin/env python3
"""Quét mọi chuỗi claude-* trong repo, đối chiếu config/models.yaml.

- Model không có trong allowlist           -> lỗi
- Model retired ngoài legacy/ và docs/     -> lỗi
- Model deprecated ngoài legacy/ và docs/  -> cảnh báo; tới ngày retire_on thì coi như retired -> lỗi
- default_model không active               -> lỗi
Thoát mã 1 nếu có lỗi.
"""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shared" / "py"))

from claude_vi.config import is_retired  # noqa: E402

PATTERN = re.compile(r"\bclaude-(?:fable|mythos|opus|sonnet|haiku|3|2|instant)[a-z0-9.\-]*\b")
SCAN_SUFFIXES = {".py", ".ts", ".ipynb", ".md", ".yml", ".yaml", ".json", ".toml"}
SKIP_DIRS = {".git", ".venv", "node_modules", "fixtures", "site", "tests"}  # tests cố ý dùng model sai
# Tên package/module chứa chữ "claude-" nhưng không phải model ID
IGNORE = {"claude-agent-sdk"}


def scan(root: Path, config: dict[str, Any], today: date | None = None) -> tuple[list[str], list[str]]:
    """(lỗi, cảnh báo) khi quét mọi file dưới root."""
    cfg = config["models"]
    errors, warnings = [], []
    default = config["default_model"]
    if cfg.get(default, {}).get("status") != "active":
        errors.append(f"config/models.yaml: default_model '{default}' không active")
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in SCAN_SUFFIXES or path == root / "config" / "models.yaml":
            continue
        rel = path.relative_to(root)
        if SKIP_DIRS & set(rel.parts):
            continue
        in_legacy = "legacy" in rel.parts or "docs" in rel.parts
        for lineno, line in enumerate(path.read_text("utf-8", errors="ignore").splitlines(), 1):
            for m in PATTERN.finditer(line):
                model = m.group(0).rstrip(".-")
                if model in IGNORE:
                    continue
                where = f"{rel}:{lineno}"
                entry = cfg.get(model)
                if entry is None:
                    errors.append(f"{where}: '{model}' không có trong config/models.yaml")
                elif is_retired(entry, today) and not in_legacy:
                    errors.append(f"{where}: '{model}' đã retired")
                elif entry.get("status") == "deprecated" and not in_legacy:
                    warnings.append(f"{where}: '{model}' deprecated, retire {entry.get('retire_on')}")
    return errors, warnings


def main() -> int:
    errors, warnings = scan(ROOT, yaml.safe_load((ROOT / "config" / "models.yaml").read_text("utf-8")))
    for w in warnings:
        print(f"CẢNH BÁO  {w}")
    for e in errors:
        print(f"LỖI       {e}")
    print(f"\n{len(errors)} lỗi, {len(warnings)} cảnh báo")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
