"""Module 14, bài 3 — trần chi phí theo ngày, và khi nào chuyển sang batch.

  - Giữ chỗ chi phí tối đa TRƯỚC khi gọi, chốt bằng usage SAU khi gọi. Sổ nằm ở file, khởi động lại không mất.
  - Sổ không đọc được thì dừng, không coi như chưa tiêu gì.
  - Không ai chờ thì gửi batch: nửa giá. Kết quả có thể thiếu từng phần, chỉ gửi lại phần thiếu.

Chạy:  CLAUDE_MOCK=1 uv run python modules/14-production/python/03_tran_chi_phi.py
"""
from __future__ import annotations

import math
import sys
import tempfile
from collections.abc import Iterable
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from so_ngan_sach import HetNganSach, SoHong, SoNganSach  # noqa: E402
from tro_ly_ptn import CAU_HOI, client_kich_ban, tao_client, tham_so  # noqa: E402

import anthropic  # noqa: E402

from claude_vi import ModelRuleError, estimate_cost_usd, load_models, text_of  # noqa: E402

DU_PHONG = 1.1   # count_tokens là ước tính: cộng thêm 10% input


def chi_phi_toi_da(client, params: dict[str, Any], batch: bool = False) -> float:
    """Mức cao nhất một lời gọi có thể tốn: input đếm trước cộng dự phòng, output đủ max_tokens."""
    dem = dict(params)
    max_tokens = dem.pop("max_tokens", client.settings.max_tokens)
    model = dem.setdefault("model", client.settings.model)
    cfg = load_models()
    gia = cfg["models"][model]
    if "price_per_mtok" not in gia:
        raise ValueError(f"{model} chưa có giá trong config/models.yaml: không tính được trần thì không gọi")
    vao = client.count_tokens(**dem).input_tokens * DU_PHONG
    dai = gia.get("long_context")
    if dai and vao > dai["over_tokens"]:
        gia = dai
    gia_vao = gia["price_per_mtok"]["input"]
    if "cache_control" in str(dem):                       # ghi cache đắt hơn input thường
        gia_vao = max(gia_vao, *gia["cache_price_per_mtok"].values())
    usd = (vao * gia_vao + max_tokens * gia["price_per_mtok"]["output"]) / 1_000_000
    return usd * (cfg["batch_price_multiplier"] if batch else 1.0)


def goi_trong_ngan_sach(client, so: SoNganSach, params: dict[str, Any]):
    khoan = so.giu_cho(chi_phi_toi_da(client, params))    # HetNganSach, SoHong: chưa gửi gì
    try:
        msg = client.create(**params)
    except (anthropic.APIStatusError, ModelRuleError):
        so.tra(khoan)          # API từ chối bằng một mã lỗi, hoặc claude_vi chặn trước khi gửi: không có message nào
        raise
    # Exception khác (hết giờ, mất kết nối, Ctrl-C) đi qua đây mà KHÔNG trả chỗ: máy chủ có thể đã xử lý xong.
    usd = estimate_cost_usd(msg)
    if math.isfinite(usd):
        so.chot(khoan, usd)
    return msg


def chon_cach_goi(co_nguoi_cho: bool, can_trong_gio: float) -> str:
    """Batch chỉ hợp khi không ai chờ và chịu được tới 24 giờ: đó là hạn của batch, dù đa số xong sớm hơn."""
    return "batch" if not co_nguoi_cho and can_trong_gio >= 24 else "goi_thuong"


def con_thieu(requests: list[dict[str, Any]], ket_qua: Iterable[Any]) -> tuple[list[dict[str, Any]], list[str]]:
    """(request cần gửi lại y nguyên, custom_id cần người xem).

    Gửi lại: expired, canceled, lỗi tạm thời, và request không thấy kết quả. Cần xem: request sai, hoặc "succeeded"
    mà stop_reason cho biết câu trả lời không dùng được (ví dụ refusal).
    """
    theo_id = {r.custom_id: r.result for r in ket_qua}
    gui_lai, can_xem = [], []
    for req in requests:
        kq = theo_id.get(req["custom_id"])
        if kq is not None and kq.type == "succeeded":
            if kq.message.stop_reason not in ("end_turn", "stop_sequence"):
                can_xem.append(req["custom_id"])
        elif kq is not None and kq.type == "errored" and kq.error.error.type == "invalid_request_error":
            can_xem.append(req["custom_id"])
        else:
            gui_lai.append(req)
    return gui_lai, can_xem


