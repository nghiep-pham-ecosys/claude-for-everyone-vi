"""Bài 2 — kiểm một ý với nguồn của nó.

Cho sẵn trong python/so_don_vi.py:
    chuan_hoa(text)  Unicode NFC và gộp khoảng trắng
    doc_so(text)     [(giá trị, đơn vị)], ví dụ [(Decimal("12"), "tháng")]
    viet(so)         "12 tháng"

co_trong(cau_trich, van_ban) -> bool
    cau_trich có NGUYÊN VĂN trong van_ban, sau khi chuan_hoa cả hai. Không bỏ dấu, không đổi hoa thường, không so gần
    giống. Câu trích không có chữ hay số nào: False. Câu trích không được cắt ngang một từ, một con số hay một đơn vị:
    "2 tháng" không có trong "12 tháng", "5 mg/L" không có trong "0,5 mg/L", "2 °C" không có trong "-2 °C",
    "0,5 mg" không có trong "0,5 mg/L", "500 mm" không có trong "1 500 mm", "sau 12" không có trong "sau 12,5".

mien_duoc_phep(url, mien) -> bool
    host của url là một mục trong mien, hoặc là tên miền con của nó. Không phân biệt hoa thường; một dấu chấm ở cuối host
    và số cổng được bỏ qua. Chỉ nhận http và https. False khi URL có phần user ("...@"), khoảng trắng, dấu "\\", ký tự
    điều khiển, cổng sai, hoặc host có ký tự ngoài ASCII. mien rỗng: không URL nào được phép.
    Mục trong mien có http://, đường dẫn, "*", chữ hoa hay chữ ngoài ASCII: ValueError. Gợi ý: urllib.parse.urlsplit.

kiem_y(y, trich_dan, nguon) -> dict
    trich_dan: [{"nguon": <mã tài liệu hoặc URL>, "cau_trich": ...}]
    nguon: {"tai_lieu": {mã: toàn văn}, "web": {url: [đoạn trích đã nhận]}, "mien": [...]}
    Trả {"y": y, "qua": <loi rỗng>, "loi": [{"ma", "chi_tiet"}], "nguon": [{"nguon", "muc", "qua"}], "so_da_kiem": n}

    muc: "ca_tai_lieu" khi nguồn là một mã trong tai_lieu; "doan_web" khi nguồn là http(s)://; còn lại "khong_ro".
    ma của lỗi:
        "khong_nguon"     trich_dan rỗng (chi_tiet: chính ý đó)
        "nguon_la"        muc là "khong_ro" (chi_tiet: nguồn)
        "url_la"          URL không nằm trong nguon["web"] (chi_tiet: URL)
        "mien_la"         tên miền không được phép (chi_tiet: URL)
        "trich_khong_co"  co_trong sai với toàn văn, hoặc với mọi đoạn đã nhận từ URL đó (chi_tiet: câu trích)
        "so_khong_co"     một con số trong y không có trong câu trích nào ĐÃ QUA, cùng giá trị và cùng đơn vị
                          (chi_tiet: viet(số)). Câu trích hỏng không chứng minh được con số nào.
    so_da_kiem: số con số tìm thấy trong y.

Chấm:  CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/15-nghien-cuu -q
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from so_don_vi import chuan_hoa, doc_so, viet  # noqa: E402, F401


def co_trong(cau_trich: str, van_ban: str) -> bool:
    raise NotImplementedError("TODO: bài 2")


def mien_duoc_phep(url: str, mien: list[str]) -> bool:
    raise NotImplementedError("TODO: bài 2")


def kiem_y(y: str, trich_dan: list[dict[str, str]], nguon: dict[str, Any]) -> dict[str, Any]:
    raise NotImplementedError("TODO: bài 2")
