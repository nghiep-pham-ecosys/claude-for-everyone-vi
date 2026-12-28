"""Module 14, bài 4 — log vận hành: đủ để tìm lỗi, không giữ nội dung.

  - Dòng log chỉ có những trường được liệt kê. Prompt, câu trả lời và lời nhắn của lỗi không có đường vào.
  - Che theo mẫu là lớp phụ: script cho thấy nó sót.

Chạy:  CLAUDE_MOCK=1 uv run python modules/14-production/python/04_nhat_ky.py
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import tempfile
import time
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gia_lap import DongHoGia, tao_client_gia  # noqa: E402
from tro_ly_ptn import CAU_HOI, MAU_KHOA, SYSTEM, XIN_LOI, client_kich_ban, ma_loi, tao_client, tham_so  # noqa: E402

import anthropic  # noqa: E402

from claude_vi import estimate_cost_usd, text_of  # noqa: E402

MA = re.compile(r"[A-Za-z0-9_.-]{1,80}")


def ma(x: Any) -> str | None:
    """Giữ x nếu nó trông như một mã (không dấu cách, không phải khoá); không thì None. Câu văn không lọt qua đây."""
    return x if isinstance(x, str) and MA.fullmatch(x) and not MAU_KHOA.search(x) else None


def phien_ban(prompt: str) -> str:
    """Mã của MẪU prompt, chưa điền dữ liệu người dùng. Đừng băm câu hỏi: câu ngắn thì đoán ngược lại được."""
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12]


class DemLanThu:
    """Middleware đếm số lần SDK đã gửi request của lời gọi gần nhất. Dùng một bộ đếm cho mỗi luồng."""

    so: int | None = None

    def __call__(self, request, call_next):
        self.so = request.retries_taken + 1
        return call_next(request)


def dong_log(*, luc: datetime, viec: str, mau_prompt: str, giay: float, lan_thu: int | None = None,
             msg: Any = None, loi: Any = None) -> str:
    """Một dòng JSON. Dựng từ danh sách trường cho phép, không dựng bằng cách xoá bớt từ request."""
    u = msg.usage if msg is not None else None
    usd = estimate_cost_usd(msg) if msg is not None else None
    chi_tiet = msg.stop_details if msg is not None else None
    return json.dumps({
        "luc": luc.astimezone(timezone.utc).isoformat(timespec="milliseconds"),
        "viec": ma(viec),
        "prompt": phien_ban(mau_prompt),
        "model": ma(msg.model) if msg is not None else None,
        "vao": u.input_tokens if u else None,
        "doc_cache": u.cache_read_input_tokens if u else None,
        "ghi_cache": u.cache_creation_input_tokens if u else None,
        "ra": u.output_tokens if u else None,
        "usd": round(usd, 9) if usd is not None and math.isfinite(usd) else None,   # nan: model chưa có giá
        "stop_reason": ma(msg.stop_reason) if msg is not None else None,
        "nhom_tu_choi": ma(chi_tiet.category) if chi_tiet else None,        # không ghi explanation: đó là câu văn
        "loi": type(loi).__name__ if loi is not None else None,
        "http": getattr(loi, "status_code", None),
        "error_code": ma(ma_loi(loi)) if loi is not None else None,
        "request_id": ma(getattr(msg, "_request_id", None) if msg is not None else getattr(loi, "request_id", None)),
        "lan_thu": lan_thu,                      # null là không biết, khác với 1
        "ms": round(giay * 1000),
    }, ensure_ascii=False)


def hoi_tro_ly(client, cau_hoi: str, ghi: Callable[[str], Any], now: Callable[[], float] = time.monotonic,
               luc: Callable[[], datetime] = lambda: datetime.now(timezone.utc), dem: DemLanThu | None = None) -> str:
    chung, bat_dau = {"luc": luc(), "viec": "hoi_so_tay", "mau_prompt": SYSTEM}, now()
    try:
        msg = client.create(**tham_so(cau_hoi))
    except Exception as e:                      # ghi rồi mới xử lý, để lỗi lạ cũng có một dòng
        ghi(dong_log(**chung, giay=now() - bat_dau, lan_thu=dem and dem.so, loi=e))
        if not isinstance(e, anthropic.APIError):
            raise
        return XIN_LOI
    ghi(dong_log(**chung, giay=now() - bat_dau, lan_thu=dem and dem.so, msg=msg))
    return text_of(msg) if msg.stop_reason == "end_turn" else XIN_LOI


def che(text: str) -> str:
    """Lớp phụ: thay khoá, e-mail, số điện thoại bằng nhãn. Luôn sót."""
    text = MAU_KHOA.sub("[KHOÁ]", text)
    text = re.sub(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "[EMAIL]", text)
    return re.sub(r"\b0\d{9}\b", "[SỐ ĐIỆN THOẠI]", text)


def main() -> None:
    khoa_gia = "sk-" + "ant-" + "vi-du-" + "0" * 16     # ghép lúc chạy; không phải khoá thật
    tam = tempfile.TemporaryDirectory(prefix="log_m14_")
    file = Path(tam.name) / "tro_ly.jsonl"
    file.touch(mode=0o600)                              # chỉ chủ file đọc được

    def ghi(dong: str) -> None:
        with file.open("a", encoding="utf-8") as f:
            f.write(dong + "\n")

    print("1) Năm lời gọi, năm dòng log (dòng cuối: SDK thật trên máy chủ giả)")
    rieng_tu = f"{CAU_HOI} Tôi là An, máy của tôi dùng khoá {khoa_gia}."
    hoi_tro_ly(tao_client(tra_loi=["Chào An, hãy thay pin."]), CAU_HOI, ghi)
    for kich_ban in ({"tra_loi": [f"Chào An, khoá {khoa_gia} đã lộ."]}, {"tra_loi": [{"refusal": "cyber"}]},
                     {"errors": [{"status": 400, "message": f"không hiểu: {rieng_tu}"}]}):
        hoi_tro_ly(client_kich_ban(**kich_ban), rieng_tu, ghi)
    dong_ho, dem = DongHoGia(), DemLanThu()             # SDK thật trên máy chủ giả: có request-id và số lần thử
    sdk, _ = tao_client_gia([529, {"status": 200, "mat": 2}], dong_ho, middleware=[dem])
    with dong_ho.thay_dong_ho():
        hoi_tro_ly(sdk, rieng_tu, ghi, now=dong_ho.now, dem=dem)
    log = file.read_text("utf-8")
    for dong in log.splitlines():
        print("   " + ", ".join(f"{k}={v}" for k, v in json.loads(dong).items() if v is not None))

    print("\n2) Nội dung có lọt vào log không?")
    for ten, chuoi in [("câu hỏi", CAU_HOI), ("tên người", "An,"), ("chuỗi giống khoá", khoa_gia)]:
        print(f"   {ten}: {'CÓ' if chuoi in log else 'không'}")

    print("\n3) Nếu chỉ che theo mẫu")
    for cau in (f"khoá {khoa_gia}, mail an@example.com, gọi 0900000000",
                f"khoá {khoa_gia[:9]} {khoa_gia[9:]}, mail an (a còng) example.com, gọi 0900 000 000"):
        print(f"   {che(cau)}")
    print("   Dòng thứ hai lọt cả ba: chỉ cần thêm dấu cách là mẫu không khớp nữa.")
    tam.cleanup()


if __name__ == "__main__":
    main()
