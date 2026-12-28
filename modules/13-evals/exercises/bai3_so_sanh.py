"""Bài 3 — so sánh hai prompt trên cùng bộ câu, và biết khi nào phải nói "chưa rõ".

ket_qua_a, ket_qua_b: {id câu: [True, False, ...]}; mỗi phần tử là một lượt chạy (True = đạt, None = chưa có điểm).

so_sanh(ket_qua_a, ket_qua_b) -> dict
    1. Raise ValueError khi không so được:
       - hai bên khác tập câu (khác thứ tự thì không sao), hoặc không có câu nào;
       - một câu có số lượt khác nhau giữa hai bên, hoặc không có lượt nào;
       - còn lượt là None: lượt chưa có điểm không được lặng lẽ tính là trượt.
    2. Một câu "đạt" khi đạt ở MỌI lượt.
    3. Trả {"tot_len": [id: A không đạt, B đạt], "xau_di": [id: A đạt, B không đạt], "ket_luan": ...}.
       Hai danh sách theo thứ tự câu trong ket_qua_a.
    4. ket_luan: "chua_ro" khi bộ có ít hơn TOI_THIEU_CAU câu, hoặc |số tốt lên - số xấu đi| < CHENH_TOI_THIEU.
       Ngược lại "b_tot_hon" hoặc "a_tot_hon".

    Hai con số ngưỡng là quy tắc ngón tay cái của khoá học, không phải thống kê.

Chấm:  CHAM=exercises uv run pytest modules/13-evals -q
"""
from __future__ import annotations

from typing import Any

TOI_THIEU_CAU = 20
CHENH_TOI_THIEU = 5


def so_sanh(ket_qua_a: dict[str, list[Any]], ket_qua_b: dict[str, list[Any]]) -> dict[str, Any]:
    raise NotImplementedError("TODO: bài 3")
