"""Module 14, bài 1 — mỗi loại lỗi một quyết định.

  - Không phải 429 nào cũng giống nhau: error_code cho biết đã hết trần chi tiêu hay chỉ đi quá nhanh.
  - HTTP 200 vẫn có thể không dùng được: đọc stop_reason.
  - Script luôn dùng mock, vì API thật không gây lỗi theo ý muốn.

Chạy:  CLAUDE_MOCK=1 uv run python modules/14-production/python/01_phan_loai_loi.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tro_ly_ptn import CAU_HOI, XIN_LOI, client_kich_ban, ma_loi, tham_so  # noqa: E402

import anthropic  # noqa: E402

from claude_vi import text_of  # noqa: E402

THU_LAI, CHO_NGUOI, SUA_REQUEST, BO = "thu_lai", "cho_nguoi", "sua_request", "bo"
HET_TRAN = {"enforced_spend_limit_reached", "contract_spend_limit_reached"}  # 429, nhưng chờ vài giây là vô ích
THEO_MA = {400: SUA_REQUEST, 401: CHO_NGUOI, 402: CHO_NGUOI, 403: CHO_NGUOI, 404: SUA_REQUEST, 413: SUA_REQUEST,
           429: THU_LAI, 500: THU_LAI, 504: THU_LAI, 529: THU_LAI}

KICH_BAN = [
    529, 500, 504, "timeout", "connection", 429,
    {"status": 429, "error_code": "ramp_limit_exceeded", "retry_after": 20},
    {"status": 429, "error_code": "enforced_spend_limit_reached"},
    400, 401, 402, 403, 404, 413,
]


def phan_loai(loi: Exception) -> str:
    """Bản ngắn để xem ý chính. Bài tập 1 viết bản đầy đủ: giới hạn số lần, lỗi giữa stream, mã lạ."""
    if isinstance(loi, anthropic.APIConnectionError):  # gồm cả APITimeoutError: không có response nào
        return THU_LAI
    if ma_loi(loi) in HET_TRAN:                        # xét mã chi tiết TRƯỚC mã HTTP
        return CHO_NGUOI
    return THEO_MA.get(getattr(loi, "status_code", None), BO)


def dung_duoc(msg) -> bool:
    """HTTP 200 chưa phải là có câu trả lời. Liệt kê cái dùng được; mọi stop_reason khác là không."""
    return msg.stop_reason in ("end_turn", "stop_sequence")


def hoi_tro_ly(client, cau_hoi: str) -> tuple[str, str]:
    """(câu cho người dùng, ghi chú cho người vận hành). Người dùng không bao giờ thấy lỗi thô."""
    try:
        msg = client.create(**tham_so(cau_hoi))
    except anthropic.APIError as e:
        return XIN_LOI, f"{type(e).__name__} -> {phan_loai(e)}, request-id {getattr(e, 'request_id', None)}"
    if not dung_duoc(msg):
        nhom = msg.stop_details.category if msg.stop_details else None
        return XIN_LOI, f"200 nhưng stop_reason={msg.stop_reason}, nhóm={nhom}"
    return text_of(msg), "ok"


def main() -> None:
    print(f"1) Cùng một lời gọi, {len(KICH_BAN)} cách hỏng")
    print(f"   {'lớp của SDK 1.17.0':<24}{'HTTP':<6}{'error_code':<31}{'retry-after':<13}quyết định")
    client = client_kich_ban(errors=KICH_BAN)
    for _ in KICH_BAN:
        try:
            client.create(**tham_so(CAU_HOI))
        except anthropic.APIError as e:
            resp = getattr(e, "response", None)
            cho = resp.headers.get("retry-after", "không có") if resp is not None else "-"
            print(f"   {type(e).__name__:<24}{getattr(e, 'status_code', '-'):<6}{ma_loi(e) or '-':<31}{cho:<13}"
                  f"{phan_loai(e)}")

    print("\n2) HTTP 200 mà không dùng được: không có exception nào để bắt")
    client = client_kich_ban(tra_loi=["Thay pin trước ca đo tiếp theo.", {"refusal": "cyber"}, "Thay pin. " * 4000])
    for _ in range(3):
        tra_loi, ghi_chu = hoi_tro_ly(client, CAU_HOI)
        print(f"   {ghi_chu:<48} người dùng thấy: {tra_loi[:46]}")

    print("\n3) Người dùng thấy gì khi API lỗi")
    for loi in (529, {"status": 429, "error_code": "enforced_spend_limit_reached"}):
        tra_loi, ghi_chu = hoi_tro_ly(client_kich_ban(errors=[loi]), CAU_HOI)
        print(f"   {ghi_chu}\n      người dùng thấy: {tra_loi}")


if __name__ == "__main__":
    main()
