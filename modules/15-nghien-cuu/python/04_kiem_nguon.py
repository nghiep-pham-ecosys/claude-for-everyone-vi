"""Bài 4 — kiểm nguồn bằng code: có trích dẫn chưa phải là đúng.

Không gọi Claude. Chạy trên ba báo cáo mẫu và kết quả web mẫu.

Chạy:  uv run python modules/15-nghien-cuu/python/04_kiem_nguon.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from phong_nc import MODULE, doc_bao_cao, nap_giai, web_mau  # noqa: E402
from tro_ly import CODE_KHONG_KIEM, MUC, kiem_y  # noqa: E402

mien_duoc_phep = nap_giai(MODULE, "bai2_kiem_y").mien_duoc_phep
MIEN = ["example.org"]
W = web_mau()
WEB, AD = W["bao_duong"], W["quang_cao"]
CAU_12 = "Nắp cảm biến được thay sau mỗi 12 tháng, khi độ trôi còn dưới 0,15 mg/L."


def _td(nguon: str, cau: str) -> list[dict[str, str]]:
    return [{"nguon": nguon, "cau_trich": cau}]


# (điều muốn cho xem, ý, trích dẫn)
MAU = [
    ("đúng", "Ở hồ, nắp thay sau 12 tháng.", _td("bc1_ho_chua", CAU_12)),
    ("câu trích bịa", "Ở hồ, nắp thay sau 24 tháng.", _td("bc1_ho_chua", "Nắp cảm biến được thay sau mỗi 24 tháng")),
    ("câu trích thật, số trong ý khác", "Ở hồ, nắp thay sau 18 tháng.", _td("bc1_ho_chua", CAU_12)),
    ("đúng số, sai đơn vị", "Ở hồ, nắp thay sau 12 tuần.", _td("bc1_ho_chua", CAU_12)),
    ("câu trích cắt ngang con số", "Ở hồ, nắp thay sau 2 tháng.", _td("bc1_ho_chua", "2 tháng")),
    ("ý không có nguồn", "Điện cực quang bền hơn điện cực màng.", []),
    ("đoạn web đã nhận", "Một trạm thay nắp sau 8 tháng.", _td(WEB["url"], WEB["text"])),
    ("URL không có trong kết quả", "Một trạm thay nắp sau 8 tháng.", _td(WEB["url"] + "-2", WEB["text"])),
    ("tên miền không được phép", "Có loại nắp dùng 10 năm.", _td(AD["url"], AD["text"])),
    ("SAI NGHĨA mà code cho qua", "Nắp hỏng sau 12 tháng.", _td("bc1_ho_chua", CAU_12)),
]
URL_THU = ["https://example.org/a", "https://docs.example.org/a", "https://EXAMPLE.org./a", "https://example.org:8443/a",
           "https://example.org.bay.example.net/", "https://notexample.org/", "https://example.org@bay.example.net/",
           "https://bay.example.net/example.org?x=example.org", "https://ex\u0430mple.org/", "https://xn--exmple-4nf.org/"]


def main() -> None:
    nguon = {"tai_lieu": doc_bao_cao(), "web": {WEB["url"]: [WEB["text"]], AD["url"]: [AD["text"]]}, "mien": MIEN}
    print("1) Mười ý, mỗi ý một kiểu đúng sai")
    for ten, y, trich in MAU:
        kq = kiem_y(y, trich, nguon)
        muc = ", ".join(n["muc"] for n in kq["nguon"]) or "không có nguồn"
        print(f"   {'QUA ' if kq['qua'] else 'BÁO '} {ten}\n        ý: {y} [{muc}]")
        for x in kq["loi"]:
            print(f"        {x['ma']}: {x['chi_tiet']}")

    print(f"\n2) Tên miền giả gần giống. Danh sách được phép: {MIEN}")
    for url in URL_THU:
        print(f"   {'được ' if mien_duoc_phep(url, MIEN) else 'CHẶN '} {url!a}")

    print("\n3) Mức kiểm của từng loại nguồn")
    for ma, y in MUC.items():
        print(f"   {ma:<12} {y}")
    print("\n4) Code KHÔNG kiểm được. Phần này là việc của người đọc")
    for x in CODE_KHONG_KIEM:
        print("   -", x)


if __name__ == "__main__":
    main()
