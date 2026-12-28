"""Module 12 — script đi kèm skill: chỉ OUTPUT vào ngữ cảnh, mã nguồn thì không.

Script này đóng vai nơi chạy skill: gọi scripts/kiem_nhan.py của skill `phieu-lay-mau` như một process con, đúng
như SKILL.md dặn, rồi cho thấy phần chữ mà Claude sẽ nhận. Chạy trên máy bạn, không gọi Claude, không cần mạng.

Chạy:  uv run python modules/12-agent-skills/python/04_script_kem.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chung import SKILL_MAU  # noqa: E402

SKILL = SKILL_MAU / "phieu-lay-mau"
SCRIPT = "scripts/kiem_nhan.py"
HAN_GIAY = 30  # script chạy xong trong chưa tới một giây; hạn này chỉ để không treo mãi

LUOT = [
    ("Nhãn đúng", ["SX03-20261012-01", "SX03-20261012-02"]),
    ("Nhãn sai: Claude đọc gợi ý, sửa, rồi chạy lại", ["SX03-12102026-01", "SX03-20260231-02", "sx03-20261012-3"]),
    ("Gọi thiếu tham số", []),
]


def chay(nhan: list[str]) -> subprocess.CompletedProcess[str]:
    """Truyền tham số thành danh sách, không ghép chuỗi lệnh: nhãn có ký tự lạ cũng không thành lệnh khác."""
    return subprocess.run([sys.executable, SCRIPT, *nhan], cwd=SKILL, capture_output=True, text=True,
                          encoding="utf-8", timeout=HAN_GIAY, check=False)


def main() -> None:
    dai_nhat = 0
    for ten, nhan in LUOT:
        kq = chay(nhan)
        ra = kq.stdout + kq.stderr
        dai_nhat = max(dai_nhat, len(ra))
        print(f"{ten} (mã thoát {kq.returncode}):")
        print("".join(f"   {d}\n" for d in ra.splitlines()))
    nguon = len((SKILL / SCRIPT).read_text("utf-8"))
    print(f"Vào ngữ cảnh: nhiều nhất {dai_nhat} ký tự output mỗi lần chạy. Ở lại trên đĩa: {nguon} ký tự mã nguồn.")
    print("Nếu SKILL.md bảo ĐỌC script thay vì CHẠY, cả mã nguồn sẽ vào ngữ cảnh. Vì vậy hãy viết rõ một trong hai.")


if __name__ == "__main__":
    main()
