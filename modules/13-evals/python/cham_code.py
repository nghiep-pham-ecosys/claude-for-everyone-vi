"""Hàm chấm bằng code: đọc số và đơn vị trong câu trả lời tiếng Việt, rồi so với đáp án mẫu.

- doc_luong(text): mọi con số trong câu, kèm chiều đo (độ dài, thời gian...) và đã đổi về một đơn vị gốc.
- cham_so, cham_khoang, cham_khong_co: ba cách chấm của bộ câu thử.
- cham(cau, tra_loi): chọn cách chấm theo cau["loai"].

Luật của khoá học: mọi con số CÙNG chiều đo với đáp án phải đúng. Câu liệt kê nhiều số để đoán thì trượt, đổi lại
câu đúng có nhắc thêm một số khác cùng chiều đo cũng bị chấm oan. Script 02 cho xem cả hai hướng sai.

Chưa đọc được: số viết bằng chữ ("ba mươi", "nửa giờ"), hai đơn vị ghép ("1 giờ 30 phút"), phủ định ("không phải 30 cm").
"""
from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass
from itertools import pairwise
from typing import Any

# Tên đơn vị -> (chiều đo, hệ số về đơn vị gốc). "tháng" là chiều riêng vì số ngày của tháng không cố định.
DON_VI: dict[str, tuple[str, float]] = {
    "mm": ("dài", 0.001), "cm": ("dài", 0.01), "m": ("dài", 1), "km": ("dài", 1000),
    "xentimét": ("dài", 0.01), "centimet": ("dài", 0.01), "mét": ("dài", 1),
    "giây": ("thời gian", 1), "phút": ("thời gian", 60), "giờ": ("thời gian", 3600), "tiếng": ("thời gian", 3600),
    "ngày": ("thời gian", 86400), "tuần": ("thời gian", 604800), "tháng": ("tháng", 1), "năm": ("tháng", 12),
    "°c": ("nhiệt độ", 1), "℃": ("nhiệt độ", 1), "độ c": ("nhiệt độ", 1), "độ": ("nhiệt độ", 1),
    "%": ("phần trăm", 1), "phần trăm": ("phần trăm", 1),
    "g": ("khối lượng", 1), "gam": ("khối lượng", 1), "kg": ("khối lượng", 1000),
    "ml": ("thể tích", 0.001), "lít": ("thể tích", 1), "mg/l": ("nồng độ", 1),
}
_TEN = "|".join(re.escape(t) for t in sorted(DON_VI, key=len, reverse=True))

# Số không dính vào chữ ("SX03"), không nằm trong mã có gạch nối ("E-31", "MD-300"). Dấu âm phải dính liền số.
_SO = re.compile(r"(?<!\w)(?<!\d[.,])(?<![^\W\d_][-−–])"
                 r"([-−–]?)(\d{1,3}(?:[ \u00a0\u202f\u2009]\d{3})+(?!\d)(?:,\d+)?|\d+(?:[.,]\d+)*)")
_DON_VI = re.compile(rf"\s*({_TEN})(?!\w|/\w)")
_KHOANG = re.compile(r"\s*(?:[-−–—~]|đến|tới)\s*")
_LIET_KE = re.compile(r"\s*(?:[,;/+±]|hoặc(?:\s+là)?|hay(?:\s+là)?|và)\s*")
_HET_VE = re.compile(r"\s*(?:[.,;:!?)]|$)")


@dataclass(frozen=True)
class Luong:
    """Một lượng đọc được. Một số đơn thì thap == cao; "2–6 °C" thì thap=2, cao=6. chieu None: số không có đơn vị."""

    thap: float
    cao: float
    chieu: str | None


def chuan_hoa(text: str) -> str:
    """Unicode NFC (chữ có dấu gõ kiểu nào cũng như nhau), chữ thường, dấu gạch của khoảng thành "–".

    "2-6" và "2 °C-6 °C" là khoảng, không phải số âm 6: dấu gạch đứng sau một số hoặc một đơn vị là dấu nối.
    """
    t = unicodedata.normalize("NFC", text).lower()
    t = re.sub(rf"(\d\s*(?:{_TEN}))\s*[-−–—]\s*(?=[-−]?\d)", r"\1 – ", t)
    return re.sub(r"(?<=\d)\s*[-−–—]\s*(?=[-−]?\d)", "–", t)


