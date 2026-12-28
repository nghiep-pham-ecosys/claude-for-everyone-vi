"""Module 12 — nạp dần, tự viết lại bằng tool thường.

Đây là MÔ HÌNH ĐỂ HIỂU, không phải cách Claude API hay Claude Code nạp skill. Claude Code đưa SKILL.md từ đĩa vào
hội thoại; trên API, Claude đọc file đó bằng bash trong container. Ở đây, hai tool thường làm việc đó để bạn thấy
từng tầng đi vào ngữ cảnh lúc nào:
    tầng 1  tên + mô tả của mọi skill   -> nằm sẵn trong `system`
    tầng 2  thân SKILL.md               -> tool doc_skill trả về, khi Claude chọn skill
    tầng 3  file kèm                    -> tool doc_file trả về, khi việc cần tới nó

Hai điều mock KHÔNG cho thấy:
- Claude có chọn đúng skill hay không. Mock luôn lấy giá trị đầu của `enum`, nên script xếp skill cần dùng lên đầu.
- Số token thật. Mock ước tính 1 token ≈ 4 ký tự JSON. Chỉ so các dòng với nhau, đừng dùng con số.

Chạy:  CLAUDE_MOCK=1 uv run python modules/12-agent-skills/python/03_nap_dan.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chung import SKILL_MAU, cac_skill, nap_bai  # noqa: E402
from claude_vi import ClaudeVi, Settings, estimate_cost_usd, text_of  # noqa: E402
from claude_vi.mock import MockAnthropic  # noqa: E402

TOI_DA_LUOT = 5
CAU_HOI = "Lập phiếu lấy mẫu cho điểm SX03 ngày 12/10/2026, hai chai."
doc_frontmatter = nap_bai("bai1_doc_frontmatter").doc_frontmatter


def tao_claude(settings: Settings | None = None) -> ClaudeVi:
    """Ở mock mode: mỗi lượt mock gọi MỘT tool chưa có kết quả (như module 08 và 10)."""
    s = settings or Settings.from_env()
    return ClaudeVi(settings=s, client=MockAnthropic(multi_step=True)) if s.mock else ClaudeVi(settings=s)


def nap_kho(goc: Path = SKILL_MAU, len_dau: str = "phieu-lay-mau") -> dict[str, dict[str, Any]]:
    """{tên: {"mo_ta", "than", "file_kem": {đường dẫn: nội dung}}}. Chỉ file .md: script thì để chạy, không để đọc."""
    kho = {}
    for d in sorted(cac_skill(goc), key=lambda p: (p.name != len_dau, p.name)):
        truong, than = doc_frontmatter((d / "SKILL.md").read_text("utf-8"))
        kem = {f"{d.name}/{f.relative_to(d).as_posix()}": f.read_text("utf-8")
               for f in sorted(d.rglob("*.md")) if f.name != "SKILL.md"}
        kho[truong["name"]] = {"mo_ta": truong["description"], "than": than.strip(), "file_kem": kem}
    return kho


def request_dau(kho: dict[str, dict[str, Any]], cau_hoi: str) -> dict[str, Any]:
    """Tầng 1: `system` chỉ có tên và mô tả; hai tool để lấy tầng 2 và 3."""
    danh_sach = "\n".join(f"- {ten}: {s['mo_ta']}" for ten, s in kho.items())
    file_kem = [f for s in kho.values() for f in s["file_kem"]]

    def tool(ten: str, mo_ta: str, tham_so: str, gia_tri: list[str]) -> dict[str, Any]:
        return {"name": ten, "description": mo_ta, "input_schema": {
            "type": "object", "properties": {tham_so: {"type": "string", "enum": gia_tri}},
            "required": [tham_so], "additionalProperties": False}}

    return {
        "system": "Bạn là trợ lý phòng thí nghiệm. Khi việc khớp mô tả của một skill dưới đây, gọi doc_skill để đọc "
                  f"chỉ dẫn trước khi làm. Các skill:\n{danh_sach}",
        "tools": [
            tool("doc_skill", "Trả về chỉ dẫn đầy đủ của một skill. Gọi khi yêu cầu khớp mô tả của skill đó.",
                 "ten", list(kho)),
            tool("doc_file", "Trả về một file kèm của skill. Chỉ gọi khi chỉ dẫn của skill bảo đọc file đó.",
                 "duong_dan", file_kem),
        ],
        "messages": [{"role": "user", "content": cau_hoi}],
    }


def chay_tool(kho: dict[str, dict[str, Any]], ten: str, vao: dict[str, Any]) -> tuple[str, bool]:
    """(nội dung, có lỗi). Tra trong kho đã nạp: không bao giờ mở một đường dẫn do model đưa."""
    if ten == "doc_skill" and vao.get("ten") in kho:
        return kho[vao["ten"]]["than"], False
    file_kem = {k: v for s in kho.values() for k, v in s["file_kem"].items()}
    if ten == "doc_file" and vao.get("duong_dan") in file_kem:
        return file_kem[vao["duong_dan"]], False
    return f"Không có {ten}({vao}). Skill: {', '.join(kho)}. File kèm: {', '.join(file_kem)}.", True


def nap_dan(claude: ClaudeVi, kho: dict[str, dict[str, Any]], cau_hoi: str) -> dict[str, Any]:
    """Vòng lặp tool của module 03, thêm việc đếm token input trước mỗi lượt gọi."""
    req = request_dau(kho, cau_hoi)
    cac_tang = [("tên + mô tả của mọi skill", claude.count_tokens(**req).input_tokens)]
    usd, msg = 0.0, None
    for _ in range(TOI_DA_LUOT):
        msg = claude.create(**req)
        usd += estimate_cost_usd(msg)
        req["messages"].append({"role": "assistant", "content": msg.content})  # giữ nguyên block thinking
        goi = [b for b in msg.content if b.type == "tool_use"]
        if msg.stop_reason != "tool_use":
            break
        ket_qua = []
        for b in goi:
            noi_dung, loi = chay_tool(kho, b.name, b.input)
            ket_qua.append({"type": "tool_result", "tool_use_id": b.id, "content": noi_dung, "is_error": loi})
        req["messages"].append({"role": "user", "content": ket_qua})
        nhan = " và ".join(f"{b.name}({next(iter(b.input.values()), '')})" for b in goi)
        cac_tang.append((f"+ {nhan}", claude.count_tokens(**req).input_tokens))
    return {"cac_tang": cac_tang, "tra_loi": text_of(msg), "stop_reason": msg.stop_reason, "usd": usd}


def nap_het(claude: ClaudeVi, kho: dict[str, dict[str, Any]], cau_hoi: str) -> int:
    """Token input nếu nhét mọi thân skill và mọi file kèm vào `system` ngay từ đầu, không cần tool."""
    tat_ca = "\n\n".join(x for s in kho.values() for x in (s["mo_ta"], s["than"], *s["file_kem"].values()))
    return claude.count_tokens(system=tat_ca, messages=[{"role": "user", "content": cau_hoi}]).input_tokens


def main() -> None:
    claude, kho = tao_claude(), nap_kho()
    nguon = "ước tính của mock, không phải tokenizer thật" if claude.mock else "count_tokens của API"
    print(f"Kho có {len(kho)} skill. Câu hỏi: {CAU_HOI}\n\nToken input sau từng tầng ({nguon}):")
    kq = nap_dan(claude, kho, CAU_HOI)
    truoc = 0
    for ten, n in kq["cac_tang"]:
        print(f"   {n:>5}  (+{n - truoc})  {ten}")
        truoc = n
    het = nap_het(claude, kho, CAU_HOI)
    print(f"   {het:>5}  so sánh: nạp hết mọi skill và file kèm ngay từ đầu")
    print(f"\nCâu trả lời ({kq['stop_reason']}): {' '.join(kq['tra_loi'].split())[:100]}")
    print(f"Chi phí ước tính: ${kq['usd']:.6f}")
    if truoc > het:
        print("\nKho nhỏ thì nạp dần còn TỐN HƠN: hai tool và các lượt gọi cũng là token.")
    print("Lợi ích đến khi kho lớn lên, vì mỗi skill thêm vào chỉ tốn tầng 1 cho tới khi được chọn:")
    lon = {**kho, **{f"skill-{i:02d}": kho["bao-quan-mau"] for i in range(1, 28)}}
    dau = claude.count_tokens(**request_dau(lon, CAU_HOI)).input_tokens
    print(f"   {len(lon)} skill: tầng 1 là {dau} token, nạp hết là {nap_het(claude, lon, CAU_HOI)} token")
    print("Đây là mô hình tự viết bằng tool thường, không phải cách API nạp skill. Mock không cho biết Claude có chọn đúng skill.")


if __name__ == "__main__":
    main()
