"""Bài 5 — so sánh hai prompt: cùng câu, nhiều lượt, đọc câu đổi kết quả thay vì chỉ nhìn trung bình.

Prompt B chỉ thêm một câu so với A: cho phép nói "không có thông tin". Ở mock mode cả câu trả lời lẫn điểm của người
chấm đều lấy từ data/kich_ban_so_sanh.json.

Chạy:  CLAUDE_MOCK=1 uv run python modules/13-evals/python/05_so_sanh.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import anthropic  # noqa: E402
from bo_eval import (  # noqa: E402
    DATA,
    PROMPT_A,
    PROMPT_B,
    VIET_TAY,
    dang_mock,
    doc_cau_hoi,
    tao_client,
    yeu_cau_tra_loi,
)
from cham_claude import LOI, cham_cau  # noqa: E402
from cham_code import cham  # noqa: E402
from claude_vi import ClaudeVi, estimate_cost_usd, text_of  # noqa: E402
from so_sanh import CHENH_TOI_THIEU, TOI_THIEU_CAU, dat_it_nhat_mot_lan, dat_moi_lan, so_sanh  # noqa: E402

SO_LUOT = 3
DIEM_SANG_KET_QUA = {"dat": True, "khong_dat": False}   # khong_ro và lỗi hạ tầng: không có ở đây, thành None


def kich_ban(ds: list[dict[str, Any]], ban: str) -> tuple[list[str], list[str]]:
    """(câu trả lời, điểm của người chấm) viết sẵn, theo đúng thứ tự mà chay() sẽ gọi."""
    kb = json.loads((DATA / "kich_ban_so_sanh.json").read_text("utf-8"))[ban]
    tra_loi, diem = [], []
    for luot in range(SO_LUOT):
        for c in ds:
            x = kb[c["id"]][luot]
            if isinstance(x, str):
                tra_loi.append(x)
                continue
            tra_loi.append(x["tra_loi"])
            diem += [json.dumps({"diem": x["cham"][tc], "ly_do": "[MOCK]"}) for tc in c["tieu_chi"]]
    return tra_loi, diem


def chay_mot(client: ClaudeVi, client_cham: ClaudeVi, cau: dict[str, Any], prompt: str, so: list[Any]) -> str:
    """Một lượt: hỏi trợ lý, rồi chấm. Trả "dat", "khong_dat", "khong_ro" hoặc lỗi hạ tầng.

    Trợ lý bị cắt giữa chừng hay từ chối là KẾT QUẢ của hệ thống đang thử (người dùng cũng gặp y như vậy): không đạt.
    Khác với người chấm: người chấm hỏng thì ta chưa biết gì về câu trả lời.
    """
    try:
        msg = client.create(**yeu_cau_tra_loi(cau, prompt))
    except anthropic.APIError:
        return LOI
    so.append(msg)
    if msg.stop_reason != "end_turn":
        return "khong_dat"
    if cau["loai"] == "giai_thich":
        return cham_cau(client_cham, cau, text_of(msg), so)
    return "dat" if cham(cau, text_of(msg)) else "khong_dat"


def chay(client: ClaudeVi, client_cham: ClaudeVi, ds: list[dict[str, Any]], prompt: str,
         so: list[Any]) -> dict[str, list[str]]:
    """{id câu: [điểm lượt 1, lượt 2, ...]}. Mỗi lượt là một request độc lập, không mang lịch sử của lượt trước."""
    ra: dict[str, list[str]] = {c["id"]: [] for c in ds}
    for _ in range(SO_LUOT):
        for c in ds:
            ra[c["id"]].append(chay_mot(client, client_cham, c, prompt, so))
    return ra


def sang_ket_qua(diem: dict[str, list[str]]) -> dict[str, list[bool | None]]:
    return {i: [DIEM_SANG_KET_QUA.get(d) for d in luot] for i, luot in diem.items()}


def _ve(luot: list[bool]) -> str:
    return "".join("+" if x else "-" for x in luot)


def main() -> None:
    ds = doc_cau_hoi()
    if dang_mock():
        print(VIET_TAY)
    so: list[Any] = []
    diem = {}
    for ban, prompt in (("A", PROMPT_A), ("B", PROMPT_B)):
        tra_loi, cham_san = kich_ban(ds, ban)
        diem[ban] = chay(tao_client(tra_loi), tao_client(cham_san), ds, prompt, so)

    dem = Counter(d for ban in diem.values() for luot in ban.values() for d in luot)
    print(f"\n1) {len(ds)} câu x {SO_LUOT} lượt x 2 prompt = {sum(dem.values())} lượt trả lời: {dict(dem)}")
    chua = sorted({i for ban in diem.values() for i, luot in ban.items() for d in luot if d not in DIEM_SANG_KET_QUA})
    if chua:
        print(f"   Còn lượt chưa có điểm ở câu {', '.join(chua)}: chạy lại hoặc nhờ người xem, rồi mới so.")
        return
    a, b = sang_ket_qua(diem["A"]), sang_ket_qua(diem["B"])

    print("\n2) Hai cách đếm, hai con số khác nhau")
    for ten, kq in (("A", a), ("B", b)):
        luot = [x for ds_luot in kq.values() for x in ds_luot]
        print(f"   prompt {ten}: đạt ít nhất một lần {len(dat_it_nhat_mot_lan(kq))}/{len(kq)} câu"
              f" | đạt mọi lần {len(dat_moi_lan(kq))}/{len(kq)} câu | trung bình các lượt {sum(luot) / len(luot):.0%}")

    kl = so_sanh(a, b)
    print("\n3) Câu nào đổi kết quả (đạt = đạt mọi lần; + đạt, - trượt)")
    for c in ds:
        i = c["id"]
        nhan = "TỐT LÊN" if i in kl["tot_len"] else "XẤU ĐI" if i in kl["xau_di"] else ""
        print(f"   {i}  A {_ve(a[i])}  B {_ve(b[i])}  {c['loai']:<11}{c['nhom']:<11}{nhan}")
    for nhom in ("sua_prompt", "giu_rieng"):
        ids = [c["id"] for c in ds if c["nhom"] == nhom]
        dem_nhom = [sum(all(kq[i]) for i in ids) for kq in (a, b)]
        print(f"   nhóm {nhom:<11} đạt mọi lần: A {dem_nhom[0]}/{len(ids)}, B {dem_nhom[1]}/{len(ids)}")

    print(f"\n4) Kết luận: {kl['ket_luan']} (tốt lên {len(kl['tot_len'])}, xấu đi {len(kl['xau_di'])})")
    print(f"   Quy tắc của khoá học, không phải thống kê: dưới {TOI_THIEU_CAU} câu, hoặc chênh dưới {CHENH_TOI_THIEU} câu,"
          " thì nói \"chưa rõ\".")
    tong = sum(estimate_cost_usd(m) for m in so)
    print(f"\n5) {len(so)} lời gọi, gồm {len(so) - sum(dem.values())} lời gọi chấm. Ước tính theo usage: ${tong:.4f}"
          f"{' (token của mock, không phải số thật)' if dang_mock() else ''}")


if __name__ == "__main__":
    main()
