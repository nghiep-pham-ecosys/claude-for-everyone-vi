"""So sánh hai prompt trên cùng bộ câu, mỗi câu chạy nhiều lượt.

ket_qua: {id câu: [True, False, ...]}, mỗi phần tử là một lượt chạy (True = đạt). None = lượt chưa có điểm (lỗi hạ
tầng, hoặc người chấm trả "khong_ro"): không so được cho tới khi chạy lại hay có người xem.

Quy tắc "chưa rõ" là quy tắc ngón tay cái của khoá học, KHÔNG phải thống kê. Hai con số dưới đây do khoá học chọn.
"""
from __future__ import annotations

from typing import Any

TOI_THIEU_CAU = 20    # bộ nhỏ hơn: luôn "chua_ro"
CHENH_TOI_THIEU = 5   # số câu tốt lên trừ số câu xấu đi (hoặc ngược lại) phải tới mức này


def dat_moi_lan(ket_qua: dict[str, list[bool]]) -> list[str]:
    """Câu đạt ở MỌI lượt: người dùng hỏi lúc nào cũng được trả lời đúng."""
    return [i for i, luot in ket_qua.items() if all(luot)]


def dat_it_nhat_mot_lan(ket_qua: dict[str, list[bool]]) -> list[str]:
    """Câu đạt ở ít nhất một lượt: hệ thống có thể làm được, nhưng chưa chắc làm được lần tới."""
    return [i for i, luot in ket_qua.items() if any(luot)]


def _kiem(a: dict[str, list[bool]], b: dict[str, list[bool]]) -> None:
    if a.keys() != b.keys():
        raise ValueError(f"Hai bên phải chạy cùng bộ câu. Lệch: {', '.join(sorted(a.keys() ^ b.keys()))}")
    if not a:
        raise ValueError("Chưa có câu nào")
    for i in a:
        if len(a[i]) != len(b[i]) or not a[i]:
            raise ValueError(f"Câu {i}: hai bên phải có cùng số lượt chạy, ít nhất một lượt")
        if None in a[i] or None in b[i]:
            raise ValueError(f"Câu {i}: còn lượt chưa có điểm. Chạy lại hoặc nhờ người xem trước khi so")


def so_sanh(ket_qua_a: dict[str, list[bool]], ket_qua_b: dict[str, list[bool]]) -> dict[str, Any]:
    """{"tot_len": [...], "xau_di": [...], "ket_luan": "b_tot_hon" | "a_tot_hon" | "chua_ro"}.

    Một câu tính là "đạt" khi đạt mọi lượt. tot_len: A không đạt, B đạt. xau_di: ngược lại. Giữ thứ tự câu của A.
    """
    _kiem(ket_qua_a, ket_qua_b)
    a, b = set(dat_moi_lan(ket_qua_a)), set(dat_moi_lan(ket_qua_b))
    tot_len = [i for i in ket_qua_a if i in b - a]
    xau_di = [i for i in ket_qua_a if i in a - b]
    chenh = len(tot_len) - len(xau_di)
    if len(ket_qua_a) < TOI_THIEU_CAU or abs(chenh) < CHENH_TOI_THIEU:
        ket_luan = "chua_ro"
    else:
        ket_luan = "b_tot_hon" if chenh > 0 else "a_tot_hon"
    return {"tot_len": tot_len, "xau_di": xau_di, "ket_luan": ket_luan}
