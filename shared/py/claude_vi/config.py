"""Đọc config/models.yaml và biến môi trường."""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
MODELS_FILE = REPO_ROOT / "config" / "models.yaml"


@lru_cache(maxsize=1)
def load_models() -> dict[str, Any]:
    with MODELS_FILE.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def is_retired(entry: dict[str, Any], today: date | None = None) -> bool:
    """Model đã ngừng: status retired, hoặc deprecated mà đã tới ngày retire_on (YAML chưa kịp sửa)."""
    if entry.get("status") == "retired":
        return True
    retire_on = entry.get("retire_on")
    return entry.get("status") == "deprecated" and retire_on is not None and retire_on <= (today or date.today())


@dataclass(frozen=True)
class Settings:
    model: str
    max_tokens: int
    mock: bool
    record: bool

    @classmethod
    def from_env(cls) -> "Settings":
        # Nạp .env ở gốc repo TRƯỚC khi đọc biến, để CLAUDE_MODEL/MAX_TOKENS/CLAUDE_RECORD trong .env có hiệu lực.
        # Biến đã đặt trong shell (ví dụ CLAUDE_MOCK=1 ở CI) được ưu tiên, .env không ghi đè.
        from dotenv import load_dotenv

        load_dotenv(REPO_ROOT / ".env", override=False)
        cfg = load_models()
        return cls(
            model=os.getenv("CLAUDE_MODEL", cfg["default_model"]),
            max_tokens=int(os.getenv("MAX_TOKENS", "1024")),
            mock=os.getenv("CLAUDE_MOCK", "0") == "1",
            record=os.getenv("CLAUDE_RECORD", "0") == "1",
        )
