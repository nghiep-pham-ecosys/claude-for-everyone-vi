"""Máy chủ và đồng hồ giả cho bài 2: SDK thật, retry thật, không gói tin nào ra mạng.

- MayChuGia đứng ở tầng HTTP (httpx2.MockTransport). Mọi thứ phía trên nó là code thật của SDK `anthropic`.
- DongHoGia thay time.sleep trong lúc chạy: thời gian trôi trên đồng hồ giả, script không chờ thật.

File này không làm gì khi chạy trực tiếp.
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from typing import Any
from unittest import mock

from tro_ly_ptn import ClaudeVi, Settings

import anthropic
import httpx2


class DongHoGia:
    def __init__(self) -> None:
        self.t = 0.0
        self.da_cho: list[float] = []   # những lần SDK gọi time.sleep

    def now(self) -> float:
        return self.t

    def sleep(self, giay: float) -> None:
        self.da_cho.append(giay)
        self.t += giay

    @contextmanager
    def thay_dong_ho(self):
        """Trong khối `with`, mọi time.sleep của process này chỉ đẩy đồng hồ giả."""
        with mock.patch("time.sleep", self.sleep):
            yield self


class MayChuGia:
    """Trả lần lượt từng phần tử của kịch bản; hết thì lặp lại phần tử cuối.

    Phần tử: mã HTTP, hoặc dict {"status", "headers", "error_code", "mat": số giây máy chủ xử lý}, hoặc
    "dut_stream": stream đã mở (HTTP 200) rồi báo lỗi quá tải. `mat` dài hơn timeout đọc thì client hết giờ.
    """

    def __init__(self, kich_ban: list[Any], dong_ho: DongHoGia) -> None:
        self.kich_ban, self.dong_ho = kich_ban, dong_ho
        self.so_request = 0
        self.timeout_doc: list[float | None] = []   # timeout đọc của từng request, do SDK đặt

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        x = self.kich_ban[min(self.so_request, len(self.kich_ban) - 1)]
        self.so_request += 1
        gioi_han = request.extensions["timeout"]["read"]
        self.timeout_doc.append(gioi_han)
        rid = {"request-id": f"req_gia_{self.so_request:03d}"}
        if x == "dut_stream":
            return httpx2.Response(200, content=_sse_dut(), headers={**rid, "content-type": "text/event-stream"})
        x = {"status": x} if isinstance(x, int) else x
        mat = x.get("mat", 0)
        if gioi_han is not None and mat > gioi_han:
            self.dong_ho.t += gioi_han
            raise httpx2.ReadTimeout("hết giờ (giả)", request=request)
        self.dong_ho.t += mat
        headers = {**rid, **x.get("headers", {})}
        if x["status"] == 200:
            return httpx2.Response(200, json=_message("Thay pin trước ca đo tiếp theo."), headers=headers)
        error: dict[str, Any] = {"type": "api_error", "message": f"lỗi giả {x['status']}"}
        if "error_code" in x:
            error["details"] = {"error_code": x["error_code"]}
        return httpx2.Response(x["status"], json={"type": "error", "error": error}, headers=headers)


def _message(text: str) -> dict[str, Any]:
    return {"id": "msg_gia", "type": "message", "role": "assistant", "model": Settings.from_env().model,
            "content": [{"type": "text", "text": text}] if text else [], "stop_reason": "end_turn" if text else None,
            "stop_sequence": None, "usage": {"input_tokens": 200, "output_tokens": 12}}


def _sse_dut() -> bytes:
    su_kien = [
        ("message_start", {"message": _message("")}),
        ("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}),
        ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": "Thay pin tr"}}),
        ("error", {"error": {"type": "overloaded_error", "message": "Overloaded"}}),
    ]
    return "".join(f"event: {ten}\ndata: {json.dumps({'type': ten, **d})}\n\n" for ten, d in su_kien).encode()


def tao_client_gia(kich_ban: list[Any], dong_ho: DongHoGia, **tuy_chon: Any) -> tuple[ClaudeVi, MayChuGia]:
    """ClaudeVi bọc SDK thật; tuy_chon là tham số của Anthropic(): max_retries, timeout, middleware."""
    may_chu = MayChuGia(kich_ban, dong_ho)
    s = Settings.from_env()
    sdk = anthropic.Anthropic(api_key="khong-phai-khoa",
                              http_client=httpx2.Client(transport=httpx2.MockTransport(may_chu)), **tuy_chon)
    return ClaudeVi(Settings(model=s.model, max_tokens=s.max_tokens, mock=False, record=False), client=sdk), may_chu
