"""Module 14, bài 2 — retry, rate limit và timeout: tổng thời gian chờ phải có giới hạn.

  - Retry ở đây là retry THẬT của SDK, chạy trên một máy chủ giả trong process. Không gói tin nào ra mạng.
  - Đồng hồ cũng là giả: script in "chờ 3600 giây" mà không chờ.
  - Chỉ một tầng được thử lại. Hạn chót đặt bằng middleware của SDK, không bằng một vòng retry thứ hai.

Chạy:  uv run python modules/14-production/python/02_thu_lai.py
"""
from __future__ import annotations

import sys
import time
from collections.abc import Callable, Mapping
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gia_lap import DongHoGia, tao_client_gia  # noqa: E402
from tro_ly_ptn import CAU_HOI, XIN_LOI, tham_so  # noqa: E402

import anthropic  # noqa: E402

from claude_vi import text_of  # noqa: E402


class HetThoiGian(Exception):
    """Hết hạn chót của một lời gọi. SDK không thử lại exception này."""


def xau_nhat(timeout_s: float, max_retries: int) -> float:
    """Trường hợp xấu nhất khi không có header retry-after: mọi lần thử đều hết giờ.

    SDK chờ 0,5 giây rồi gấp đôi, tối đa 8 giây mỗi lần (docs Errors, mục Retries).
    """
    return (max_retries + 1) * timeout_s + sum(min(0.5 * 2**i, 8.0) for i in range(max_retries))


def giay_phai_cho(headers: Mapping[str, str]) -> float:
    """retry-after tính bằng giây; không có thì 0. Không đọc được thì coi như phải chờ rất lâu."""
    x = headers.get("retry-after")
    try:
        return float(x) if x is not None else 0.0
    except ValueError:
        return float("inf")


def han_chot(tong_s: float, timeout_s: float, now: Callable[[], float] = time.monotonic):
    """Middleware cho MỘT lời gọi. SDK chạy nó ở mỗi lần thử, nên nó thấy tổng thời gian đã trôi qua."""
    het = now() + tong_s

    def chay(request, call_next):
        con = het - now()
        if con <= 0:
            raise HetThoiGian(f"đã quá {tong_s:g} giây, không gửi request thứ {request.retries_taken + 1}")
        response = call_next(request.copy(timeout=min(con, timeout_s)))
        if response.status_code >= 400 and giay_phai_cho(response.headers) >= het - now():
            raise HetThoiGian(f"HTTP {response.status_code}, phải chờ lâu hơn thời gian còn lại")
        return response

    return chay


def nen_cham_lai(headers: Mapping[str, str], nguong: float = 0.1) -> list[str]:
    """Những giới hạn còn dưới `nguong` (10%): đi chậm lại trước khi bị 429."""
    gan_het = []
    for loai in ("requests", "input-tokens", "output-tokens"):
        con = headers.get(f"anthropic-ratelimit-{loai}-remaining")
        tran = headers.get(f"anthropic-ratelimit-{loai}-limit")
        if con is not None and tran is not None and float(con) < nguong * float(tran):
            gan_het.append(loai)
    return gan_het


def hoi_tro_ly(client, cau_hoi: str) -> str:
    try:
        return text_of(client.create(**tham_so(cau_hoi)))
    except (HetThoiGian, anthropic.APIError) as e:
        return f"{XIN_LOI}\n{'':<14}[{type(e).__name__}: {str(e)[:70]}]"


def thu(ten: str, kich_ban: list, **tuy_chon) -> None:
    dong_ho = DongHoGia()
    client, may_chu = tao_client_gia(kich_ban, dong_ho, **tuy_chon)
    with dong_ho.thay_dong_ho():
        try:
            client.create(**tham_so(CAU_HOI))
            ket_qua = "có câu trả lời"
        except anthropic.APIError as e:
            ket_qua = type(e).__name__
    cho = ", ".join(f"{s:.1f}" for s in dong_ho.da_cho) or "-"
    print(f"   {ten:<40}{may_chu.so_request:<9}{cho:<12}{dong_ho.t:>8.1f} s   {ket_qua}")


def main() -> None:
    print("1) SDK tự làm gì (đồng hồ giả)")
    print(f"   {'máy chủ trả':<40}{'request':<9}{'chờ (s)':<12}{'tổng':>10}   kết quả")
    thu("529, 529, 200", [529, 529, 200])
    thu("529, 529, 200 với max_retries=0", [529, 529, 200], max_retries=0)
    thu("529 kèm x-should-retry: false", [{"status": 529, "headers": {"x-should-retry": "false"}}])
    thu("400 kèm x-should-retry: true, rồi 200", [{"status": 400, "headers": {"x-should-retry": "true"}}, 200])
    thu("401", [401])
    thu("429 do hết trần chi tiêu", [{"status": 429, "error_code": "enforced_spend_limit_reached"}])
    thu("429 kèm retry-after: 3600, rồi 200", [{"status": 429, "headers": {"retry-after": "3600"}}, 200])
    thu("máy chủ im lặng, timeout mặc định", [{"status": 200, "mat": 10_000}])
    print(f"   Công thức: mặc định tối đa {xau_nhat(600, 2):.1f} s; timeout 20 s thì {xau_nhat(20, 2):.1f} s."
          " Cả hai chưa tính retry-after.")

    print("\n2) Hai tầng cùng thử lại")
    dong_ho = DongHoGia()
    client, may_chu = tao_client_gia([529], dong_ho)
    with dong_ho.thay_dong_ho():
        for _ in range(3):                      # vòng retry thừa mà nhiều người hay viết thêm
            try:
                client.create(**tham_so(CAU_HOI))
            except anthropic.OverloadedError:
                pass
    print(f"   Vòng ngoài 3 lần × SDK 3 lần = {may_chu.so_request} request cho một câu hỏi")

    print("\n3) Hạn chót 30 giây cho cả lời gọi, timeout 20 giây mỗi lần thử")
    for ten, kich_ban in [("máy chủ im lặng", [{"status": 200, "mat": 10_000}]),
                          ("429, retry-after 3600", [{"status": 429, "headers": {"retry-after": "3600"}}, 200]),
                          ("529 một lần rồi trả lời", [529, {"status": 200, "mat": 3}])]:
        dong_ho = DongHoGia()
        client, may_chu = tao_client_gia(kich_ban, dong_ho, middleware=[han_chot(30, 20, dong_ho.now)])
        with dong_ho.thay_dong_ho():
            tra_loi = hoi_tro_ly(client, CAU_HOI)
        print(f"   {ten}: {may_chu.so_request} request, {dong_ho.t:.1f} s\n{'':<14}{tra_loi}")

    print("\n4) Lỗi giữa stream: SDK không thử lại")
    client, may_chu = tao_client_gia(["dut_stream"], DongHoGia())
    da_hien = ""
    try:
        with client.stream(**tham_so(CAU_HOI)) as s:
            for chu in s.text_stream:
                da_hien += chu
    except anthropic.APIStatusError as e:
        print(f"   Đã hiện {da_hien!r} rồi gặp {type(e).__name__}: status_code={e.status_code}, type={e.type};"
              f" {may_chu.so_request} request")

    print("\n5) Đi chậm trước khi bị chặn (số trong header là số bịa)")
    headers = {"anthropic-ratelimit-requests-limit": "50", "anthropic-ratelimit-requests-remaining": "41",
               "anthropic-ratelimit-input-tokens-limit": "10000", "anthropic-ratelimit-input-tokens-remaining": "0"}
    print(f"   Sắp hết: {nen_cham_lai(headers)}")


if __name__ == "__main__":
    main()
