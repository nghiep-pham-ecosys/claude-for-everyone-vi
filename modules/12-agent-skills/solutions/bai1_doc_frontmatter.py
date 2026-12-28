"""Bài 1 — tách frontmatter YAML và phần thân của một file SKILL.md. (LỜI GIẢI)"""
from __future__ import annotations

from typing import Any

import yaml


class LoiFrontmatter(ValueError):
    """Frontmatter có mở nhưng không dùng được."""


def doc_frontmatter(text: str) -> tuple[dict[str, Any] | None, str]:
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    dong = text.split("\n")  # không dùng splitlines(): nó cắt cả ở U+2028 và vài ký tự khác, làm lệch số dòng
    if dong[0].rstrip() != "---":
        return None, text
    cuoi = next((i for i, d in enumerate(dong[1:], 1) if d.rstrip() == "---"), None)
    if cuoi is None:
        raise LoiFrontmatter("Thiếu dòng `---` đóng frontmatter. Thêm một dòng `---` sau trường cuối cùng.")
    try:
        truong = yaml.safe_load("\n".join(dong[1:cuoi]))
    except (yaml.YAMLError, ValueError, RecursionError) as e:
        vi_tri = getattr(e, "problem_mark", None)
        o_dau = f" ở dòng {vi_tri.line + 2}" if vi_tri else ""  # +1 vì đếm từ 0, +1 vì dòng `---` mở
        raise LoiFrontmatter(f"YAML không đọc được{o_dau}: {getattr(e, 'problem', None) or e}. "
                             "Giá trị có dấu `: ` hoặc ký tự đặc biệt thì đặt trong dấu ngoặc kép.") from e
    if truong is None:
        truong = {}
    if not isinstance(truong, dict):
        raise LoiFrontmatter(f"Frontmatter phải là các dòng `khoá: giá trị`, đang là {type(truong).__name__}.")
    return truong, "\n".join(dong[cuoi + 1:])
