"""Vòng lặp của trợ lý nghiên cứu: nối kế hoạch, kho, web, bước kiểm và báo cáo thành một lần chạy.

Bốn quyết định khó nằm ở bài tập 3 và được truyền vào qua `luat`: có được gọi tiếp không, đi hết một lượt có pause_turn
thế nào, vì sao dừng, và đếm lượt "không có gì mới" ra sao. File này không gọi Claude khi chạy trực tiếp.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import anthropic

from so_don_vi import chuan_hoa
from tro_ly import (
    CAN_NGUON,
    cac_y_kho,
    doc_json,
    doc_ket_qua_web,
    kiem_y,
    so_nguon,
    tai_lieu_goc,
    tran_mot_loi_goi,
    yeu_cau_kho,
    yeu_cau_tra_loi_ngan,
    yeu_cau_web,
)

from claude_vi import ClaudeVi, estimate_cost_usd


class HetTien(Exception):
    """Lời gọi tiếp theo có thể vượt trần chi phí."""


@dataclass(frozen=True)
class Luat:
    """Bốn hàm của bài tập 3; ý nghĩa từng hàm ở exercises/bai3_chay_nghien_cuu.py."""
    duoc_goi: Callable[[float, float, float, float], bool]
    hoi_tron_luot: Callable[[Callable[[dict[str, Any]], Any], dict[str, Any], list[Any], int], None]
    ly_do_dung: Callable[[list[str], int, int, int], str | None]
    dem_khong_moi: Callable[[int, bool, bool], int]


def chay(luat: Luat, client: ClaudeVi, cau_hoi: str, ke_hoach: list[str], tra_kho: Callable[[str], list[dict[str, Any]]],
         *, mien: list[str], toi_da_luot: int = 6, tran_usd: float = 0.15, toi_da_tam_dung: int = 3,
         da_tieu: float = 0.0) -> dict[str, Any]:
    """Trả kq: ly_do_dung, so_luot, usd, tra_loi, bang_chung, truy_van, chua_chac. viet_bao_cao(kq) in ra báo cáo.

    Một lượt là một câu hỏi con: tra kho trước, thiếu nguồn thì tìm web. da_tieu: tiền đã tốn cho bước lập kế hoạch.
    """
    ke_hoach = list(dict.fromkeys(ke_hoach))
    if not ke_hoach or not mien:
        raise ValueError("Cần ít nhất một câu hỏi con và một tên miền được phép")
    kq: dict[str, Any] = {"cau_hoi": cau_hoi, "ke_hoach": ke_hoach, "ly_do_dung": None, "so_luot": 0, "usd": da_tieu,
                          "tra_loi": [], "bang_chung": [], "truy_van": [], "chua_chac": []}
    nguon: dict[str, Any] = {"tai_lieu": {}, "web": {}, "mien": mien}
    da_co: set[tuple[str, str, str]] = set()

    def goi(yeu_cau: dict[str, Any], de_danh: float) -> Any:
        if not luat.duoc_goi(kq["usd"], tran_mot_loi_goi(client, yeu_cau.get("tools")), de_danh, tran_usd):
            raise HetTien
        msg = client.create(**yeu_cau)
        kq["usd"] += estimate_cost_usd(msg)
        return msg

    def ghi_bang(cau: str, cac_y: list[dict[str, Any]]) -> bool:
        """Ghi mọi ý, kể cả ý không nguồn. True nếu có ý qua bước kiểm với câu trích chưa từng thấy."""
        moi = False
        for x in cac_y:
            dong = {"cau_hoi_con": cau, **x, "kiem": kiem_y(x["y"], x["trich_dan"], nguon)}
            if not any({**d, "id": None} == {**dong, "id": None} for d in kq["bang_chung"]):
                kq["bang_chung"].append({"id": f"E{len(kq['bang_chung']) + 1}", **dong})
            if dong["kiem"]["qua"]:
                khoa = {(cau, tai_lieu_goc(t["nguon"]), chuan_hoa(t["cau_trich"])) for t in x["trich_dan"]}
                moi = moi or bool(khoa - da_co)
                da_co.update(khoa)
        return moi

    def chua_xong(cau: str, noi: str, vi_sao: str) -> None:
        kq["chua_chac"].append(f"{noi}, câu \"{cau}\": {vi_sao}. Chưa biết có thông tin hay không.")

    def hoi_kho(cau: str, de_danh: float) -> tuple[bool, bool]:
        """(có gì mới, có lỗi)."""
        ghi = {"noi": "kho", "truy_van": cau, "trang_thai": "loi", "ma_loi": None}
        kq["truy_van"].append(ghi)
        try:
            khoi = tra_kho(cau)
        except Exception as e:  # noqa: BLE001 - kho hỏng kiểu gì cũng phải thành "chưa biết", không thành "không có"
            ghi["ma_loi"] = type(e).__name__
            chua_xong(cau, "Kho riêng", f"tra kho bị lỗi {type(e).__name__}")
            return False, True
        ghi["trang_thai"] = "co" if khoi else "khong_co"
        if not khoi:
            return False, False
        nguon["tai_lieu"].update({k["source"]: "\n".join(c["text"] for c in k["content"]) for k in khoi})
        msg = goi(yeu_cau_kho(cau, khoi), de_danh)
        if msg.stop_reason != "end_turn":
            chua_xong(cau, "Kho riêng", f"câu trả lời dừng ở {msg.stop_reason}")
            return False, True
        return ghi_bang(cau, cac_y_kho(msg)), False

    def hoi_web(cau: str, lan: int, de_danh: float) -> tuple[bool, bool]:
        yeu_cau, msgs = yeu_cau_web(cau, mien, lan), []
        try:
            luat.hoi_tron_luot(lambda yc: goi(yc, de_danh), yeu_cau, msgs, toi_da_tam_dung)
        finally:   # hết tiền hay lỗi API giữa chừng: truy vấn đã chạy vẫn phải nằm trong sổ
            doc = doc_ket_qua_web(*msgs)
            for t in doc["lan_tim"]:
                kq["truy_van"].append({"noi": "web", **{k: t[k] for k in ("truy_van", "trang_thai", "ma_loi")}})
                for r in t["ket_qua"]:
                    nguon["web"].setdefault(r["url"], [])
        loi = [t["ma_loi"] or "chưa chạy xong" for t in doc["lan_tim"] if t["trang_thai"] in ("loi", "dang_cho")]
        if loi:
            chua_xong(cau, "Web", f"lượt tìm bị lỗi ({', '.join(loi)})")
        if not doc["xong"]:
            chua_xong(cau, "Web", f"lượt hỏi dừng ở {msgs[-1].stop_reason} sau {len(msgs)} lời gọi")
            return False, True
        for x in doc["cac_y"]:
            for t in x["trich_dan"]:
                if t["nguon"] in nguon["web"]:   # URL không nằm trong kết quả thì để kiem_y báo url_la
                    nguon["web"][t["nguon"]].append(t["cau_trich"])
        return ghi_bang(cau, doc["cac_y"]), bool(loi)

    def an_toan(ham: Callable[..., tuple[bool, bool]], cau: str, *args: Any) -> tuple[bool, bool]:
        try:
            return ham(cau, *args)
        except anthropic.APIError as e:
            chua_xong(cau, "API", f"lời gọi bị lỗi {type(e).__name__}")
            return False, True

    cuoi = tran_mot_loi_goi(client)   # để dành cho lời gọi viết câu trả lời ngắn
    so_lan_hoi = dict.fromkeys(ke_hoach, 0)
    khong_moi = 0
    try:
        while True:
            thieu = [c for c in ke_hoach if so_nguon(kq["bang_chung"], c) < CAN_NGUON]
            kq["ly_do_dung"] = luat.ly_do_dung(thieu, khong_moi, kq["so_luot"], toi_da_luot)
            if kq["ly_do_dung"]:
                break
            cau = min(thieu, key=so_lan_hoi.__getitem__)   # câu ít được hỏi nhất, theo thứ tự kế hoạch
            so_lan_hoi[cau] += 1
            kq["so_luot"] += 1
            moi = loi = False
            if so_lan_hoi[cau] == 1:                       # kho không đổi: hỏi lại cũng ra đúng thứ đó
                moi, loi = an_toan(hoi_kho, cau, cuoi)
            if so_nguon(kq["bang_chung"], cau) < CAN_NGUON:
                moi_web, loi_web = an_toan(hoi_web, cau, so_lan_hoi[cau], cuoi)
                moi, loi = moi or moi_web, loi or loi_web
            khong_moi = luat.dem_khong_moi(khong_moi, moi, loi)
    except HetTien:
        kq["ly_do_dung"] = "tran_chi_phi"

    _viet_tra_loi(kq, nguon, goi)
    return kq


def _viet_tra_loi(kq: dict[str, Any], nguon: dict[str, Any], goi: Callable[..., Any]) -> None:
    """Câu trả lời ngắn, từng câu được kiểm với đúng những dòng bằng chứng mà nó dẫn."""
    theo_id = {d["id"]: d for d in kq["bang_chung"] if d["kiem"]["qua"]}
    if not theo_id:
        kq["chua_chac"].append("Không có bằng chứng nào qua bước kiểm, nên không viết câu trả lời ngắn.")
        return
    try:
        msg = goi(yeu_cau_tra_loi_ngan(kq["cau_hoi"], kq["bang_chung"]), 0.0)
    except HetTien:
        kq["chua_chac"].append("Không đủ tiền để viết câu trả lời ngắn. Bảng bằng chứng vẫn dùng được.")
        return
    except anthropic.APIError as e:
        kq["chua_chac"].append(f"Lời gọi viết câu trả lời ngắn bị lỗi {type(e).__name__}.")
        return
    data = doc_json(msg)
    if data is None:
        kq["chua_chac"].append(f"Câu trả lời ngắn không dùng được (stop_reason: {msg.stop_reason}).")
        return
    for c in data["cau"]:
        trich = []
        for i in c["bang_chung"]:   # id lạ thành trích dẫn hỏng, để kiem_y báo nguon_la thay vì lặng lẽ bỏ qua
            trich += theo_id[i]["trich_dan"] if i in theo_id else [{"nguon": i, "cau_trich": ""}]
        kq["tra_loi"].append({"bang_chung": c["bang_chung"], "kiem": kiem_y(c["noi_dung"], trich, nguon)})
