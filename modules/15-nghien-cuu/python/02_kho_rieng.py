"""Bài 2 — tra kho riêng bằng tool: trả search_result để trích được nguồn, và tách "kho không có" khỏi "tra bị lỗi".

Sổ truy vấn ghi MỌI lần tra, kể cả lần không ra gì: đó là bằng chứng rằng bạn đã tìm.

Chạy:  CLAUDE_MOCK=1 uv run python modules/15-nghien-cuu/python/02_kho_rieng.py
"""
from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from phong_nc import VIET_TAY, dang_mock, tao_client, tao_kho  # noqa: E402
from tro_ly import LUAT_DU_LIEU, cac_y_kho  # noqa: E402

from claude_vi import ClaudeVi  # noqa: E402

TRA_KHO = {
    "name": "tra_kho",
    "description": ("Tìm trong kho riêng của phòng thí nghiệm: sổ tay và báo cáo kỹ thuật. Bắt đầu bằng truy vấn ngắn và "
                    "rộng, rồi thu hẹp. Chỉ đọc. Trả tối đa 4 đoạn."),
    "strict": True,
    "input_schema": {"type": "object", "properties": {"truy_van": {"type": "string", "description": "vài từ khoá"}},
                     "required": ["truy_van"], "additionalProperties": False},
}
SYSTEM = ("Trả lời chỉ dựa trên kết quả của tool tra_kho. Kho không có thì nói kho không có, kèm truy vấn đã thử. Tool "
          "báo lỗi thì nói là chưa tra được, đừng nói là không có. " + LUAT_DU_LIEU)


def chay_tra_kho(tra_kho: Callable[[str], list[dict[str, Any]]], truy_van: str, tool_use_id: str,
                 so_truy_van: list[dict[str, Any]]) -> dict[str, Any]:
    """Một tool_result, và một dòng trong sổ truy vấn. Ba kết cục khác nhau, ba cách trả khác nhau."""
    ra: dict[str, Any] = {"type": "tool_result", "tool_use_id": tool_use_id}
    dong = {"truy_van": truy_van, "trang_thai": "loi", "nguon": []}
    so_truy_van.append(dong)
    try:
        khoi = tra_kho(truy_van)
    except Exception as e:  # noqa: BLE001 - mọi lỗi của kho đều phải về tay Claude
        return {**ra, "is_error": True,
                "content": f"Tra kho bị lỗi ({type(e).__name__}) với truy vấn {truy_van!r}. CHƯA BIẾT kho có hay không."}
    if not khoi:
        dong["trang_thai"] = "khong_co"
        # Docs: không có kết quả thì trả block text nói rõ, đừng báo lỗi. Và không trộn text với search_result.
        return {**ra, "content": [{"type": "text", "text": f"Không tìm thấy đoạn nào với truy vấn {truy_van!r}."}]}
    dong.update(trang_thai="co", nguon=[k["source"] for k in khoi])
    return {**ra, "content": khoi}


def hoi_kho(client: ClaudeVi, cau_hoi: str, tra_kho: Callable[[str], list[dict[str, Any]]],
            so_truy_van: list[dict[str, Any]], toi_da_luot: int = 4) -> Any:
    """Vòng tool của module 03: Claude tự chọn truy vấn, tối đa toi_da_luot lời gọi. Trả Message cuối."""
    messages: list[dict[str, Any]] = [{"role": "user", "content": cau_hoi}]
    for _ in range(toi_da_luot):
        msg = client.create(system=SYSTEM, messages=messages, tools=[TRA_KHO])
        if msg.stop_reason != "tool_use":
            break
        ket_qua = []
        for b in (b for b in msg.content if b.type == "tool_use"):
            truy_van = b.input["truy_van"]
            if truy_van == "[MOCK]":              # mock điền giá trị tối thiểu theo schema: thay bằng chính câu hỏi
                truy_van = cau_hoi
            ket_qua.append(chay_tra_kho(tra_kho, truy_van, b.id, so_truy_van))
        messages += [{"role": "assistant", "content": msg.content}, {"role": "user", "content": ket_qua}]
    return msg


def kho_hong(truy_van: str) -> list[dict[str, Any]]:
    raise TimeoutError("chỉ mục không trả lời")


def _in_so(so_truy_van: list[dict[str, Any]]) -> None:
    for d in so_truy_van:
        print(f"   {d['truy_van']!r:<42}{d['trang_thai']:<10}{', '.join(n.removeprefix('kb://') for n in d['nguon'])}")


def main() -> None:
    if dang_mock():
        print(VIET_TAY)
    tra_kho = tao_kho()

    print("\n1) Rộng rồi hẹp: chạy thẳng tool, không gọi Claude")
    so: list[dict[str, Any]] = []
    for q in ("điện cực quang", "thay nắp cảm biến", "lau nắp cảm biến 2 tuần", "nước mặn"):
        chay_tra_kho(tra_kho, q, "toolu_thu", so)
    rong = chay_tra_kho(tra_kho, "điện cực trong nước mặn ven biển", "toolu_thu", so)
    loi = chay_tra_kho(kho_hong, "nước mặn", "toolu_thu", so)
    _in_so(so)
    print("\n   Claude nhận gì khi kho không có: is_error =", rong.get("is_error", False), "|", rong["content"][0]["text"])
    print("   Claude nhận gì khi tra bị lỗi:   is_error =", loi["is_error"], "|", loi["content"])

    print("\n2) Để Claude tự gọi tool")
    so = []
    msg = hoi_kho(tao_client(), "Bao lâu thì thay nắp cảm biến?", tra_kho, so)
    _in_so(so)
    for x in cac_y_kho(msg):
        nguon = ", ".join(t["nguon"] for t in x["trich_dan"]) or "KHÔNG CÓ NGUỒN"
        print(f"   {x['y']}\n      nguồn: {nguon}")
    print("\nHai nguồn trong kho không khớp nhau (6 và 12 tháng). Bài 5 đưa chỗ này vào báo cáo.")


if __name__ == "__main__":
    main()
