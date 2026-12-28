"""Bài 3 — đọc kết quả của `claude -p --output-format json` mà không nhầm lỗi thành câu trả lời. (LỜI GIẢI)"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


class LoiChay(Exception):
    def __init__(self, loi_nhan: str, chi_phi_usd: float | None = None):
        super().__init__(loi_nhan)
        self.chi_phi_usd = chi_phi_usd


@dataclass
class KetQua:
    noi_dung: Any
    chi_phi_usd: float | None
    bi_tu_choi: list[str] = field(default_factory=list)


def doc_ket_qua(json_text: str, can_cau_truc: bool = False) -> KetQua:
    try:
        kq = json.loads(json_text)
    except json.JSONDecodeError as loi:
        raise LoiChay(f"stdout không phải JSON: {loi}") from loi
    if not isinstance(kq, dict):
        raise LoiChay("kết quả không phải object JSON")

    gia = kq.get("total_cost_usd")
    chi_phi = float(gia) if isinstance(gia, (int, float)) and not isinstance(gia, bool) else None
    subtype = kq.get("subtype")
    if kq.get("is_error") is not False or subtype != "success":
        chi_tiet = "; ".join(str(x) for x in [kq.get("result"), *(kq.get("errors") or [])] if x)
        raise LoiChay(f"lần chạy lỗi (subtype={subtype}): {chi_tiet or 'không có lời nhắn'}", chi_phi)
    if can_cau_truc and "structured_output" not in kq:
        raise LoiChay(f"subtype={subtype} nhưng thiếu structured_output: {kq.get('result', '')}", chi_phi)

    return KetQua(noi_dung=kq["structured_output"] if can_cau_truc else kq.get("result"), chi_phi_usd=chi_phi,
                  bi_tu_choi=[t["tool_name"] for t in kq.get("permission_denials") or []])
