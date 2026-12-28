"""Bài 1 — đọc response tìm web: truy vấn, kết quả, lỗi, trích dẫn.

doc_ket_qua_web(*msgs) -> dict      msgs: các Message của MỘT lượt, theo thứ tự (nhiều hơn một khi có pause_turn)

{
  "lan_tim": [{"truy_van": str | None, "trang_thai": ..., "ma_loi": str | None,
               "ket_qua": [{"url", "title", "page_age"}]}],
  "cac_y": [{"y": str, "trich_dan": [{"nguon": <url>, "title": ..., "cau_trich": <cited_text>}]}],
  "tinh_phi": int,
  "xong": bool,
}

lan_tim: một phần tử cho mỗi lần tìm, theo thứ tự. Lời gọi là block "server_tool_use" có name "web_search", truy vấn ở
input["query"]. Kết quả là block "web_search_tool_result". Ghép hai block bằng tool_use_id, KHÔNG theo vị trí: sau
pause_turn, kết quả có thể nằm ở response sau. trang_thai:
    "co"        content là danh sách có phần tử
    "khong_co"  content là danh sách rỗng: đã tìm, không có gì
    "loi"       content là MỘT object lỗi; ma_loi = error_code
    "dang_cho"  chưa thấy block kết quả
Có kết quả mà không thấy lời gọi: vẫn ghi, truy_van là None.

cac_y: mỗi block text một phần tử, y đã bỏ khoảng trắng hai đầu. Block không có trích dẫn vẫn được giữ, với
trich_dan = []. Chỉ bỏ block không có chữ hay số nào ("\\n", "- "). Chỉ lấy citation type "web_search_result_location".

tinh_phi: tổng usage.server_tool_use.web_search_requests (server_tool_use có thể là None).
xong: response CUỐI có stop_reason "end_turn". Không có response nào: False.

Chấm:  CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/15-nghien-cuu -q
"""
from __future__ import annotations

from typing import Any

from anthropic.types import Message


def doc_ket_qua_web(*msgs: Message) -> dict[str, Any]:
    raise NotImplementedError("TODO: bài 1")
