"""Module 12 — kiểm SKILL.md mà không gọi Claude: bộ kiểm của bài 2 chạy trên skill mẫu và skill cố ý sai.

Hai mức: LỖI theo chuẩn mở Agent Skills; CẢNH BÁO cho phần chỉ một nơi hiểu hoặc một nơi cấm (Claude Code, Claude API).
Bộ kiểm chỉ xem định dạng. Nó không biết mô tả có đủ rõ để Claude chọn đúng skill hay không: xem skill `mo-ta-mo-ho`.

Chạy:  uv run python modules/12-agent-skills/python/02_kiem_skill.py                  (các skill mẫu của module)
       uv run python modules/12-agent-skills/python/02_kiem_skill.py <thư mục skill>   (skill của bạn; mã thoát 1 nếu có lỗi)
       CHAM=exercises uv run python modules/12-agent-skills/python/02_kiem_skill.py   (dùng bài 1 và 2 bạn viết)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chung import SKILL_MAU, SKILL_SAI, cac_skill, hien, nap_bai  # noqa: E402

BO_KIEM = nap_bai("bai2_kiem_skill", bai_cua_ban=True)


def in_ket_qua(thu_muc: Path) -> int:
    """In phát hiện của một skill, trả số lỗi (không tính cảnh báo)."""
    kq = BO_KIEM.kiem_skill(thu_muc)
    print(f"\n{Path(thu_muc).resolve().name}: {len(kq)} phát hiện" if kq else
          f"\n{Path(thu_muc).resolve().name}: không thấy gì về định dạng")
    for p in kq:
        print(f"   [{p.muc}] ({p.noi}) {p.ma}: {hien(p.loi_nhan)}")
    return sum(p.muc == BO_KIEM.LOI for p in kq)


def main(argv: list[str]) -> int:
    if argv:
        return 1 if sum(in_ket_qua(Path(a)) for a in argv) else 0
    print("== Skill mẫu ==")
    for s in cac_skill(SKILL_MAU):
        in_ket_qua(s)
    print("\n== Skill CỐ Ý SAI ==")
    for s in cac_skill(SKILL_SAI):
        in_ket_qua(s)
    print("\n`mo-ta-mo-ho` qua bộ kiểm dù mô tả dở. Định dạng đúng chưa phải là skill tốt: còn cần câu thử (bài 5).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
