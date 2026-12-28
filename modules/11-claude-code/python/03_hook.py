"""Module 11, bài 3 — chạy hook PreToolUse của dự án mẫu mà không cần Claude Code.

Hook là một chương trình đọc JSON từ stdin. Script này đóng vai Claude Code: chọn hook theo matcher, đưa sự kiện mẫu
vào stdin, đọc mã thoát. Phần 4 chạy một lệnh shell thật, nhưng trong bản sao tạm của dự án mẫu.

Chạy:  uv run python modules/11-claude-code/python/03_hook.py
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from du_an import DU_AN, settings, su_kien


def khop_matcher(matcher: str, tool: str) -> bool:
    """Trống hoặc "*": mọi tool. Chỉ có chữ, số, _ - dấu cách , |: danh sách tên chính xác. Còn lại: regex."""
    if matcher in ("", "*"):
        return True
    if re.fullmatch(r"[A-Za-z0-9_\-\s,|]+", matcher):
        return tool in [t.strip() for t in re.split(r"[|,]", matcher)]
    return re.search(matcher, tool) is not None  # docs: regex của JavaScript; ở đây dùng regex của Python


def chon_hook(cau_hinh: dict[str, Any], tool: str) -> list[dict[str, Any]]:
    nhom = cau_hinh.get("hooks", {}).get("PreToolUse", [])
    return [h for g in nhom if khop_matcher(g.get("matcher", ""), tool) for h in g["hooks"]]


def chay_hook(hook: dict[str, Any], dau_vao: str, du_an: Path) -> subprocess.CompletedProcess[str]:
    """Chạy dạng exec (có `args`): không qua shell. python3 được thay bằng Python đang chạy script này."""
    thay = [a.replace("${CLAUDE_PROJECT_DIR}", str(du_an)) for a in [hook["command"], *hook["args"]]]
    lenh = [sys.executable if thay[0] == "python3" else thay[0], *thay[1:]]
    return subprocess.run(lenh, input=dau_vao, capture_output=True, encoding="utf-8", check=False, cwd=du_an,
                          timeout=hook.get("timeout", 600), env={**os.environ, "CLAUDE_PROJECT_DIR": str(du_an)})


def ket_cuc(ma: int, stdout: str = "", khi_hong: str = "continue") -> str:
    """Rút gọn bảng mã thoát của PreToolUse. "đi tiếp" = hook không ý kiến, luật và chế độ quyền quyết định."""
    if ma == 2 or (ma != 0 and khi_hong == "block"):
        return "chặn"
    chu = stdout.strip()
    if not (chu.startswith("{") and chu.endswith("}")):
        return "đi tiếp"
    try:
        qd = json.loads(chu).get("hookSpecificOutput", {}).get("permissionDecision")
    except json.JSONDecodeError:
        return "chặn" if khi_hong == "block" else "đi tiếp"
    return {"deny": "chặn", "ask": "hỏi bạn", "allow": "cho chạy (luật deny và ask vẫn được xét)"}.get(qd, "đi tiếp")


def xet_su_kien(sk: dict[str, Any], du_an: Path) -> tuple[str, str]:
    """(kết cục, lý do) sau khi mọi hook khớp đã chạy."""
    for h in chon_hook(settings(du_an), sk["tool_name"]):
        r = chay_hook(h, json.dumps(sk, ensure_ascii=False), du_an)
        kc = ket_cuc(r.returncode, r.stdout, h.get("onFailure", "continue"))
        if kc != "đi tiếp":
            return kc, r.stderr.strip()
    return "đi tiếp", ""


def main() -> None:
    hook = chon_hook(settings(), "Edit")[0]
    sua = su_kien("edit")

    print("1) Edit vào số liệu gốc")
    r = chay_hook(hook, json.dumps(sua), DU_AN)
    print(f"   mã thoát {r.returncode} -> {ket_cuc(r.returncode, r.stdout, 'block')}; Claude đọc: {r.stderr.strip()}")

    print("\n2) Cùng hook, input khác")
    thu = [("file khác", {**sua, "tool_input": {**sua["tool_input"], "file_path": str(DU_AN / "thong_ke_lo.py")}}),
           ("có ..", {**sua, "tool_input": {"file_path": f"{DU_AN}/docs/../data/goc/a.csv"}}),
           ("thiếu file_path", {**sua, "tool_input": {}})]
    for nhan, sk in thu:
        r = chay_hook(hook, json.dumps(sk), DU_AN)
        print(f"   {nhan:<16} mã {r.returncode} {r.stderr.strip()}".rstrip())
    r = chay_hook(hook, "{hỏng", DU_AN)
    print(f"   {'JSON hỏng':<16} mã {r.returncode} {r.stderr.strip()}")

    print("\n3) Mã thoát nào chặn?")
    tu_choi = json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": "Số liệu gốc chỉ đọc."}})
    for nhan, tham_so in [("mã 2", (2,)), ("mã 1", (1,)), ("mã 1 + onFailure block", (1, "", "block")),
                          ("mã 0 + JSON deny", (0, tu_choi))]:
        print(f"   {nhan:<24} -> {ket_cuc(*tham_so)}")

    print("\n4) Lỗ hổng: lệnh shell ghi cùng file đó (trong bản sao tạm)")
    with tempfile.TemporaryDirectory() as tam:
        ban_sao = Path(shutil.copytree(DU_AN, Path(tam) / "du_an_mau"))
        bash = su_kien("bash", ban_sao)
        file = ban_sao / "data" / "goc" / "lo_LN-1200.csv"
        truoc = len(file.read_text("utf-8").splitlines())
        kc, _ = xet_su_kien(bash, ban_sao)
        print(f"   matcher {settings()['hooks']['PreToolUse'][0]['matcher']!r} khớp Bash? "
              f"{'có' if chon_hook(settings(), 'Bash') else 'không'} -> hook: {kc}")
        subprocess.run(bash["tool_input"]["command"], shell=True, cwd=ban_sao, check=True)
        print(f"   số dòng của file: {truoc} -> {len(file.read_text('utf-8').splitlines())}. Số liệu gốc đã bị sửa.")
    print("   Trong Claude Code thật, luật deny Edit(/data/goc/**) bắt được dạng chuyển hướng >> này,"
          "\n   nhưng không bắt được một script Python tự mở file. Bảng đầy đủ: README, bài 3.")


if __name__ == "__main__":
    main()
