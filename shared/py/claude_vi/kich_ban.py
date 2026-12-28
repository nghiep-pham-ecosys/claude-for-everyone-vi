"""Kịch bản viết sẵn cho mock: câu trả lời, lỗi và kết quả tìm web.

File này chỉ đọc và kiểm kịch bản (MockAnthropic(tra_loi=..., errors=..., web=...)); mock.py dựng response từ đó.
Kịch bản viết sai báo MockScriptError ngay lúc tạo client, không đợi tới lời gọi thứ n.
"""
from __future__ import annotations

import re
from typing import Any, get_args
from urllib.parse import urlsplit

from anthropic.types import RefusalStopDetails, WebSearchToolResultErrorCode

# status -> error.type. Nguồn: https://platform.claude.com/docs/en/api/errors#http-errors (kiểm 2026-12-28).
# 500 cũng có thể mang timeout_error; mock chỉ phát cặp chính mà trang đó liệt kê.
ERROR_TYPES = {
    400: "invalid_request_error", 401: "authentication_error", 402: "billing_error", 403: "permission_error",
    404: "not_found_error", 409: "conflict_error", 413: "request_too_large", 429: "rate_limit_error",
    500: "api_error", 504: "timeout_error", 529: "overloaded_error",
}
# Chạm trần chi tiêu tháng của tier: 429 có error_code này và KHÔNG BAO GIỜ có retry-after.
# Nguồn: https://platform.claude.com/docs/en/api/rate-limits#reaching-your-spend-cap (kiểm 2026-12-28)
SPEND_CAP = "enforced_spend_limit_reached"
NO_RESPONSE = ("timeout", "connection")  # lỗi không có response: APITimeoutError, APIConnectionError

# Lấy từ type của SDK để không lệch với bản đang cài. Docs (Refusal categories, kiểm 2026-12-28) còn có
# "cryptanalysis"; SDK 1.17.0 chưa khai báo nhóm này nên mock chưa phát được.
REFUSAL_CATEGORIES = tuple(
    v for a in get_args(RefusalStopDetails.model_fields["category"].annotation) for v in get_args(a))
# Trùng danh sách ở https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool#errors
# (kiểm 2026-12-28)
WEB_ERROR_CODES = get_args(WebSearchToolResultErrorCode)


class MockScriptError(RuntimeError):
    """Kịch bản của mock sai, hoặc đã hết. Đây là lỗi của bài test hay script, KHÔNG phải lỗi API.

    Không kế thừa AnthropicError hay ValueError, để code xử lý lỗi API không vô tình nuốt mất.
    """


def _chi_co(item: dict[str, Any], cho_phep: tuple[str, ...], ten: str) -> None:
    la = sorted(set(item) - set(cho_phep))
    if la:
        raise MockScriptError(f"{ten}: không hiểu khoá {', '.join(map(str, la))}. Dùng: {', '.join(cho_phep)}.")


def _danh_sach(x: Any, ten: str) -> list[Any]:
    if isinstance(x, (str, dict)):
        raise MockScriptError(f"{ten} phải là danh sách, ví dụ {ten}=[...].")
    return list(x)


def doc_errors(errors: Any) -> list[str | dict[str, Any]]:
    """Mỗi phần tử: mã HTTP, "timeout", "connection", hoặc dict {"status", "error_code", "retry_after", "message"}."""
    out: list[str | dict[str, Any]] = []
    for i, e in enumerate(_danh_sach(errors or [], "errors")):
        ten = f"errors[{i}]"
        if e in NO_RESPONSE:
            out.append(e)
            continue
        d = dict(e) if isinstance(e, dict) else {"status": e}
        _chi_co(d, ("status", "error_code", "retry_after", "message"), ten)
        if d.get("status") not in ERROR_TYPES:
            raise MockScriptError(f"{ten}: mock không có lỗi {d.get('status')!r}. Dùng một mã trong "
                                  f"{', '.join(map(str, ERROR_TYPES))}, hoặc \"timeout\", \"connection\".")
        if d.get("error_code") == SPEND_CAP and (d["status"] != 429 or d.get("retry_after") is not None):
            raise MockScriptError(f"{ten}: API trả {SPEND_CAP} với mã 429 và không có retry-after.")
        out.append(d)
    return out


def doc_tra_loi(tra_loi: Any) -> list[str | dict[str, Any] | None] | None:
    """Mỗi phần tử: chuỗi, None (mock tự trả lời như khi không có kịch bản), hoặc dict {"refusal": nhóm hay None}."""
    if tra_loi is None:
        return None
    out = _danh_sach(tra_loi, "tra_loi")
    for i, item in enumerate(out):
        ten = f"tra_loi[{i}]"
        if item is None or isinstance(item, str):
            continue
        if not isinstance(item, dict) or "refusal" not in item:
            raise MockScriptError(f'{ten}: cần chuỗi, None hoặc {{"refusal": ...}}. JSON thì viết thành chuỗi '
                                  "bằng json.dumps.")
        _chi_co(item, ("refusal", "explanation", "text"), ten)
        if item["refusal"] is not None and item["refusal"] not in REFUSAL_CATEGORIES:
            raise MockScriptError(f"{ten}: nhóm refusal phải là None hoặc một trong {', '.join(REFUSAL_CATEGORIES)}.")
        if item["refusal"] is None and item.get("explanation"):
            # docs reference/responses (kiểm 2026-12-28): không rõ nhóm thì category và explanation cùng null
            raise MockScriptError(f"{ten}: refusal không rõ nhóm (None) thì API không gửi explanation.")
    return out


