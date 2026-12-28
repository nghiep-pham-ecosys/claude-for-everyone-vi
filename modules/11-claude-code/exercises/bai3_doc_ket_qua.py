"""Bài 3 — đọc kết quả của `claude -p --output-format json` mà không nhầm lỗi thành câu trả lời.

doc_ket_qua(json_text, can_cau_truc=False) -> KetQua
    json_text: chữ mà lệnh in ra stdout. can_cau_truc=True khi bạn đã truyền --json-schema.

    Ném LoiChay (kèm chi_phi_usd nếu đọc được, không thì None) khi:
      - không phải JSON, hoặc không phải object;
      - is_error không phải là false (kể cả khi subtype là "success", và kể cả khi thiếu trường is_error);
      - subtype khác "success";
      - can_cau_truc mà KHÔNG CÓ trường structured_output. Giá trị rỗng như [] hay {} thì vẫn là có.
    Lời nhắn của LoiChay chứa subtype (nếu có) và chữ trong `result` hoặc `errors` (nếu có).

    Thành công thì trả KetQua:
      - noi_dung:    structured_output nếu can_cau_truc, ngược lại là `result`;
      - chi_phi_usd: total_cost_usd. Thiếu hoặc không phải số thì None, KHÔNG phải 0: "không biết" khác "miễn phí";
      - bi_tu_choi:  tên các tool trong permission_denials, giữ thứ tự.

Chấm:  CHAM=exercises uv run pytest modules/11-claude-code -q
"""
from __future__ import annotations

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
    raise NotImplementedError("TODO: bài 3")
