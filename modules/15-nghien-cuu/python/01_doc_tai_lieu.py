"""Bài 1 — đọc nhiều tài liệu có trích dẫn: lập bảng bằng chứng trước, tổng hợp sau.

Lời gọi 1 bật citations trên cả ba báo cáo. Lời gọi 2 nhận bảng bằng chứng và trả JSON. Hai lời gọi, vì citations và
output_config.format không dùng chung trong một request.

Chạy:  CLAUDE_MOCK=1 uv run python modules/15-nghien-cuu/python/01_doc_tai_lieu.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from phong_nc import CAU_HOI, VIET_TAY, dang_mock, doc_bao_cao, tao_client  # noqa: E402
from tro_ly import cho_khac_so, doc_json, kiem_y  # noqa: E402

from claude_vi import ClaudeVi, estimate_cost_usd  # noqa: E402

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["tong_hop", "khong_noi"], "properties": {
    "tong_hop": {"type": "array", "items": {
        "type": "object", "additionalProperties": False, "required": ["y", "bang_chung"], "properties": {
            "y": {"type": "string"}, "bang_chung": {"type": "array", "items": {"type": "string"}}}}},
    "khong_noi": {"type": "array", "items": {"type": "string"}}}}


def yeu_cau_bang_chung(bao_cao: dict[str, str], cau_hoi: str) -> dict[str, Any]:
    """Citations phải bật cho TẤT CẢ document trong request, hoặc không cái nào."""
    tai_lieu = [{"type": "document", "title": ten, "source": {"type": "text", "media_type": "text/plain", "data": text},
                 "citations": {"enabled": True}} for ten, text in bao_cao.items()]
    return {"system": "Liệt kê các ý trong tài liệu giúp trả lời câu hỏi. Mỗi ý một câu, có trích dẫn. Chưa kết luận. "
                      "Tài liệu không nói thì ghi là không nói.",
            "messages": [{"role": "user", "content": [*tai_lieu, {"type": "text", "text": cau_hoi}]}]}


def lap_bang(msg: Any, bao_cao: dict[str, str]) -> list[dict[str, Any]]:
    """Bảng bằng chứng: ý, tài liệu, câu gốc, vị trí. Vị trí được đối chiếu lại với file thật."""
    if msg.stop_reason != "end_turn":
        raise ValueError(f"Lượt trích dẫn chưa xong: stop_reason={msg.stop_reason}")
    ten = list(bao_cao)
    nguon = {"tai_lieu": bao_cao, "web": {}, "mien": []}
    bang = []
    for b in msg.content:
        if b.type != "text" or not any(x.isalnum() for x in b.text):
            continue
        trich = [{"nguon": ten[c.document_index], "cau_trich": c.cited_text, "tu": c.start_char_index,
                  "den": c.end_char_index} for c in b.citations or [] if c.type == "char_location"]
        for t in trich:
            t["dung_cho"] = bao_cao[t["nguon"]][t["tu"]:t["den"]] == t["cau_trich"]
        bang.append({"id": f"E{len(bang) + 1}", "cau_hoi_con": "bảo dưỡng" if "nắp" in b.text.lower() else "khác",
                     "y": b.text.strip(), "trich_dan": trich, "kiem": kiem_y(b.text.strip(), trich, nguon)})
    return bang


def yeu_cau_tong_hop(bang: list[dict[str, Any]], cau_hoi: str) -> dict[str, Any]:
    """Chỉ gửi bảng, không gửi lại tài liệu: câu nào không có dòng bằng chứng thì không có chỗ mà bám."""
    dong = [{"id": d["id"], "y": d["y"], "nguon": [t["nguon"] for t in d["trich_dan"]]} for d in bang if d["trich_dan"]]
    return {"system": "Tổng hợp từ bảng bằng chứng. Mỗi ý ghi id các dòng đã dùng. Hai nguồn mâu thuẫn thì nêu cả hai "
                      "kèm nguồn, không lấy trung bình. khong_noi: phần của câu hỏi mà bảng không trả lời được.",
            "messages": [{"role": "user", "content": json.dumps({"cau_hoi": cau_hoi, "bang": dong}, ensure_ascii=False)}],
            "output_config": {"format": {"type": "json_schema", "schema": SCHEMA}}}


# Mock không tổng hợp được: câu này do khoá học viết, dựa trên đúng các dòng mà mock trích ra
TONG_HOP_MAU = {
    "tong_hop": [
        {"y": "So với chuẩn độ, điện cực quang sai khác trung bình 0,12 mg/L ở hồ và 0,21 mg/L ở kênh nhiều rong.",
         "bang_chung": ["E3", "E7"]},
        {"y": "Hai báo cáo không khớp về chu kỳ thay nắp: 12 tháng ở hồ trong, 6 tháng ở kênh nhiều rong.",
         "bang_chung": ["E4", "E9"]}],
    "khong_noi": ["Báo cáo 3 chỉ thử trong phòng và không nêu khi nào phải thay nắp."]}


def main() -> None:
    bao_cao = doc_bao_cao()
    client: ClaudeVi = tao_client(tra_loi=[None, json.dumps(TONG_HOP_MAU, ensure_ascii=False)])
    if dang_mock():
        print(VIET_TAY)

    print("\n1) Bảng bằng chứng (lời gọi có citations)")
    msg = client.create(**yeu_cau_bang_chung(bao_cao, CAU_HOI))
    bang = lap_bang(msg, bao_cao)
    for d in bang:
        for t in d["trich_dan"]:
            print(f"   {d['id']:<4}{t['nguon']:<17}ký tự {t['tu']}–{t['den']} {'đúng chỗ' if t['dung_cho'] else 'LỆCH'}  {d['y']}")
        if not d["trich_dan"]:
            print(f"   {d['id']:<4}{'KHÔNG CÓ NGUỒN':<17}{d['y']}")

    print("\n2) Chỗ hai tài liệu khác số (code tìm, trước khi nhờ Claude tổng hợp)")
    for x in cho_khac_so([d for d in bang if d["cau_hoi_con"] == "bảo dưỡng"]):
        print(f"   {x['don_vi']}: " + "; ".join(f"{n} ghi {', '.join(map(str, so))}" for n, so in x["nguon"].items()))

    print("\n3) Tổng hợp từ bảng (lời gọi có output_config.format, không có citations)")
    msg2 = client.create(**yeu_cau_tong_hop(bang, CAU_HOI))
    data = doc_json(msg2)
    if data is None:
        print(f"   Không dùng được: stop_reason={msg2.stop_reason}")
        return
    theo_id = {d["id"]: d for d in bang}
    for c in data["tong_hop"]:
        trich = [t for i in c["bang_chung"] for t in theo_id.get(i, {"trich_dan": []})["trich_dan"]]
        kq = kiem_y(c["y"], trich, {"tai_lieu": bao_cao, "web": {}, "mien": []})
        print(f"   - {c['y']} [{', '.join(c['bang_chung'])}] -> {'qua' if kq['qua'] else kq['loi']}")
    print("   Tài liệu không nói:", "; ".join(data["khong_noi"]) or "(không có)")
    print(f"\nHai lời gọi, ước tính theo usage: ${estimate_cost_usd(msg) + estimate_cost_usd(msg2):.6f}")


if __name__ == "__main__":
    main()
