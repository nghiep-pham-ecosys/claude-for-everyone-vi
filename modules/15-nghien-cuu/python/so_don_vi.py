"""Đọc con số kèm đơn vị trong câu tiếng Việt. Dùng cho bước kiểm "số trong ý có nằm trong câu trích không".

Khác module 13: ở đây KHÔNG đổi đơn vị. "6 tháng" và "0,5 năm" là hai thứ khác nhau, để người đọc tự xem. Hàm được viết
nghiêng về phía báo nhầm: báo thừa thì người đọc mất vài giây, bỏ sót thì con số sai lọt vào báo cáo.
"""
from __future__ import annotations

import re
import unicodedata
from decimal import Decimal

# Cách viết -> tên chuẩn. Phân biệt hoa thường: "mPa" và "MPa" là hai đơn vị.
DON_VI = {
    **{x: x for x in ("mg", "g", "kg", "mm", "cm", "m", "km", "°C", "%", "NTU", "mV", "V", "giây", "phút", "giờ",
                      "ngày", "tuần", "tháng", "năm", "lần", "trạm", "điểm", "mẫu", "cặp", "nắp", "điện cực", "USD")},
    "mg/L": "mg/L", "mg/l": "mg/L", "µg/L": "µg/L", "\u03bcg/L": "µg/L", "µS/cm": "µS/cm", "\u03bcS/cm": "µS/cm",
    "g/L": "g/L", "lít": "lít", "L": "lít", "mL": "mL", "ml": "mL", "độ C": "°C", "° C": "°C",
}
# Vật được đếm: "4 điện cực" và "3 điện cực" ở hai báo cáo không phải là mâu thuẫn
DEM = frozenset({"lần", "trạm", "điểm", "mẫu", "cặp", "nắp", "điện cực"})
MA = "mã"   # "MD-300", "CO2": không phải số đo, nhưng cũng phải có trong câu trích

_DON_VI = re.compile(r"\s*(" + "|".join(sorted(map(re.escape, DON_VI), key=len, reverse=True)) + r")(?![\w/])")
_TU = re.compile(
    r"(?P<ma>(?<![^\W_])[^\W\d_][^\W_]*(?:-[^\W_]+)*)"
    r"|(?P<ngay>\d{1,4}[/-]\d{1,2}[/-]\d{1,4}(?!\d))"
    r"|(?P<so>\d{1,3}(?: \d{3})+(?!\d)|\d+(?:[.,]\d+)*)")
_KHOANG = re.compile(r"\s*(?:-|–|đến|tới|hoặc|hay)\s*")


def chuan_hoa(text: str) -> str:
    """Unicode NFC và khoảng trắng. KHÔNG dùng NFKC: nó biến "10²" thành "102"."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def _gia_tri(chu: str) -> Decimal | str:
    """Phẩy là thập phân; dấu chấm trước đúng ba chữ số là hàng nghìn. Chuỗi lạ như "1.2.3" giữ nguyên dạng chữ."""
    chu = chu.replace(" ", "")
    if re.fullmatch(r"[1-9]\d{0,2}(?:\.\d{3})+(?:,\d+)?", chu):
        chu = chu.replace(".", "")
    return Decimal(chu.replace(",", ".")) if re.fullmatch(r"\d+(?:[.,]\d+)?", chu) else chu


def doc_so(text: str) -> list[tuple[Decimal | str, str]]:
    """[(giá trị, đơn vị)]. Đơn vị "" là không nhận ra: khi đó số chỉ khớp với một số cũng không có đơn vị.

    "12–18 tháng": số trước mượn đơn vị của số sau. "6 và 12 tháng" thì không, vì "ở trạm 3 và 12 tháng" cũng viết vậy.
    """
    text = chuan_hoa(text)
    ra: list[tuple[Decimal | str, str]] = []
    cuoi_truoc = None   # vị trí ngay sau con số trước, nếu nó chưa có đơn vị
    for m in _TU.finditer(text):
        if m["ma"]:
            if any(c.isdigit() for c in m["ma"]):
                ra.append((m["ma"], MA))
            continue
        if m["ngay"]:
            ra.append((m["ngay"], "ngày tháng"))
            continue
        gia_tri = _gia_tri(m["so"])
        if isinstance(gia_tri, Decimal) and re.search(r"(?<![^\W_])(?<!\d )(?<![\d%])[-−–]$", text[:m.start()]):
            gia_tri = -gia_tri
        dv = _DON_VI.match(text, m.end())
        if dv:
            don_vi, het = DON_VI[dv[1]], dv.end()
        else:   # đơn vị ghép lạ ("cm/giờ") hoặc chữ dính liền số: giữ nguyên để so
            la = re.match(r"\s*([^\s\d.,;:()]*/[^\s.,;:()]+)|([^\W_]+)", text[m.end():])
            don_vi, het = (la[1] or la[2]) if la else "", m.end()
        if cuoi_truoc is not None and don_vi and _KHOANG.fullmatch(text, cuoi_truoc, m.start()):
            ra[-1] = (ra[-1][0], don_vi)
        ra.append((gia_tri, don_vi))
        cuoi_truoc = None if don_vi else het
    return ra


def viet(so: tuple[Decimal | str, str]) -> str:
    gia_tri, don_vi = so
    if don_vi in (MA, "ngày tháng"):
        return str(gia_tri)
    return f"{str(gia_tri).replace('.', ',')} {don_vi}".strip()
