"""Bài 1 — chấm một con số có đơn vị trong câu trả lời tiếng Việt.

cham_so(tra_loi: str, dap_an: dict) -> bool        dap_an: {"so": 30, "don_vi": "cm"}
    1. Tìm mọi con số trong tra_loi:
       - Phẩy là dấu thập phân: "0,3" là 0.3. Chấm theo sau bởi đúng ba chữ số là hàng nghìn: "1.500" là 1500.
         Chấm khác mẫu đó là thập phân: "0.3" là 0.3.
       - Dấu "-" dính ngay trước số, và không đứng sau chữ hay số, là dấu âm: "-2 °C" là âm 2.
       - Số dính vào chữ hoặc nằm trong mã thì bỏ qua: "SX03", "E-31", "MD-300".
    2. Đơn vị đứng ngay sau số (có hoặc không có khoảng trắng), là một khoá của DON_VI, không phân biệt hoa thường.
       "30 mẫu" không phải 30 mét; "30 cm/giờ" không phải 30 cm.
    3. Số không có đơn vị mà nối với số đứng sau bằng "-", "–", ",", "đến", "tới", "hoặc", "hay" thì mượn đơn vị của
       số sau: "20, 30 hoặc 40 cm" là ba độ dài.
    4. Đổi mọi số về đơn vị gốc bằng DON_VI. Trả True khi có ÍT NHẤT MỘT số cùng chiều đo với đáp án, và MỌI số cùng
       chiều đo đều bằng đáp án (so số thực bằng math.isclose). Số khác chiều đo và số không có đơn vị thì bỏ qua.

    Vì sao "mọi số": câu "20, 30 hoặc 40 cm" có chứa đáp án đúng, nhưng đó là đoán.

Gợi ý: unicodedata.normalize("NFC", ...) trước khi so chữ có dấu. Làm xong thì so với python/cham_code.py, bản đọc được
cả khoảng "2–6 °C" và nhiều đơn vị hơn.

Chấm:  CHAM=exercises uv run pytest modules/13-evals -q
"""
from __future__ import annotations

# Tên đơn vị (chữ thường) -> (chiều đo, hệ số về đơn vị gốc)
DON_VI = {
    "mm": ("dài", 0.001), "cm": ("dài", 0.01), "m": ("dài", 1),
    "phút": ("thời gian", 60), "giờ": ("thời gian", 3600), "ngày": ("thời gian", 86400),
    "°c": ("nhiệt độ", 1), "kg": ("khối lượng", 1000), "g": ("khối lượng", 1),
}


def cham_so(tra_loi: str, dap_an: dict) -> bool:
    raise NotImplementedError("TODO: bài 1")
