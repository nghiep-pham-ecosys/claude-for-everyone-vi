"""Bài 3 — đọc kết quả của server tool tìm web: truy vấn, kết quả, trích dẫn, lỗi, danh sách rỗng, pause_turn.

Script này LUÔN dùng mock, kể cả khi có API key: các trang example.org ở đây không có thật.

Chạy:  uv run python modules/15-nghien-cuu/python/03_tim_web.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from phong_nc import VIET_TAY, tao_client, web_mau  # noqa: E402
from tro_ly import doc_ket_qua_web  # noqa: E402

from claude_vi import ClaudeVi, estimate_cost_usd, load_models  # noqa: E402

CAU = "Bao lâu thì thay nắp cảm biến của điện cực quang?"
TIM_WEB = {"type": "web_search_20250305", "name": "web_search", "max_uses": 3}


def hoi_web(client: ClaudeVi, cau: str, tool: dict[str, Any], toi_da_tam_dung: int = 3) -> list[Any]:
    """Mọi response của một lượt, theo thứ tự. pause_turn: gửi lại nguyên response, cùng tools, không thêm lượt user."""
    messages: list[dict[str, Any]] = [{"role": "user", "content": cau}]
    msgs: list[Any] = []
    while True:
        msg = client.create(messages=messages, tools=[tool])
        msgs.append(msg)
        if msg.stop_reason != "pause_turn" or len(msgs) > toi_da_tam_dung:
            return msgs
        messages = [*messages, {"role": "assistant", "content": msg.content}]


def hien_thi(doc: dict[str, Any]) -> str:
    """Bản cho người dùng cuối: ý nào có nguồn thì kèm số, cuối bài là tiêu đề và link gốc."""
    link: dict[str, str] = {}
    dong = []
    for x in doc["cac_y"]:
        for t in x["trich_dan"]:
            link.setdefault(t["nguon"], t["title"] or t["nguon"])
        so = "".join(f"[{list(link).index(t['nguon']) + 1}]" for t in x["trich_dan"])
        dong.append(f"{x['y']} {so}".strip())
    return "\n".join([*dong, *(f"[{i}] {title} — {url}" for i, (url, title) in enumerate(link.items(), 1))])


def _in(doc: dict[str, Any]) -> None:
    for t in doc["lan_tim"]:
        ma = f" ({t['ma_loi']})" if t["ma_loi"] else ""
        print(f"   truy vấn {t['truy_van']!r}: {t['trang_thai']}{ma}")
        for r in t["ket_qua"]:
            print(f"      {r['title']}\n         {r['url']} (cập nhật: {r['page_age'] or 'không rõ'})")
    print(f"   lượt tính phí: {doc['tinh_phi']} | xong: {doc['xong']}")


def main() -> None:
    w = web_mau()
    print(VIET_TAY)
    print("Script này luôn chạy trên kết quả mẫu, không ra mạng.")

    print("\n1) Một response có kết quả")
    msgs = hoi_web(tao_client(web=[{"tim": [{"query": "thay nắp điện cực quang", "ket_qua": [w["bao_duong"], w["quang_cao"]]}]}],
                              tra_loi=["Các trang tìm được nói khác nhau."], luon_mau=True), CAU, TIM_WEB)
    print("   các block:", ", ".join(b.type for b in msgs[0].content))
    doc = doc_ket_qua_web(*msgs)
    _in(doc)
    print("   Bản cho người dùng, luôn kèm link gốc:\n      " + hien_thi(doc).replace("\n", "\n      "))
    print("   Trang thứ hai là quảng cáo. Trích dẫn của nó vẫn đúng nguyên văn.")

    print("\n2) Lỗi và danh sách rỗng: cả hai đều về với HTTP 200")
    for ten, tim in (("lỗi", "unavailable"), ("rỗng", [])):
        print(f"   [{ten}]")
        _in(doc_ket_qua_web(*hoi_web(tao_client(web=[tim], luon_mau=True), CAU, TIM_WEB)))
    print("   Lỗi: CHƯA BIẾT, tìm lại sau. Rỗng: đã tìm, không có gì khớp truy vấn đó.")

    print("\n3) pause_turn: hai lần tạm dừng rồi mới xong")
    kich_ban = [{"tim": [{"query": "điện cực quang", "ket_qua": [w["bao_duong"]]}], "tam_dung": True},
                {"tim": [{"query": "lau nắp cảm biến", "ket_qua": [w["chen_lenh"]]}], "tam_dung": "cho"},
                {"tim": []}]
    msgs = hoi_web(tao_client(web=kich_ban, luon_mau=True), CAU, TIM_WEB)
    for i, m in enumerate(msgs, 1):
        print(f"   response {i}: {m.stop_reason:<11} block cuối: {m.content[-1].type}")
    _in(doc_ket_qua_web(*msgs))
    print("   Kết quả của truy vấn thứ hai về ở response SAU lời gọi của nó: ghép bằng tool_use_id, không theo vị trí.")

    print("\n4) max_uses đếm cả lượt lỗi; allowed_domains lọc trước khi Claude thấy")
    tool = {**TIM_WEB, "max_uses": 2, "allowed_domains": ["example.org"]}
    kich_ban = [{"tim": [{"query": "thay nắp", "loi": "too_many_requests"},
                         {"query": "thay nắp cảm biến", "ket_qua": [w["bao_duong"], w["quang_cao"]]},
                         {"query": "nắp siêu bền", "ket_qua": [w["quang_cao"]]}]}]
    msgs = hoi_web(tao_client(web=kich_ban, luon_mau=True), CAU, tool)
    _in(doc_ket_qua_web(*msgs))

    phi = load_models()["web_search_price_per_1000"] / 1000
    usd = sum(map(estimate_cost_usd, msgs))
    print(f"\n5) Phí: ${phi:.2f} mỗi lượt tìm, cộng tiền token. Lượt vừa rồi khoảng ${usd:.4f}, trong đó"
          f" {phi * msgs[0].usage.server_tool_use.web_search_requests / usd:.1%} là phí tìm (token của mock, không phải số thật).")


if __name__ == "__main__":
    main()
