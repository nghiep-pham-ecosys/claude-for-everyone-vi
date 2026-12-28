"""Bài 3 — một dòng log không chứa nội dung. (LỜI GIẢI)"""
from __future__ import annotations

import json
import math
import re
from datetime import datetime, timezone
from typing import Any

from claude_vi import estimate_cost_usd

MAU_KHOA = re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}")
MA = re.compile(r"[A-Za-z0-9_.-]{1,80}")


def ma(x: Any) -> str | None:
    """CHO SẴN. Giữ x nếu nó trông như một mã và không giống khoá; câu văn, None, số thì trả None."""
    return x if isinstance(x, str) and MA.fullmatch(x) and not MAU_KHOA.search(x) else None


def dong_log(*, luc: datetime, viec: str, phien_ban_prompt: str, giay: float, lan_thu: int | None = None,
             msg: Any = None, loi: Any = None) -> str:
    ra: dict[str, Any] = {
        "luc": luc.astimezone(timezone.utc).isoformat(), "viec": ma(viec), "phien_ban_prompt": ma(phien_ban_prompt),
        "ms": round(giay * 1000), "lan_thu": lan_thu,
        "model": None, "vao": None, "ra": None, "usd": None, "stop_reason": None,
        "loi": None, "http": None, "error_code": None, "request_id": None,
    }
    if msg is not None:
        usd = estimate_cost_usd(msg)
        ra |= {"model": ma(msg.model), "vao": msg.usage.input_tokens, "ra": msg.usage.output_tokens,
               "usd": usd if math.isfinite(usd) else None, "stop_reason": ma(msg.stop_reason),
               "request_id": ma(getattr(msg, "_request_id", None))}
    if loi is not None:
        x = getattr(loi, "body", None)
        for khoa in ("error", "details", "error_code"):
            x = x.get(khoa) if isinstance(x, dict) else None
        ra |= {"loi": type(loi).__name__, "http": getattr(loi, "status_code", None), "error_code": ma(x),
               "request_id": ma(getattr(loi, "request_id", None))}
    return json.dumps(ra, ensure_ascii=False)