def _doc_lan_tim(x: Any, ten: str) -> dict[str, Any]:
    """Một lần tìm -> {"query": str | None, "ket_qua": [...]} hoặc {"query": ..., "loi": mã lỗi}."""
    if isinstance(x, str):
        x = {"loi": x}
    elif isinstance(x, (list, tuple)):
        x = {"ket_qua": x}
    if not isinstance(x, dict) or ("loi" in x) == ("ket_qua" in x):
        raise MockScriptError(f'{ten}: một lần tìm là danh sách kết quả, mã lỗi, hoặc dict có đúng một trong '
                              '"ket_qua" và "loi".')
    _chi_co(x, ("query", "ket_qua", "loi"), ten)
    if "loi" in x:
        if x["loi"] not in WEB_ERROR_CODES:
            raise MockScriptError(f"{ten}: mã lỗi tìm web phải là một trong {', '.join(WEB_ERROR_CODES)}.")
        return {"query": x.get("query"), "loi": x["loi"]}
    ket_qua = []
    for j, r in enumerate(_danh_sach(x["ket_qua"], f"{ten}.ket_qua")):
        if not isinstance(r, dict) or not all(isinstance(r.get(k), str) and r[k] for k in ("url", "title", "text")):
            raise MockScriptError(f'{ten}, kết quả {j}: cần "url", "title" và "text" (nội dung trang, để trích).')
        _chi_co(r, ("url", "title", "text", "page_age"), f"{ten}, kết quả {j}")
        ket_qua.append(dict(r))
    return {"query": x.get("query"), "ket_qua": ket_qua}


def doc_web(web: Any) -> list[dict[str, Any]] | None:
    """Mỗi phần tử là một RESPONSE: {"tim": [lần tìm, ...], "tam_dung": False | True | "cho"}.

    Viết tắt: một lần tìm đứng riêng (danh sách kết quả, [] là không có kết quả, mã lỗi) là response tìm một lần.
    """
    if web is None:
        return None
    out = []
    for i, x in enumerate(_danh_sach(web, "web")):
        ten = f"web[{i}]"
        if not (isinstance(x, dict) and "tim" in x):
            x = {"tim": [x]}
        _chi_co(x, ("tim", "tam_dung"), ten)
        tim = [_doc_lan_tim(t, f"{ten}.tim[{j}]") for j, t in enumerate(_danh_sach(x["tim"], f"{ten}.tim"))]
        tam_dung = x.get("tam_dung", False)
        if tam_dung not in (False, True, "cho"):
            raise MockScriptError(f'{ten}: tam_dung là True (dừng sau khi tìm xong) hoặc "cho" (lần tìm cuối '
                                  "chưa chạy).")
        if tam_dung and not tim:
            raise MockScriptError(f"{ten}: response tạm dừng cần ít nhất một lần tìm.")
        out.append({"tim": tim, "tam_dung": tam_dung})
    return out


def hop_mien(url: str, muc: str) -> bool:
    """url có thuộc mục `muc` của allowed_domains / blocked_domains không.

    Luật ở https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools#domain-filtering
    (kiểm 2026-12-28): gồm cả tên miền con; đường dẫn khớp phần đầu, "*" chỉ dùng trong đường dẫn.
    """
    phan = urlsplit(url)
    host = (phan.hostname or "").lower()
    mien, _, duong = muc.partition("/")
    mien = mien.lower()
    if host != mien and not host.endswith("." + mien):
        return False
    return not duong or re.match(re.escape("/" + duong).replace(r"\*", ".*"), phan.path) is not None


_KIEU = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "array": list, "object": dict,
         "null": type(None)}


def lech_schema(x: Any, schema: Any, root: Any = None, path: str = "$") -> list[str]:
    """Chỗ JSON viết sẵn không khớp schema. Structured outputs không trả JSON lệch schema (trừ refusal, max_tokens),
    nên mock cũng không được. Chỉ kiểm các từ khoá bài học dùng (type, enum, const, required...), không phải bộ kiểm
    JSON Schema đầy đủ: format, pattern, minItems không được kiểm."""
    root = root if root is not None else schema
    if not isinstance(schema, dict):
        return []
    if schema.get("$ref") == "#":
        return lech_schema(x, root, root, path)
    if "$ref" in schema:
        defs = root.get("$defs") or root.get("definitions") or {}
        return lech_schema(x, defs[schema["$ref"].split("/")[-1]], root, path)
    if "const" in schema and x != schema["const"]:
        return [f"{path}: phải là {schema['const']!r}"]
    if "enum" in schema and x not in schema["enum"]:
        return [f"{path}: {x!r} không có trong enum {schema['enum']}"]
    if "anyOf" in schema and all(lech_schema(x, s, root, path) for s in schema["anyOf"]):
        return [f"{path}: không khớp nhánh nào của anyOf"]
    loi = [e for s in schema.get("allOf") or [] for e in lech_schema(x, s, root, path)]
    kieu = schema.get("type")
    kieu = [kieu] if isinstance(kieu, str) else kieu or []
    if kieu and not any(isinstance(x, _KIEU[k]) and (k == "boolean" or not isinstance(x, bool)) for k in kieu):
        return [*loi, f"{path}: cần kiểu {'/'.join(kieu)}, đang là {type(x).__name__}"]
    if isinstance(x, dict):
        props = schema.get("properties") or {}
        loi += [f"{path}: thiếu '{k}'" for k in schema.get("required") or [] if k not in x]
        for k, v in x.items():
            if k in props:
                loi += lech_schema(v, props[k], root, f"{path}.{k}")
            elif schema.get("additionalProperties") is False:
                loi.append(f"{path}: thừa '{k}'")
    if isinstance(x, list) and "items" in schema:
        loi += [e for i, v in enumerate(x) for e in lech_schema(v, schema["items"], root, f"{path}[{i}]")]
    return loi
