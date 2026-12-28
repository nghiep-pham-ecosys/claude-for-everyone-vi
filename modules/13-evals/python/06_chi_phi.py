"""Bài 6 — chi phí một lần chạy eval, tính TRƯỚC khi chạy. Đếm cả lời gọi chấm.

Giá đọc từ config/models.yaml. Input đếm bằng count_tokens; output lấy trần max_tokens (module 06). Ở mock mode số
token là quy ước 1 token = 4 ký tự, nên con số chỉ để học cách tính.

Chạy:  CLAUDE_MOCK=1 uv run python modules/13-evals/python/06_chi_phi.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bo_eval import PROMPT_A, PROMPT_B, dang_mock, doc_cau_hoi, tao_client, yeu_cau_tra_loi  # noqa: E402
from cham_claude import yeu_cau_cham  # noqa: E402
from claude_vi import ClaudeVi, load_models  # noqa: E402

SO_LUOT = 3
MTOK = 1_000_000


def uoc_tinh(client: ClaudeVi, ds: list[dict[str, Any]], prompts: list[str], so_luot: int,
             model: str | None = None) -> dict[str, Any]:
    """Số lời gọi và chi phí TỐI ĐA (USD) của một lần chạy eval, giá thường và giá Batch.

    Lời gọi chấm: lúc này chưa có câu trả lời thật, nên đếm request với câu trả lời rỗng rồi cộng max_tokens của trợ lý
    (câu trả lời dài nhất có thể). Prompt ở đây ngắn, xa ngưỡng giá prompt dài; vượt ngưỡng thì báo lỗi, không tính sai.
    """
    cfg = load_models()
    model, tran = model or client.settings.model, client.settings.max_tokens
    muc = cfg["models"][model]
    gia, dai = muc["price_per_mtok"], muc.get("long_context")

    def dem(params: dict[str, Any], them: int = 0) -> int:
        n = client.count_tokens(model=model, **params).input_tokens + them
        if dai and n > dai["over_tokens"]:
            raise ValueError(f"prompt {n} token vượt ngưỡng giá prompt dài của {model}")
        return n

    ra: dict[str, Any] = {}
    vao_tl = [dem(yeu_cau_tra_loi(c, p)) for p in prompts for c in ds]
    vao_cham = [dem(yeu_cau_cham(c, "", tc), tran) for c in ds for tc in c.get("tieu_chi", [])] * len(prompts)
    for ten, vao in (("tra_loi", vao_tl), ("cham", vao_cham)):
        n = len(vao) * so_luot
        ra[ten] = {"loi_goi": n, "usd": (sum(vao) * so_luot * gia["input"] + n * tran * gia["output"]) / MTOK}
    ra["loi_goi"] = ra["tra_loi"]["loi_goi"] + ra["cham"]["loi_goi"]
    ra["usd"] = ra["tra_loi"]["usd"] + ra["cham"]["usd"]
    ra["usd_batch"] = ra["usd"] * cfg["batch_price_multiplier"]
    return ra


def main() -> None:
    client, ds, prompts = tao_client(), doc_cau_hoi(), [PROMPT_A, PROMPT_B]
    model, tran = client.settings.model, client.settings.max_tokens
    r = uoc_tinh(client, ds, prompts, SO_LUOT)
    so_tc = sum(len(c.get("tieu_chi", [])) for c in ds)
    print(f"1) Đếm lời gọi ({model}, max_tokens={tran})")
    print(f"   trả lời: {len(ds)} câu x {SO_LUOT} lượt x {len(prompts)} prompt = {r['tra_loi']['loi_goi']}")
    print(f"   chấm:    {so_tc} (câu, tiêu chí) x {SO_LUOT} lượt x {len(prompts)} prompt = {r['cham']['loi_goi']}")
    print(f"   tổng:    {r['loi_goi']} lời gọi. Câu chấm bằng code: $0.")

    print("\n2) Chi phí tối đa" + (" (token đếm bằng mock, không phải số thật)" if dang_mock() else ""))
    print(f"   {'model':<20}{'trả lời':>10}{'chấm':>10}{'tổng':>10}{'qua Batch':>12}")
    for m, muc in load_models()["models"].items():
        if muc["status"] == "active":
            x = uoc_tinh(client, ds, prompts, SO_LUOT, m)
            print(f"   {m:<20}" + "".join(f"{'$' + format(v, '.4f'):>{w}}" for v, w in (
                (x["tra_loi"]["usd"], 10), (x["cham"]["usd"], 10), (x["usd"], 10), (x["usd_batch"], 12))))

    print("\n3) Cái gì làm con số lớn lên")
    moi_cau_mot_loi_cham = [{**c, "tieu_chi": ["du_y"]} for c in ds]
    for ten, d, n in (("bộ mẫu, 3 lượt", ds, 3), ("bộ mẫu, 10 lượt", ds, 10),
                      ("bộ 48 câu, 3 lượt", ds * 4, 3), ("mọi câu chấm bằng Claude, 3 lượt", moi_cau_mot_loi_cham, 3)):
        x = uoc_tinh(client, d, prompts, n)
        print(f"   {ten:<34}{x['loi_goi']:>5} lời gọi  tối đa ${x['usd']:.4f}  (Batch ${x['usd_batch']:.4f})")
    print("\n   Batch cần hai lô: lô trả lời xong thì mới có thứ để đưa vào lô chấm.")


if __name__ == "__main__":
    main()
