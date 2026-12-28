"""Module 14, bài 5 — khoá API: có hay không, sắp hết hạn chưa, có nằm trong code không.

  - Script chỉ nói CÓ hay KHÔNG. Nó không in ký tự nào của khoá, cũng không in độ dài.
  - Script không gọi Claude. Nó đọc cùng chỗ mà claude_vi đọc (biến môi trường, và .env của repo do claude_vi nạp).

Chạy:  uv run python modules/14-production/python/05_khoa.py
"""
from __future__ import annotations

import os
import sys
from collections.abc import Mapping
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tro_ly_ptn import MAU_KHOA, Settings  # noqa: E402

BIEN = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")

# Danh sách khoá của phòng thí nghiệm hư cấu: chỉ có TÊN và ngày, không có khoá. Danh sách này để trong repo được.
DANH_SACH = [
    {"ten": "tro-ly-may-dung-chung", "moi_truong": "van-hanh", "het_han": date(2027, 1, 5)},
    {"ten": "tro-ly-thu-nghiem", "moi_truong": "thu-nghiem", "het_han": date(2027, 3, 1)},
    {"ten": "viec-dem", "moi_truong": "van-hanh", "het_han": None},
    {"ten": "demo-cu", "moi_truong": "thu-nghiem", "het_han": date(2026, 12, 1)},
]


def trang_thai(env: Mapping[str, str]) -> dict[str, bool]:
    """Biến nào có giá trị. Chuỗi rỗng hay toàn dấu cách là không có."""
    return {ten: bool(env.get(ten, "").strip()) for ten in BIEN}


def can_doi(danh_sach: list[dict], hom_nay: date, truoc: timedelta = timedelta(days=14)) -> list[tuple[str, str]]:
    """(tên khoá, việc cần làm). Đổi TRƯỚC khi hết hạn, để hai khoá cùng chạy được một thời gian."""
    viec = []
    for k in danh_sach:
        if k["het_han"] is None:
            viec.append((k["ten"], "không có hạn: tự đặt lịch đổi, hoặc thay bằng khoá có hạn"))
        elif k["het_han"] <= hom_nay:
            viec.append((k["ten"], "đã hết hạn: xoá"))
        elif k["het_han"] - hom_nay <= truoc:
            viec.append((k["ten"], f"còn {(k['het_han'] - hom_nay).days} ngày: tạo khoá mới ngay"))
    return viec


def dong_co_khoa(text: str) -> list[int]:
    """Số thứ tự các dòng có chuỗi giống khoá. Chỉ trả vị trí, để báo cáo không làm lộ khoá thêm lần nữa."""
    return [i for i, dong in enumerate(text.splitlines(), 1) if MAU_KHOA.search(dong)]


def main() -> None:
    Settings.from_env()   # claude_vi nạp .env theo cách của nó; script này không tự mở file đó
    print("1) Ứng dụng có thấy khoá không")
    for ten, co in trang_thai(os.environ).items():
        print(f"   {ten:<22} {'có' if co else 'không có'}")

    print("\n2) Khoá nào cần đổi (danh sách hư cấu, tính tới 28/12/2026)")
    for ten, viec in can_doi(DANH_SACH, date(2026, 12, 28)):
        print(f"   {ten:<24} {viec}")

    print("\n3) Tìm khoá trong code")
    khoa_gia = "sk-" + "ant-" + "vi-du-" + "0" * 16   # ghép lúc chạy; không phải khoá thật
    code = f'import anthropic\n\nclient = anthropic.Anthropic(api_key="{khoa_gia}")\n'
    print(f"   Có chuỗi giống khoá ở dòng {dong_co_khoa(code)}. Nếu là khoá thật và đã commit: thu hồi khoá trước,"
          " dọn lịch sử sau.")


if __name__ == "__main__":
    main()
