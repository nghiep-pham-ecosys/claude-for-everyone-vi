"""Bài 3 — một dòng log đủ để tìm lỗi, không chứa nội dung.

dong_log(luc=, viec=, phien_ban_prompt=, giay=, lan_thu=None, msg=None, loi=None) -> str
    Một object JSON trên MỘT dòng, luôn có đúng các trường sau; cái nào không có thì là null:
      luc               thời điểm theo UTC, dạng ISO 8601 (astimezone rồi isoformat)
      viec, phien_ban_prompt
      ms                giay đổi ra mili giây, số nguyên
      lan_thu           số lần SDK đã gửi; null là không biết
      model, vao, ra, stop_reason     từ msg (vao, ra là usage.input_tokens, usage.output_tokens)
      usd               estimate_cost_usd(msg). Model chưa có giá thì hàm đó trả nan: ghi null
      loi               tên lớp của exception
      http, error_code  từ loi (error_code nằm trong loi.body, xem bài 1)
      request_id        msg._request_id hoặc loi.request_id; response của mock không có, khi đó là null

    Không bao giờ có trong dòng log: prompt, câu trả lời, lời nhắn của lỗi (nó có thể chép lại prompt),
    stop_details.explanation, và chuỗi giống khoá. Mọi chuỗi đi vào log đều qua ma().

Chấm:  CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/14-production -q
"""
from __future__ import annotations

import json  # noqa: F401
import math  # noqa: F401
import re
from datetime import datetime, timezone  # noqa: F401
from typing import Any

from claude_vi import estimate_cost_usd  # noqa: F401

MAU_KHOA = re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}")
MA = re.compile(r"[A-Za-z0-9_.-]{1,80}")


def ma(x: Any) -> str | None:
    """CHO SẴN. Giữ x nếu nó trông như một mã và không giống khoá; câu văn, None, số thì trả None."""
    return x if isinstance(x, str) and MA.fullmatch(x) and not MAU_KHOA.search(x) else None


def dong_log(*, luc: datetime, viec: str, phien_ban_prompt: str, giay: float, lan_thu: int | None = None,
             msg: Any = None, loi: Any = None) -> str:
    raise NotImplementedError("TODO: bài 3")