def main() -> None:
    tam = tempfile.TemporaryDirectory(prefix="so_m14_")   # bài học dùng thư mục tạm; chạy thật thì đặt chỗ cố định
    thu_muc = Path(tam.name)
    file = thu_muc / "ngan_sach.sqlite3"
    SoNganSach.tao(file)

    print("1) Giữ chỗ rồi chốt")
    client, params = tao_client(tra_loi=["Thay pin trước ca đo tiếp theo."]), tham_so(CAU_HOI)
    toi_da = chi_phi_toi_da(client, params)
    so = SoNganSach(file, tran_usd=0.05)
    msg = goi_trong_ngan_sach(client, so, params)
    print(f"   Tối đa ${toi_da:.6f}, thật ${estimate_cost_usd(msg):.6f}, sổ ghi ${so.da_dung():.6f}")
    print(f"   {text_of(msg)[:60]}")

    print("\n2) Một vòng lặp hỏng chạy ban đêm (mock), trần chỉ đủ vài lời gọi")
    ngay = [date(2026, 12, 28)]
    file2 = thu_muc / "vong_lap.sqlite3"
    SoNganSach.tao(file2)
    lap = client_kich_ban()
    da_goi = 0
    try:
        while True:
            goi_trong_ngan_sach(lap, SoNganSach(file2, 3 * toi_da, lambda: ngay[0]), params)  # mở sổ lại mỗi vòng
            da_goi += 1
    except HetNganSach as e:
        print(f"   Dừng sau {da_goi} lời gọi. {e}")
    ngay[0] = date(2026, 12, 29)
    print(f"   Sang ngày 29: đã dùng ${SoNganSach(file2, 3 * toi_da, lambda: ngay[0]).da_dung():.6f}")

    print("\n3) Lỗi thì sao")
    for loi in (529, "timeout"):
        f = thu_muc / f"loi_{loi}.sqlite3"
        SoNganSach.tao(f)
        so = SoNganSach(f, 0.05)
        try:
            goi_trong_ngan_sach(client_kich_ban(errors=[loi]), so, params)
        except anthropic.APIError as e:
            print(f"   {type(e).__name__:<18} sổ còn giữ ${so.da_dung():.6f}")

    print("\n4) Sổ hỏng hoặc biến mất")
    file.write_bytes(b"khong phai sqlite")
    for ten, f in [("hỏng", file), ("không có file", thu_muc / "khong_co.sqlite3")]:
        try:
            goi_trong_ngan_sach(client_kich_ban(), SoNganSach(f, 0.05), params)
        except SoHong as e:
            print(f"   {ten}: {type(e).__name__}, không gọi Claude ({e.__cause__})")

    print("\n5) Việc đêm: batch (mock), request đầu gặp lỗi tạm thời")
    print(f"   Có người chờ: {chon_cach_goi(True, 48)}; cần trước 6 giờ sáng: {chon_cach_goi(False, 8)}; "
          f"cần trong tuần: {chon_cach_goi(False, 72)}")
    dem = client_kich_ban(errors=[500])
    yeu_cau = [{"custom_id": f"ca-{i}", "params": tham_so(f"Tóm tắt nhật ký ca {i}.")} for i in range(1, 4)]
    print(f"   Giữ chỗ cho cả batch: ${sum(chi_phi_toi_da(dem, r['params'], batch=True) for r in yeu_cau):.6f}")
    batch = dem.batch_create(yeu_cau)
    while dem.batch_retrieve(batch.id).processing_status != "ended":
        pass                                              # mock xong ngay; chạy thật thì nghỉ giữa hai lần hỏi
    gui_lai, can_xem = con_thieu(yeu_cau, dem.batch_results(batch.id))
    print(f"   Gửi lại: {[r['custom_id'] for r in gui_lai]}; cần người xem: {can_xem}")
    tam.cleanup()


if __name__ == "__main__":
    main()
