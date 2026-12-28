"""Bài 3 — bốn quyết định của vòng lặp nghiên cứu: tiền, pause_turn, lúc dừng, và "không có gì mới".

Phần nối đã cho sẵn ở python/vong_lap.py. Bạn viết bốn quyết định của vòng lặp.

duoc_goi(usd, uoc_tinh, de_danh, tran_usd) -> bool
    True khi gọi tiếp thì chắc chắn không vượt trần: đã tiêu + ước tính tối đa của lời gọi sắp gửi + tiền để dành cho
    câu trả lời cuối, không quá tran_usd (bằng đúng trần vẫn được). uoc_tinh đã gồm phí tìm web. Hỏi TRƯỚC khi gọi.

hoi_tron_luot(goi, yeu_cau, msgs, toi_da_tam_dung) -> None
    goi(yeu_cau) gửi một request và trả Message. yeu_cau: dict có "system", "messages", "tools".
    1. Gọi, rồi msgs.append(msg) NGAY: goi có thể ném lỗi ở lần sau, và truy vấn đã chạy vẫn phải nằm trong sổ.
    2. stop_reason khác "pause_turn": xong.
    3. "pause_turn": gửi tiếp cùng system, cùng tools; messages cũ cộng thêm một lượt assistant có content là
       NGUYÊN msg.content. Giữ mọi response tạm dừng trước đó, đúng thứ tự. Không thêm lượt user. Không sửa yeu_cau gốc.
    4. Gọi tiếp tối đa toi_da_tam_dung lần (tổng cộng toi_da_tam_dung + 1 lời gọi), rồi thôi dù vẫn còn pause_turn.

ly_do_dung(con_thieu, khong_moi, so_luot, toi_da_luot) -> str | None
    con_thieu: các câu hỏi con chưa đủ nguồn. Xét theo đúng thứ tự:
    "du_bang_chung"     không còn câu nào thiếu
    "khong_co_gi_moi"   từ hai lượt liền trở lên không có gì mới
    "het_luot"          đã chạy đủ toi_da_luot lượt
    None                chạy tiếp

dem_khong_moi(khong_moi, moi, loi) -> int
    Số lượt liền không có gì mới, sau lượt vừa xong. Có bằng chứng mới: về 0. Không có gì mới: cộng 1.
    Không có gì mới nhưng lượt đó có lỗi: giữ nguyên, vì "tìm bị lỗi" không phải là "đã tìm và không có".

Chấm:  CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/15-nghien-cuu -q
"""
from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from vong_lap import Luat, chay  # noqa: E402


def duoc_goi(usd: float, uoc_tinh: float, de_danh: float, tran_usd: float) -> bool:
    raise NotImplementedError("TODO: bài 3")


def hoi_tron_luot(goi: Callable[[dict[str, Any]], Any], yeu_cau: dict[str, Any], msgs: list[Any],
                  toi_da_tam_dung: int) -> None:
    raise NotImplementedError("TODO: bài 3")


def ly_do_dung(con_thieu: list[str], khong_moi: int, so_luot: int, toi_da_luot: int) -> str | None:
    raise NotImplementedError("TODO: bài 3")


def dem_khong_moi(khong_moi: int, moi: bool, loi: bool) -> int:
    raise NotImplementedError("TODO: bài 3")


def chay_nghien_cuu(client: Any, cau_hoi: str, ke_hoach: list[str], tra_kho: Callable[[str], list[dict[str, Any]]],
                    **tham_so: Any) -> dict[str, Any]:
    """Cho sẵn. tham_so: mien (bắt buộc), toi_da_luot, tran_usd, toi_da_tam_dung, da_tieu."""
    return chay(Luat(duoc_goi, hoi_tron_luot, ly_do_dung, dem_khong_moi), client, cau_hoi, ke_hoach, tra_kho, **tham_so)
