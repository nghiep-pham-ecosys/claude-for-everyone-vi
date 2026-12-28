"""Bài 3 — bốn quyết định của vòng lặp nghiên cứu. (LỜI GIẢI)"""
from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from vong_lap import Luat, chay  # noqa: E402


def duoc_goi(usd: float, uoc_tinh: float, de_danh: float, tran_usd: float) -> bool:
    return usd + uoc_tinh + de_danh <= tran_usd


def hoi_tron_luot(goi: Callable[[dict[str, Any]], Any], yeu_cau: dict[str, Any], msgs: list[Any],
                  toi_da_tam_dung: int) -> None:
    for _ in range(toi_da_tam_dung + 1):
        msg = goi(yeu_cau)
        msgs.append(msg)
        if msg.stop_reason != "pause_turn":
            return
        yeu_cau = {**yeu_cau, "messages": [*yeu_cau["messages"], {"role": "assistant", "content": msg.content}]}


def ly_do_dung(con_thieu: list[str], khong_moi: int, so_luot: int, toi_da_luot: int) -> str | None:
    if not con_thieu:
        return "du_bang_chung"
    if khong_moi >= 2:
        return "khong_co_gi_moi"
    if so_luot >= toi_da_luot:
        return "het_luot"
    return None


def dem_khong_moi(khong_moi: int, moi: bool, loi: bool) -> int:
    if moi:
        return 0
    return khong_moi if loi else khong_moi + 1


def chay_nghien_cuu(client: Any, cau_hoi: str, ke_hoach: list[str], tra_kho: Callable[[str], list[dict[str, Any]]],
                    **tham_so: Any) -> dict[str, Any]:
    """Cho sẵn. tham_so: mien (bắt buộc), toi_da_luot, tran_usd, toi_da_tam_dung, da_tieu."""
    return chay(Luat(duoc_goi, hoi_tron_luot, ly_do_dung, dem_khong_moi), client, cau_hoi, ke_hoach, tra_kho, **tham_so)
