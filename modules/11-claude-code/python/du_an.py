"""Phần dùng chung cho các script module 11: đọc file cấu hình và dữ liệu mẫu của du_an_mau/.

Không gọi Claude, không gọi lệnh `claude`, không cần mạng hay API key.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

MODULE = Path(__file__).resolve().parents[1]
DU_AN = MODULE / "du_an_mau"
DATA = MODULE / "data"


def doc_json(duong_dan: Path) -> Any:
    return json.loads(duong_dan.read_text("utf-8"))


def settings(du_an: Path = DU_AN) -> dict[str, Any]:
    return doc_json(du_an / ".claude" / "settings.json")


def su_kien(ten: str, du_an: Path = DU_AN) -> dict[str, Any]:
    """Sự kiện PreToolUse mẫu (viết tay theo docs), thay {{DU_AN}} bằng đường dẫn thật."""
    chu = (DATA / f"su_kien_{ten}.json").read_text("utf-8")
    return json.loads(chu.replace("{{DU_AN}}", du_an.as_posix()))


if __name__ == "__main__":
    print(f"Dự án mẫu: {DU_AN.name}; file cấu hình: CLAUDE.md, .claude/settings.json, .mcp.json")
