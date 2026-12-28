"""Module 11, bài 2 — luật quyền: deny trước, rồi ask, rồi allow; luật chi tiết hơn không thắng.

Dùng bộ xét RÚT GỌN trong bo_xet_luat.py với settings của du_an_mau/. Không gọi Claude, không cần API key.

Chạy:  uv run python modules/11-claude-code/python/02_quyen.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bo_xet_luat import gop_luat, xet
from du_an import DU_AN, settings

# Không luật nào khớp thì chế độ quyền quyết định. Bảng này chỉ nói về lời gọi CẦN duyệt.
KHI_KHONG_KHOP = {
    "default": "hỏi bạn",
    "acceptEdits": "sửa file trong thư mục làm việc thì chạy; việc khác hỏi bạn",
    "dontAsk": "từ chối",
    "auto": "một model phân loại xét thay bạn",
    "bypassPermissions": "chạy (chỉ dùng trong máy ảo hay container cô lập)",
}


def in_ca(luat: dict[str, list[str]], tool: str, tham_so: dict[str, str], ghi_chu: str = "") -> None:
    kq = xet(luat, tool, tham_so, DU_AN)
    goi = next(iter(tham_so.values()), "")
    print(f"   {tool} {goi}".rstrip())
    print(f"      -> {kq.quyet_dinh}" + (f", do luật {kq.luat}" if kq.luat else "") + (f". {ghi_chu}" if ghi_chu else ""))


def main() -> None:
    du_an = gop_luat(settings())
    print("1) Luật của dự án mẫu")
    in_ca(du_an, "Edit", {"file_path": "data/goc/lo_LN-1200.csv"})
    in_ca(du_an, "Write", {"file_path": "data/da_xu_ly/../goc/moi.csv"}, "Luật Edit(...) áp cho mọi tool sửa file.")
    in_ca(du_an, "Edit", {"file_path": "thong_ke_lo.py"})
    in_ca(du_an, "mcp__ptn__tra_lich", {})
    in_ca(du_an, "mcp__ptn__ghi_nhat_ky", {})

    print("\n2) Luật chi tiết hơn KHÔNG mở được ngoại lệ cho luật deny rộng hơn")
    in_ca({"deny": ["Bash(git *)"], "allow": ["Bash(git log *)"]}, "Bash", {"command": "git log --oneline"})

    print("\n3) Danh sách ở các cấp settings được gộp, không ghi đè")
    cuc_bo = {"permissions": {"allow": ["Edit(/data/goc/**)"]}}  # như thể nằm trong .claude/settings.local.json
    in_ca(gop_luat(cuc_bo, settings()), "Edit", {"file_path": "data/goc/lo_LN-1200.csv"},
          "Luật allow ở settings.local.json không gỡ được deny.")

    print("\n4) Lệnh ghép: từng phần phải được duyệt")
    luat = {"allow": ["Bash(git log *)", "Bash(wc *)"], "deny": ["Bash(rm *)"]}
    for lenh in ("git log -5 | wc -l", "git log && curl https://example.com", "git log; rm -rf data"):
        in_ca(luat, "Bash", {"command": lenh})

    print("\n5) Luật Bash khớp CHỮ, không khớp ý định: không phải ranh giới bảo mật")
    for lenh in ("rm -rf data", "/bin/rm -rf data", "python3 -c \"import shutil; shutil.rmtree('data')\""):
        in_ca(luat, "Bash", {"command": lenh})

    print("\n6) Write(đường/dẫn) trông đúng nhưng không khớp gì; phải viết Edit(đường/dẫn)")
    in_ca({"deny": ["Write(/data/goc/**)"]}, "Write", {"file_path": "data/goc/moi.csv"})

    print("\n7) khong_khop: chế độ quyền quyết định")
    for che_do, viec in KHI_KHONG_KHOP.items():
        print(f"   {che_do}: {viec}")


if __name__ == "__main__":
    main()
