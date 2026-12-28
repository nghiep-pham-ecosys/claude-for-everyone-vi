#!/usr/bin/env python3
"""Kiểm mã nhãn chai mẫu nước: điểm-ngày-số thứ tự, ví dụ SX03-20261012-01.

    python scripts/kiem_nhan.py "SX03-20261012-01" "SX03-20261012-02"

In một dòng cho mỗi nhãn: `ĐÚNG <nhãn>`, hoặc `SAI <nhãn>: <vì sao và cách sửa>`.
Mã thoát: 0 mọi nhãn đúng, 1 có nhãn sai, 2 gọi sai cách. Chỉ dùng thư viện chuẩn (Python 3.11 trở lên), không cần
mạng, không đọc hay ghi file nào.
"""
from __future__ import annotations

import calendar
import re
import sys

MAU = "SX03-20261012-01"
CACH_DUNG = f'Cách dùng: python scripts/kiem_nhan.py "<nhãn>" ["<nhãn>" ...]   Ví dụ nhãn: {MAU}'


def _co_that(ngay: str) -> bool:
    """`ngay` là tám chữ số YYYYMMDD. Tự tính năm nhuận qua calendar, không chỉ so 1-31."""
    nam, thang, ngay_so = int(ngay[:4]), int(ngay[4:6]), int(ngay[6:])
    return nam >= 1 and 1 <= thang <= 12 and 1 <= ngay_so <= calendar.monthrange(nam, thang)[1]


def _loi_ngay(ngay: str) -> str | None:
    if not re.fullmatch(r"[0-9]{8}", ngay):
        return f"phần ngày là {ngay!r}; viết đủ tám chữ số năm, tháng, ngày, ví dụ 20261012"
    if _co_that(ngay):
        return None
    dao = ngay[4:] + ngay[2:4] + ngay[:2]  # 12102026 -> 20261012: người viết đặt ngày lên trước
    if dao.startswith("20") and _co_that(dao):
        return f"ngày viết theo thứ tự năm, tháng, ngày; có phải bạn muốn viết {dao}?"
    if ngay[:4] != "0000" and 1 <= int(ngay[4:6]) <= 12:
        so_ngay = calendar.monthrange(int(ngay[:4]), int(ngay[4:6]))[1]
        return (f"ngày {ngay[6:]}/{ngay[4:6]}/{ngay[:4]} không có thật, tháng đó chỉ có ngày 01 tới {so_ngay}; "
                "xem lại ngày lấy mẫu")
    return f"ngày {ngay} không có thật; viết năm, tháng, ngày, ví dụ 20261012 là 12/10/2026"


def kiem_nhan(nhan: str) -> str | None:
    """None nếu nhãn đúng; nếu sai thì lời nhắn nói vì sao và sửa thế nào."""
    if nhan != "".join(nhan.split()):
        return "nhãn có khoảng trắng; xoá mọi khoảng trắng"
    phan = nhan.split("-")
    if len(phan) != 3:
        return f"nhãn phải có ba phần điểm-ngày-số thứ tự nối bằng dấu -, đang có {len(phan)} phần; ví dụ {MAU}"
    diem, ngay, so = phan
    if not re.fullmatch(r"[A-Z]{2}[0-9]{2}", diem):
        if re.fullmatch(r"[A-Za-z]{2}[0-9]{2}", diem):
            return f"điểm lấy mẫu viết chữ in hoa; sửa {diem} thành {diem.upper()}"
        return f"điểm lấy mẫu là {diem!r}; viết hai chữ cái in hoa không dấu rồi hai chữ số, ví dụ SX03"
    if loi := _loi_ngay(ngay):
        return loi
    if not re.fullmatch(r"[0-9]{2}", so):
        goi_y = f"sửa {so} thành {int(so):02d}" if re.fullmatch(r"[1-9]", so) else "ví dụ 01"
        return f"số thứ tự phải có đúng hai chữ số, từ 01 tới 99; {goi_y}"
    if so == "00":
        return "số thứ tự bắt đầu từ 01, không có 00"
    return None


def main(argv: list[str]) -> int:
    if argv in (["-h"], ["--help"]):
        print(CACH_DUNG)
        return 0
    if not argv:
        print(f"Chưa có nhãn nào để kiểm. {CACH_DUNG}", file=sys.stderr)
        return 2
    sai = 0
    for nhan in argv:
        loi = kiem_nhan(nhan)
        sai += loi is not None
        hien = nhan if nhan.isprintable() else repr(nhan)  # xuống dòng, ký tự ẩn: vẫn chỉ in một dòng
        print(f"ĐÚNG {hien}" if loi is None else f"SAI {hien}: {loi}")
    return 1 if sai else 0


if __name__ == "__main__":
    for luong in (sys.stdout, sys.stderr):
        luong.reconfigure(encoding="utf-8")  # console Windows có thể không in được tiếng Việt
    sys.exit(main(sys.argv[1:]))
