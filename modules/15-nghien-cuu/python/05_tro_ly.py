"""Bài 5 — trợ lý nghiên cứu: kế hoạch, kho trước web sau, bốn cách dừng, báo cáo luôn đủ năm mục.

Script này LUÔN dùng mock, kể cả khi có API key, vì kết quả web là mẫu. Vòng lặp nằm ở
python/vong_lap.py, bốn quyết định của nó ở solutions/bai3_chay_nghien_cuu.py.

Chạy:  uv run python modules/15-nghien-cuu/python/05_tro_ly.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from phong_nc import CAU_HOI, MODULE, VIET_TAY, nap_giai, tao_client, tao_kho, web_mau  # noqa: E402
from tro_ly import doc_json, tran_mot_loi_goi, viet_bao_cao, yeu_cau_ke_hoach, yeu_cau_web  # noqa: E402

from claude_vi import ClaudeVi, estimate_cost_usd  # noqa: E402

chay_nghien_cuu = nap_giai(MODULE, "bai3_chay_nghien_cuu").chay_nghien_cuu
MIEN = ["example.org"]
KE_HOACH = ["Điện cực quang sai khác chuẩn độ bao nhiêu?", "Bao lâu thì thay nắp cảm biến?",
            "Bao lâu thì lau nắp cảm biến một lần?", "Nước mặn có làm hỏng nắp không?"]
TRA_LOI_NGAN = [
    ("Dùng được ngoài hiện trường: hai báo cáo ghi sai khác trung bình 0,12 mg/L và 0,21 mg/L so với chuẩn độ.", ["E2", "E3"]),
    ("Chu kỳ thay nắp chưa thống nhất: 12 tháng ở hồ, 6 tháng ở kênh nhiều rong.", ["E6", "E8"]),
    ("Nên lau nắp định kỳ: có nơi ghi 2 tuần một lần, có nơi ghi 3 tuần một lần.", ["E10", "E12"]),
]


def lap_ke_hoach(client: ClaudeVi, cau_hoi: str, toi_da: int = 4) -> tuple[list[str], float]:
    """(câu hỏi con, USD đã tiêu). Kế hoạch hỏng thì dùng chính câu hỏi gốc, để vẫn có một báo cáo."""
    msg = client.create(**yeu_cau_ke_hoach(cau_hoi))
    data = doc_json(msg) or {}
    return [c for c in data.get("cau_hoi_con", []) if c.strip()][:toi_da] or [cau_hoi], estimate_cost_usd(msg)


def kich_ban(so_luot_web: int = 9) -> dict[str, list[Any]]:
    """Lượt web thứ nhất hỏi về lau nắp, có tạm dừng; các lượt sau hỏi về nước mặn và không ra gì."""
    w = web_mau()
    web: list[Any] = [
        {"tim": [{"query": "lau nắp điện cực quang", "ket_qua": [w["bao_duong"], w["quang_cao"], w["chen_lenh"]]}],
         "tam_dung": True},
        {"tim": []}]
    web += [{"tim": [{"query": q, "ket_qua": []}]} for q in ("nắp cảm biến nước mặn", "điện cực quang nước biển")]
    return {"web": web + [{"tim": [[]]}] * so_luot_web}


def chay(ten: str, tra_loi: list[Any], **tham_so: Any) -> dict[str, Any]:
    client = tao_client(tra_loi=[json.dumps({"cau_hoi_con": KE_HOACH}, ensure_ascii=False), *tra_loi],
                        **kich_ban(), luon_mau=True)
    ke_hoach, usd = lap_ke_hoach(client, CAU_HOI)
    kq = chay_nghien_cuu(client, CAU_HOI, ke_hoach, tao_kho(), mien=MIEN, da_tieu=usd, **tham_so)
    print(f"   {ten:<34} dừng vì {kq['ly_do_dung']:<16} {kq['so_luot']} lượt, {len(kq['truy_van'])} truy vấn, ${kq['usd']:.4f}")
    return kq


def main() -> None:
    print(VIET_TAY)
    print("Script này luôn chạy trên kết quả mẫu, không ra mạng.")
    ngan = json.dumps({"cau": [{"noi_dung": n, "bang_chung": b} for n, b in TRA_LOI_NGAN]}, ensure_ascii=False)
    chua = json.dumps({"cau": [{"noi_dung": "Mới có một phần bằng chứng.", "bang_chung": ["E2"]}]}, ensure_ascii=False)
    mot = tran_mot_loi_goi(tao_client(luon_mau=True), yeu_cau_web("x", MIEN)["tools"])

    print("\n1) Cùng câu hỏi, ba giới hạn khác nhau")
    kq = chay("mặc định", [None] * 6 + [ngan])
    chay("trần 2 lượt", [None, None, chua], toi_da_luot=2)
    chay("trần chi phí thấp", [None, None, None, chua], tran_usd=mot)
    print(f"   Một lời gọi có tìm web được tính tối đa ${mot:.4f} TRƯỚC khi gửi, gần hết là phí tìm.")

    print("\n2) Báo cáo của lần chạy thứ nhất\n")
    print(viet_bao_cao(kq))


if __name__ == "__main__":
    main()
