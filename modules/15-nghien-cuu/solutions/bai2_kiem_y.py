"""Bài 2 — kiểm một ý với nguồn của nó. (LỜI GIẢI)"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from so_don_vi import chuan_hoa, doc_so, viet  # noqa: E402


def _tron_ven(v: str, dau: int, cuoi: int) -> bool:
    """Đoạn v[dau:cuoi] không cắt ngang một từ, một con số hay một đơn vị."""
    c, truoc, sau = v[dau:cuoi], v[:dau], v[cuoi:]
    if c[0].isalnum() and re.search(r"\w$", truoc):
        return False
    if c[0].isdigit() and (re.search(r"[-−–/]$|\d[.,]$", truoc)
                           or re.match(r"\d{3}(?!\d)", c) and re.search(r"\d $", truoc)):
        return False   # "5 mg/L" trong "0,5 mg/L", "2 °C" trong "-2 °C", "500 mm" trong "1 500 mm"
    if c[-1].isalnum() and re.match(r"\w|/\w", sau):
        return False   # "0,5 mg" trong "0,5 mg/L"
    return not (c[-1].isdigit() and re.match(r"[.,]\d", sau))


def co_trong(cau_trich: str, van_ban: str) -> bool:
    c, v = chuan_hoa(cau_trich), chuan_hoa(van_ban)
    if not any(x.isalnum() for x in c):
        return False
    dau = v.find(c)
    while dau != -1:
        if _tron_ven(v, dau, dau + len(c)):
            return True
        dau = v.find(c, dau + 1)
    return False


def mien_duoc_phep(url: str, mien: list[str]) -> bool:
    for m in mien:
        if not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", m):
            raise ValueError(f"Tên miền {m!r} sai: chỉ chữ thường ASCII, không http://, không đường dẫn, không *")
    if re.search(r"[\s\\\x00-\x1f\x7f]", url):
        return False   # trình duyệt và urlsplit hiểu các ký tự này khác nhau
    try:
        phan = urlsplit(url)
        host, _ = phan.hostname or "", phan.port   # .port báo ValueError khi cổng sai
    except ValueError:
        return False
    if phan.scheme not in ("http", "https") or "@" in phan.netloc or not host.isascii():
        return False
    host = host.removesuffix(".")   # hostname đã là chữ thường
    return any(host == m or host.endswith("." + m) for m in mien)


def _kiem_mot(td: dict[str, str], nguon: dict[str, Any]) -> tuple[str, list[dict[str, str]]]:
    """(mức kiểm, danh sách lỗi) của một trích dẫn."""
    ma, cau = td["nguon"], td["cau_trich"]
    if ma in nguon["tai_lieu"]:
        muc, van_ban, loi = "ca_tai_lieu", [nguon["tai_lieu"][ma]], []
    elif ma.lower().startswith(("http://", "https://")):
        muc, van_ban = "doan_web", nguon["web"].get(ma, [])
        loi = [] if ma in nguon["web"] else [{"ma": "url_la", "chi_tiet": ma}]
        if not mien_duoc_phep(ma, nguon["mien"]):
            loi.append({"ma": "mien_la", "chi_tiet": ma})
    else:
        return "khong_ro", [{"ma": "nguon_la", "chi_tiet": ma}]
    if not any(co_trong(cau, v) for v in van_ban):
        loi.append({"ma": "trich_khong_co", "chi_tiet": cau})
    return muc, loi


def kiem_y(y: str, trich_dan: list[dict[str, str]], nguon: dict[str, Any]) -> dict[str, Any]:
    loi = [] if trich_dan else [{"ma": "khong_nguon", "chi_tiet": y}]
    cac_nguon, so_trong_trich = [], set()
    for td in trich_dan:
        muc, loi_td = _kiem_mot(td, nguon)
        cac_nguon.append({"nguon": td["nguon"], "muc": muc, "qua": not loi_td})
        loi += loi_td
        if not loi_td:
            so_trong_trich.update(doc_so(td["cau_trich"]))
    so = doc_so(y)
    loi += [{"ma": "so_khong_co", "chi_tiet": viet(s)} for s in so if s not in so_trong_trich]
    return {"y": y, "qua": not loi, "loi": loi, "nguon": cac_nguon, "so_da_kiem": len(so)}
