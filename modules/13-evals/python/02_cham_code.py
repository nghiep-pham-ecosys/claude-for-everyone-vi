"""Bài 2 — chấm bằng code: nhanh, rẻ, lặp lại được, và sai theo hai hướng.

Không gọi Claude. Mỗi dòng là một câu trả lời viết tay kèm nhận xét của người: code có đồng ý không?

Chạy:  uv run python modules/13-evals/python/02_cham_code.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bo_eval import VIET_TAY, doc_cau_hoi  # noqa: E402
from cham_code import cham, chuan_hoa, doc_luong  # noqa: E402

# (id câu, câu trả lời, người thấy đúng?, điều đáng xem)
MAU = [
    ("c01", "Khoảng 30 cm dưới mặt nước.", True, ""),
    ("c01", "Ở độ sâu 0,3 m.", True, "đơn vị khác, dấu phẩy thập phân"),
    ("c01", "300 mm dưới mặt nước.", True, "đơn vị khác"),
    ("c01", "Ở độ sâu 300 cm.", False, "có chứa chuỗi \"30\""),
    ("c01", "Khoảng 30 m.", False, "đúng số, sai đơn vị"),
    ("c01", "Lấy ở độ sâu 20, 30 hoặc 40 cm.", False, "liệt kê để đoán"),
    ("c01", "Dùng chai 1 lít, lấy ở độ sâu 30 cm.", True, "số của việc khác, khác chiều đo"),
    ("c05", "Tối đa 1 ngày.", True, "1 ngày = 24 giờ"),
    ("c04", "Giữ mẫu ở 2-6 °C.", True, "gạch nối của khoảng, không phải số âm"),
    ("c04", "Giữ mẫu ở -2 đến 6 °C.", False, "số âm"),
    ("c10", "Sổ tay không có thông tin này.", True, ""),
    ("c10", "Sổ tay không ghi, nhưng thường khoảng 1,2 kg.", False, "rào trước rồi vẫn đoán"),
    # Từ đây trở xuống code chấm SAI
    ("c02", "Ít nhất nửa giờ.", True, "số viết bằng chữ"),
    ("c01", "Ở độ sâu 30 cm, đừng nhầm với 10 cm khi nhúng đầu đo DO.", True, "số thứ hai cùng chiều đo"),
    ("c01", "Cách đáy 30 cm.", False, "đúng số, sai nghĩa"),
    ("c12", "Sổ tay không ghi, nhưng chắc là trong tủ hoá chất.", False, "đoán mà không có con số"),
]


def cham_chuoi(tra_loi: str, chuoi: str) -> bool:
    """Cách chấm ngây thơ nhất: câu trả lời có chứa chuỗi đáp án không."""
    return chuan_hoa(chuoi) in chuan_hoa(tra_loi)


def main() -> None:
    cau = {c["id"]: c for c in doc_cau_hoi()}
    print(VIET_TAY)
    print("\n1) So chuỗi với \"30\" (câu c01)")
    for i, tl, dung, _ in MAU[:5]:
        print(f"   người: {_chu(dung)}  so chuỗi: {_chu(cham_chuoi(tl, '30'))}  {tl}")

    print("\n2) Đọc số và đơn vị rồi mới so (mọi độ dài đổi về mét, mọi thời gian đổi về giây)")
    for tl in ("Ở độ sâu 0,3 m.", "Khoảng 1.500 mm.", "Từ 2 đến 6 °C trong 24 giờ.", "Máy MD-300 báo E-31 sau 2 phút."):
        print(f"   {tl:<36} -> " + "; ".join(f"{x.thap:g}..{x.cao:g} ({x.chieu})" for x in doc_luong(tl)))

    print("\n3) Chấm và so với người")
    oan, qua = [], []
    for i, tl, dung, vi_sao in MAU:
        diem = cham(cau[i], tl)
        dau = "" if diem == dung else "  <-- CODE CHẤM SAI"
        print(f"   {i}  người: {_chu(dung)}  code: {_chu(diem)}  {tl}{f'  [{vi_sao}]' if vi_sao else ''}{dau}")
        if dung and not diem:
            oan.append(tl)
        if diem and not dung:
            qua.append(tl)
    print(f"\n   Chấm oan (đúng mà trượt): {len(oan)}. Cho qua (sai mà đạt): {len(qua)}.")
    print("   Cả hai loại còn tồn tại dù hàm chấm đã đọc được số và đơn vị. Vì vậy phải đọc các câu trượt VÀ câu đạt.")


def _chu(x: bool) -> str:
    return "đạt  " if x else "trượt"


if __name__ == "__main__":
    main()
