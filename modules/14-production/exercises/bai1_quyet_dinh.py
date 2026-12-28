"""Bài 1 — quyết định cho từng loại lỗi.

ma_loi(loi) -> str | None
    error.details.error_code trong loi.body. SDK 1.17.0 chưa có `loi.error_code`. Body có thể là None, chuỗi, hoặc
    dict thiếu trường: khi đó trả None, không ném exception.

quyet_dinh(loi, lan_da_thu=1, toi_da=3) -> "thu_lai" | "cho_nguoi" | "sua_request" | "bo"
    Xét theo thứ tự:
    1. ma_loi là enforced_spend_limit_reached, contract_spend_limit_reached hoặc authorization_check_inconclusive:
       "cho_nguoi". Chờ vài giây là vô ích, dù mã HTTP là 429 hay 503.
    2. Lỗi tạm thời: "thu_lai" khi lan_da_thu < toi_da, hết lượt thì "bo". Tạm thời là:
       - không có response (anthropic.APIConnectionError, gồm cả hết giờ);
       - response có header x-should-retry: "true". Header "false" là KHÔNG tạm thời, dù mã HTTP là gì;
       - không có header đó: HTTP 408, 409, 429 và từ 500 trở lên;
       - lỗi giữa stream: status_code là 200, nên xét loi.type. Tạm thời khi type là overloaded_error, api_error,
         timeout_error hoặc rate_limit_error.
    3. HTTP 401, 402, 403, và các mã ở mục 2 bị header "false" chặn: "cho_nguoi".
    4. HTTP 4xx còn lại: "sua_request".
    5. Mọi thứ khác, kể cả exception không phải của SDK: "bo".

Chấm:  CHAM=exercises uv run pytest modules/14-production -q
"""
from __future__ import annotations

import anthropic  # noqa: F401


def ma_loi(loi: BaseException) -> str | None:
    raise NotImplementedError("TODO: bài 1, ma_loi")


def quyet_dinh(loi: BaseException, lan_da_thu: int = 1, toi_da: int = 3) -> str:
    raise NotImplementedError("TODO: bài 1, quyet_dinh")