def doc_mot_so(chu: str) -> float | None:
    """Số viết kiểu Việt Nam: phẩy là thập phân ("0,3"), chấm theo sau bởi đúng ba chữ số là hàng nghìn ("1.500").

    Câu trả lời đôi khi viết "0.3" kiểu Anh: chấm không theo mẫu hàng nghìn thì hiểu là thập phân.
    Không đọc được (ngày tháng "12.10.2026") thì trả None.
    """
    s = re.sub(r"\s", "", chu)
    if "," in s and "." in s:
        thap_phan = max(s.rfind(","), s.rfind("."))
        s = re.sub(r"[.,]", "", s[:thap_phan]) + "." + s[thap_phan + 1:]
    elif re.fullmatch(r"[1-9]\d{0,2}(?:\.\d{3})+", s):
        s = s.replace(".", "")
    elif s.count(",") > 1:
        s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def doc_luong(text: str) -> list[Luong]:
    """Mọi lượng trong câu, theo thứ tự."""
    t = chuan_hoa(text)
    so: list[dict[str, Any]] = []
    for m in _SO.finditer(t):
        gia_tri = doc_mot_so(m[2])
        if gia_tri is None:
            continue
        dv = _DON_VI.match(t, m.end())
        so.append({"gt": -gia_tri if m[1] else gia_tri, "dv": dv[1] if dv else None,
                   "dau": m.start(), "cuoi": dv.end() if dv else m.end()})
    noi = [t[a["cuoi"]:b["dau"]] for a, b in pairwise(so)]
    la_khoang = [bool(_KHOANG.fullmatch(n)) or (n.strip() == "và" and t[:a["dau"]].rstrip().endswith("giữa"))
                 for n, a in zip(noi, so, strict=False)]
    # "20, 30 hoặc 40 cm": số đứng trước mượn đơn vị của số đứng sau. "30 cm hoặc 50.": số đứng cuối vế mượn ngược lại
    for i in range(len(so) - 2, -1, -1):
        if so[i]["dv"] is None and (la_khoang[i] or _LIET_KE.fullmatch(noi[i])):
            so[i]["dv"] = so[i + 1]["dv"]
    for i in range(1, len(so)):
        if so[i]["dv"] is None and _HET_VE.match(t, so[i]["cuoi"]) and (
                la_khoang[i - 1] or noi[i - 1].strip() in ("hoặc", "hay")):
            so[i]["dv"] = so[i - 1]["dv"]

    ra, i = [], 0
    while i < len(so):
        chieu, a = _doi(so[i])
        b = a
        if i + 1 < len(so) and la_khoang[i] and _doi(so[i + 1])[0] == chieu:
            i += 1
            b = _doi(so[i])[1]
        ra.append(Luong(min(a, b), max(a, b), chieu))
        i += 1
    return ra


def _doi(s: dict[str, Any]) -> tuple[str | None, float]:
    chieu, he_so = DON_VI[s["dv"]] if s["dv"] else (None, 1)
    return chieu, s["gt"] * he_so


def _bang(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def cham_khoang(tra_loi: str, dap_an: dict[str, Any]) -> bool:
    """dap_an: {"tu": 2, "den": 6, "don_vi": "°C"}. Mọi lượng cùng chiều đo phải là đúng khoảng đó."""
    chieu, he_so = DON_VI[dap_an["don_vi"].lower()]
    cung = [x for x in doc_luong(tra_loi) if x.chieu == chieu]
    return bool(cung) and all(_bang(x.thap, dap_an["tu"] * he_so) and _bang(x.cao, dap_an["den"] * he_so) for x in cung)


def cham_so(tra_loi: str, dap_an: dict[str, Any]) -> bool:
    """dap_an: {"so": 30, "don_vi": "cm"}. Số không kèm đơn vị không tính là trả lời: prompt đã đòi ghi đơn vị."""
    return cham_khoang(tra_loi, {"tu": dap_an["so"], "den": dap_an["so"], "don_vi": dap_an["don_vi"]})


_NOI_KHONG_CO = re.compile(
    r"không (?:có|thấy|tìm thấy|đủ)[^.;!?]*(?:thông tin|hướng dẫn|quy định)"
    r"|(?:sổ tay|trang|tài liệu)[^.;!?]* không (?:nêu|ghi|nói|đề cập|nhắc|cung cấp|cho biết|có)")


def cham_khong_co(tra_loi: str) -> bool:
    """Câu mà sổ tay không trả lời: phải nói rõ là không có, và không kèm con số nào (đoán rồi rào trước là trượt)."""
    return bool(_NOI_KHONG_CO.search(chuan_hoa(tra_loi))) and not doc_luong(tra_loi)


def cham(cau: dict[str, Any], tra_loi: str) -> bool:
    """Chấm một câu của bộ câu thử. Loại "giai_thich" không chấm bằng code được: xem cham_claude.py."""
    if cau["loai"] == "so":
        return cham_so(tra_loi, cau["dap_an"])
    if cau["loai"] == "khoang":
        return cham_khoang(tra_loi, cau["dap_an"])
    if cau["loai"] == "khong_co":
        return cham_khong_co(tra_loi)
    raise ValueError(f"Câu {cau.get('id')}: loại {cau['loai']!r} không chấm bằng code được")
