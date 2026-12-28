"""Bài 2 — xét luật quyền (bản rút gọn, viết để học). (LỜI GIẢI)"""
from __future__ import annotations

import re
from typing import Any


def tach_lenh(lenh: str) -> list[str] | None:
    """CHO SẴN. "a && b | c" -> ["a", "b", "c"]. None nếu có ký tự mà hàm này không hiểu chắc."""
    if re.search(r"[\"'$`()<>{}\\]", lenh):
        return None
    phan = [p.strip() for p in re.split(r"&&|\|\||\|&|[;|&\n]", lenh)]
    return phan if all(phan) else None


def khop_sao(mau: str, chu: str) -> bool:
    return re.fullmatch(".*".join(re.escape(p) for p in mau.split("*")), chu, re.DOTALL) is not None


def khop_ten(luat: str, tool: str, nhom: str) -> bool:
    if luat == tool:
        return True
    if re.fullmatch(r"mcp__(?:(?!__)[^*])+", luat):  # "mcp__ptn" = "mcp__ptn__*"
        luat += "__*"
    if "*" not in luat or (nhom == "allow" and not re.match(r"mcp__[^*]+__", luat)):
        return False
    return khop_sao(luat, tool)


def khop_lenh(mau: str, lenh: str) -> bool:
    if mau.endswith(" *") and mau.count("*") == 1 and lenh == mau[:-2]:
        return True
    return khop_sao(mau, lenh)


def xet_quyen(luat: dict[str, list[str]], tool: str, tham_so: dict[str, Any]) -> str:
    for nhom in ("deny", "ask", "allow"):
        cac_luat = ["Bash" if r == "Bash(*)" else r for r in luat.get(nhom, [])]
        if any(khop_ten(r, tool, nhom) for r in cac_luat if "(" not in r):
            return nhom
        if tool != "Bash":
            continue
        mau = [r[len("Bash("):-1] for r in cac_luat if r.startswith("Bash(") and r.endswith(")")]
        lenh = tham_so["command"].strip()
        con = tach_lenh(lenh)
        if nhom == "allow":
            if con and all(any(khop_lenh(m, c) for m in mau) for c in con):
                return nhom
        elif any(khop_lenh(m, c) for m in mau for c in con or [lenh]):
            return nhom
    return "ask"
