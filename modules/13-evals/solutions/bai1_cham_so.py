"""Bài 1 — chấm một con số có đơn vị trong câu trả lời tiếng Việt. (LỜI GIẢI)"""
from __future__ import annotations

import math
import re
import unicodedata

# Tên đơn vị (chữ thường) -> (chiều đo, hệ số về đơn vị gốc)
DON_VI = {
    "mm": ("dài", 0.001), "cm": ("dài", 0.01), "m": ("dài", 1),
    "phút": ("thời gian", 60), "giờ": ("thời gian", 3600), "ngày": ("thời gian", 86400),
    "°c": ("nhiệt độ", 1), "kg": ("khối lượng", 1000), "g": ("khối lượng", 1),
}

TEN = "|".join(sorted(DON_VI, key=len, reverse=True))   # "mm" trước "m"
SO = re.compile(r"(?<!\w)(?<!\d[.,])(?<![^\W\d_]-)(-?)(\d+(?:[.,]\d+)*)")
DON_VI_SAU = re.compile(rf"\s*({TEN})(?![\w/])")
NOI = re.compile(r"\s*(?:[-–,]|đến|tới|hoặc|hay)\s*")


def doc_so(chu: str) -> float:
    if re.fullmatch(r"[1-9]\d{0,2}(?:\.\d{3})+", chu):
        return float(chu.replace(".", ""))
    return float(chu.replace(",", "."))


def cham_so(tra_loi: str, dap_an: dict) -> bool:
    t = unicodedata.normalize("NFC", tra_loi).lower()
    so = []   # (giá trị, đơn vị hoặc None, vị trí đầu, vị trí cuối)
    for m in SO.finditer(t):
        try:
            gia_tri = doc_so(m[2])
        except ValueError:   # "12.10.2026" không phải một con số
            continue
        dv = DON_VI_SAU.match(t, m.end())
        so.append((-gia_tri if m[1] else gia_tri, dv[1] if dv else None, m.start(), dv.end() if dv else m.end()))

    chieu, he_so = DON_VI[dap_an["don_vi"].lower()]
    dung, cung_chieu, sau = dap_an["so"] * he_so, [], None   # sau: (đơn vị, vị trí đầu) của số đứng sau
    for gia_tri, dv, dau, cuoi in reversed(so):
        if dv is None and sau and NOI.fullmatch(t, cuoi, sau[1]):
            dv = sau[0]
        if dv and DON_VI[dv][0] == chieu:
            cung_chieu.append(gia_tri * DON_VI[dv][1])
        sau = (dv, dau)
    return bool(cung_chieu) and all(math.isclose(x, dung, rel_tol=1e-9, abs_tol=1e-12) for x in cung_chieu)
