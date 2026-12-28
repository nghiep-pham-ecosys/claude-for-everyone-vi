"""Bài 4 — kiểm người chấm: so với nhãn của người, tách hai loại lỗi.

Không gọi Claude. data/nhan_nguoi.jsonl có 15 câu trả lời; nhãn "nguoi" và điểm "may" đều do khoá học viết tay.

Chạy:  uv run python modules/13-evals/python/04_kiem_nguoi_cham.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bo_eval import DATA, VIET_TAY, doc_jsonl  # noqa: E402


def do_nguoi_cham(nguoi: list[str], may: list[str]) -> dict[str, Any]:
    """So điểm của người chấm máy với nhãn của người, từng câu một.

    khop: số câu giống nhau. cham_oan: người nói đạt, máy nói khong_dat. cho_qua: người nói khong_dat, máy nói dat.
    khong_ro: máy không quyết được, tính là chưa khớp nhưng không phải lỗi oan hay lỗi cho qua.
    """
    if len(nguoi) != len(may) or not nguoi:
        raise ValueError("cần hai danh sách cùng độ dài, có ít nhất một câu")
    if set(nguoi) - {"dat", "khong_dat"} or set(may) - {"dat", "khong_dat", "khong_ro"}:
        raise ValueError("nhãn lạ: lời gọi chấm hỏng phải chạy lại trước khi so")
    cap = list(zip(nguoi, may, strict=True))
    return {
        "so_cau": len(cap),
        "khop": sum(n == m for n, m in cap),
        "cham_oan": cap.count(("dat", "khong_dat")), "nguoi_dat": nguoi.count("dat"),
        "cho_qua": cap.count(("khong_dat", "dat")), "nguoi_khong_dat": nguoi.count("khong_dat"),
        "khong_ro": may.count("khong_ro"),
    }


def in_ra(ten: str, d: dict[str, Any]) -> None:
    print(f"   {ten:<22} khớp {d['khop']}/{d['so_cau']} ({d['khop'] / d['so_cau']:.0%})"
          f" | chấm oan {d['cham_oan']}/{d['nguoi_dat']} câu đúng"
          f" | cho qua {d['cho_qua']}/{d['nguoi_khong_dat']} câu sai | không rõ {d['khong_ro']}")


def main() -> None:
    ds = doc_jsonl(DATA / "nhan_nguoi.jsonl")
    nguoi, may = [d["nguoi"] for d in ds], [d["may"] for d in ds]
    print(VIET_TAY)
    print(f"\n1) Hai người chấm trên cùng {len(ds)} câu, tiêu chí du_y")
    in_ra("luôn nói \"đạt\"", do_nguoi_cham(nguoi, ["dat"] * len(ds)))
    in_ra("người chấm mẫu", do_nguoi_cham(nguoi, may))
    print("   Tỉ lệ khớp bằng nhau. Người chấm thứ nhất vô dụng: nó cho qua mọi câu sai.")
    print("   Bộ nhãn càng lệch về một phía thì tỉ lệ khớp càng che được điều này. Luôn báo hai loại lỗi riêng.")

    print("\n2) Đọc các câu lệch của người chấm mẫu")
    for d in ds:
        if d["nguoi"] != d["may"]:
            print(f"   {d['id']} ({d['cau']})  người: {d['nguoi']}, máy: {d['may']}\n      {d['tra_loi']}")
    print("   Câu hỏi khi đọc: thang chấm có nói rõ trường hợp này chưa? Nhãn của người có sai không?"
          "\n   Sửa thang hoặc sửa nhãn, rồi chấm lại CẢ bộ, không chỉ câu vừa sửa.")


if __name__ == "__main__":
    main()
