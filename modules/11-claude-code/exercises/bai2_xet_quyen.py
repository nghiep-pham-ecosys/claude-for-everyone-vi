"""Bài 2 — xét luật quyền (bản rút gọn, viết để học).

xet_quyen(luat, tool, tham_so) -> "deny" | "ask" | "allow"
    luat:    {"deny": [...], "ask": [...], "allow": [...]}, thiếu khoá nào thì coi như danh sách rỗng.
    tham_so: input của tool, ví dụ {"command": "git log"} với Bash.

    - Xét deny, rồi ask, rồi allow. Khớp nhóm nào trước thì trả tên nhóm đó. Không khớp gì: "ask" (chế độ Manual).
    - Dạng luật cần hiểu:
        "Read", "Bash"...          đúng tên tool (Bash và Bash(*) là một)
        "Bash(mẫu)"                `*` thay cho chuỗi bất kỳ; không có `*` thì phải khớp cả lệnh.
                                   Mẫu có đúng một `*`, đứng cuối sau một dấu cách, khớp cả lệnh trần:
                                   "git log *" khớp "git log", không khớp "git logx".
        "mcp__ptn__tra_lich"       đúng một tool
        "mcp__ptn__*", "mcp__ptn"  mọi tool của server ptn (không khớp server ptn2)
        "mcp__*", "*"              ở deny và ask: khớp theo `*`. Ở allow: bị BỎ QUA, không khớp gì.
    - Lệnh ghép: dùng tach_lenh() cho sẵn bên dưới.
        deny, ask: chỉ cần MỘT lệnh con khớp.
        allow:     MỌI lệnh con đều phải khớp một luật allow (có thể khác nhau). tach_lenh() trả None thì
                   không luật Bash(mẫu) nào ở allow được khớp; deny và ask khi đó so với nguyên cả lệnh.
                   Luật "Bash" và "Bash(*)" vẫn khớp mọi lệnh.

Chấm:  CHAM=exercises uv run pytest modules/11-claude-code -q
"""
from __future__ import annotations

import re
from typing import Any


def tach_lenh(lenh: str) -> list[str] | None:
    """CHO SẴN. "a && b | c" -> ["a", "b", "c"]. None nếu có ký tự mà hàm này không hiểu chắc.

    Rất thận trọng: dấu nháy, $, `, ngoặc, chuyển hướng đều trả None. Không hiểu thì để người dùng quyết định.
    """
    if re.search(r"[\"'$`()<>{}\\]", lenh):
        return None
    phan = [p.strip() for p in re.split(r"&&|\|\||\|&|[;|&\n]", lenh)]
    return phan if all(phan) else None


def xet_quyen(luat: dict[str, list[str]], tool: str, tham_so: dict[str, Any]) -> str:
    raise NotImplementedError("TODO: bài 2")
