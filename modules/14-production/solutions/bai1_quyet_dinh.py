"""Bài 1 — quyết định cho từng loại lỗi. (LỜI GIẢI)"""
from __future__ import annotations

import anthropic

THU_LAI, CHO_NGUOI, SUA_REQUEST, BO = "thu_lai", "cho_nguoi", "sua_request", "bo"

MA_CHO_NGUOI = {"enforced_spend_limit_reached", "contract_spend_limit_reached", "authorization_check_inconclusive"}
LOAI_TAM_THOI = {"overloaded_error", "api_error", "timeout_error", "rate_limit_error"}


def ma_loi(loi: BaseException) -> str | None:
    x = getattr(loi, "body", None)
    for khoa in ("error", "details", "error_code"):
        x = x.get(khoa) if isinstance(x, dict) else None
    return x if isinstance(x, str) else None


def _tam_thoi(loi: BaseException) -> bool:
    if isinstance(loi, anthropic.APIConnectionError):
        return True
    if not isinstance(loi, anthropic.APIStatusError):
        return False
    header = loi.response.headers.get("x-should-retry")
    if header in ("true", "false"):
        return header == "true"
    if loi.status_code < 400:
        return loi.type in LOAI_TAM_THOI
    return loi.status_code in (408, 409, 429) or loi.status_code >= 500


def quyet_dinh(loi: BaseException, lan_da_thu: int = 1, toi_da: int = 3) -> str:
    if ma_loi(loi) in MA_CHO_NGUOI:
        return CHO_NGUOI
    if _tam_thoi(loi):
        return THU_LAI if lan_da_thu < toi_da else BO
    ma_http = getattr(loi, "status_code", 0)
    if ma_http in (401, 402, 403, 408, 409, 429) or ma_http >= 500:
        return CHO_NGUOI
    return SUA_REQUEST if 400 <= ma_http < 500 else BO
