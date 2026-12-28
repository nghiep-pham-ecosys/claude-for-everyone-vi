"""Bài 3 — so sánh hai prompt trên cùng bộ câu, và biết khi nào phải nói "chưa rõ". (LỜI GIẢI)"""
from __future__ import annotations

from typing import Any

TOI_THIEU_CAU = 20
CHENH_TOI_THIEU = 5


def so_sanh(ket_qua_a: dict[str, list[Any]], ket_qua_b: dict[str, list[Any]]) -> dict[str, Any]:
    if ket_qua_a.keys() != ket_qua_b.keys() or not ket_qua_a:
        raise ValueError("hai bên phải chạy cùng bộ câu, có ít nhất một câu")
    tot_len, xau_di = [], []
    for i, luot_a in ket_qua_a.items():
        luot_b = ket_qua_b[i]
        if not luot_a or len(luot_a) != len(luot_b):
            raise ValueError(f"câu {i}: số lượt chạy khác nhau hoặc bằng 0")
        if None in luot_a or None in luot_b:
            raise ValueError(f"câu {i}: còn lượt chưa có điểm")
        a, b = all(luot_a), all(luot_b)
        if b and not a:
            tot_len.append(i)
        elif a and not b:
            xau_di.append(i)
    chenh = len(tot_len) - len(xau_di)
    if len(ket_qua_a) < TOI_THIEU_CAU or abs(chenh) < CHENH_TOI_THIEU:
        ket_luan = "chua_ro"
    else:
        ket_luan = "b_tot_hon" if chenh > 0 else "a_tot_hon"
    return {"tot_len": tot_len, "xau_di": xau_di, "ket_luan": ket_luan}
