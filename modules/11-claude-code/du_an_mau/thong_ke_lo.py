"""Thống kê nhiệt độ lò từ số liệu gốc (bịa). Chỉ đọc file và in ra màn hình.

Chạy:  python3 thong_ke_lo.py
"""
import csv
from pathlib import Path

NGUON = Path(__file__).resolve().parent / "data" / "goc" / "lo_LN-1200.csv"


def thong_ke(duong_dan: Path = NGUON) -> dict[str, float]:
    with duong_dan.open(encoding="utf-8", newline="") as f:
        gia_tri = [float(d["nhiet_do_c"]) for d in csv.DictReader(f) if d["nhiet_do_c"]]  # ô trống: mất tín hiệu
    return {"so_lan_do": len(gia_tri), "thap_nhat": min(gia_tri), "cao_nhat": max(gia_tri)}


if __name__ == "__main__":
    kq = thong_ke()
    print(f"số lần đo: {kq['so_lan_do']}")
    print(f"thấp nhất: {kq['thap_nhat']} độ C; cao nhất: {kq['cao_nhat']} độ C")
