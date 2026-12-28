"""Bài 1 — đọc response tìm web: truy vấn, kết quả, lỗi, trích dẫn. (LỜI GIẢI)"""
from __future__ import annotations

from typing import Any

from anthropic.types import Message


def doc_ket_qua_web(*msgs: Message) -> dict[str, Any]:
    lan_tim: dict[str, dict[str, Any]] = {}
    cac_y: list[dict[str, Any]] = []
    tinh_phi = 0
    for msg in msgs:
        if msg.usage.server_tool_use:
            tinh_phi += msg.usage.server_tool_use.web_search_requests
        for b in msg.content:
            if b.type == "server_tool_use" and b.name == "web_search":
                lan_tim[b.id] = {"truy_van": b.input.get("query"), "trang_thai": "dang_cho", "ma_loi": None,
                                 "ket_qua": []}
            elif b.type == "web_search_tool_result":
                # Ghép bằng tool_use_id: sau pause_turn, kết quả có thể về ở response sau
                lan = lan_tim.setdefault(b.tool_use_id, {"truy_van": None, "trang_thai": "dang_cho", "ma_loi": None,
                                                         "ket_qua": []})
                if not isinstance(b.content, list):
                    lan.update(trang_thai="loi", ma_loi=b.content.error_code)
                else:
                    lan["ket_qua"] = [{"url": r.url, "title": r.title, "page_age": r.page_age} for r in b.content]
                    lan["trang_thai"] = "co" if b.content else "khong_co"
            elif b.type == "text" and any(x.isalnum() for x in b.text):
                cac_y.append({"y": b.text.strip(), "trich_dan": [
                    {"nguon": c.url, "title": c.title, "cau_trich": c.cited_text}
                    for c in b.citations or [] if c.type == "web_search_result_location"]})
    return {"lan_tim": list(lan_tim.values()), "cac_y": cac_y, "tinh_phi": tinh_phi,
            "xong": bool(msgs) and msgs[-1].stop_reason == "end_turn"}
