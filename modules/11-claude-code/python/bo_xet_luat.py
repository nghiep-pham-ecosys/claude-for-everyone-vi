"""Bộ xét luật quyền rút gọn, viết để HỌC. Không phải bộ xét của Claude Code.

Đúng theo docs: thứ tự deny -> ask -> allow, khớp luật đầu tiên thì dừng; gộp danh sách từ nhiều cấp settings; `*` trong
luật Bash; lệnh ghép phải được duyệt từng phần; luật Edit(...) áp cho mọi tool sửa file; tên tool mcp__...

Đơn giản hơn Claude Code ở chỗ nào: xem README, bài 2. Gặp dạng luật ngoài mô hình thì ném NgoaiMoHinh, không đoán.
File này không gọi Claude và không đọc settings của máy bạn.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

THU_TU = ("deny", "ask", "allow")
O_DUONG_DAN = {"Edit": "file_path", "Write": "file_path", "NotebookEdit": "notebook_path", "Read": "file_path"}
TOOL_SUA_FILE = {"Edit", "Write", "NotebookEdit"}
TOAN_TU = re.compile(r"&&|\|\||\|&|[;|&\n]")
KHO_HIEU = set("$`()<>{}\\")  # thay thế lệnh, chuyển hướng, biến...: mô hình không phân tích


class NgoaiMoHinh(ValueError):
    """Luật hợp lệ với Claude Code nhưng mô hình rút gọn này không biết xét."""


@dataclass(frozen=True)
class KetQua:
    quyet_dinh: str        # "deny" | "ask" | "allow" | "khong_khop"
    luat: str | None = None


def gop_luat(*cac_cap: dict[str, Any]) -> dict[str, list[str]]:
    """Gộp `permissions` của nhiều file settings: danh sách được nối, cấp này không ghi đè cấp kia."""
    return {n: [luat for cap in cac_cap for luat in cap.get("permissions", {}).get(n, [])] for n in THU_TU}


def tach_luat(luat: str) -> tuple[str, str | None]:
    """"Bash(git log *)" -> ("Bash", "git log *"); "Read" -> ("Read", None)."""
    m = re.fullmatch(r"([^()\s]+)(?:\((.*)\))?", luat, re.DOTALL)
    if not m:
        raise ValueError(f"luật sai dạng Tool hoặc Tool(mẫu): {luat!r}")
    return m.group(1), m.group(2)


def _mau_sang_regex(mau: str) -> str:
    return ".*".join(re.escape(p) for p in mau.split("*"))


def khop_ten(ten_luat: str, tool: str, nhom: str) -> bool:
    if ten_luat == tool:
        return True
    if re.fullmatch(r"mcp__(?:(?!__)[^*])+", ten_luat):  # mcp__ptn: mọi tool của server ptn
        return tool.startswith(ten_luat + "__")
    if "*" not in ten_luat:
        return False
    if nhom == "allow" and not re.fullmatch(r"mcp__[^*]+__.*", ten_luat):
        return False  # allow chỉ nhận * sau tên server cụ thể; "*" hay "mcp__*" bị bỏ qua
    return re.fullmatch(_mau_sang_regex(ten_luat), tool) is not None


def tach_lenh(lenh: str) -> tuple[list[str], bool]:
    """Tách lệnh ghép ở && || ; | |& & và xuống dòng, bỏ qua phần trong dấu nháy.

    Trả (các lệnh con, hiểu hết hay không). Không hiểu hết thì không luật allow nào được áp dụng.
    """
    phan, cur, nhay, hieu, i = [], "", "", True, 0
    while i < len(lenh):
        c = lenh[i]
        if nhay:
            nhay = "" if c == nhay else nhay
            if nhay == '"' and c in KHO_HIEU:
                hieu = False
        elif c in "'\"":
            nhay = c
        elif m := TOAN_TU.match(lenh, i):
            phan.append(cur.strip())
            cur, i = "", m.end()
            continue
        elif c in KHO_HIEU:
            hieu = False
        cur += c
        i += 1
    phan.append(cur.strip())
    return [p for p in phan if p], hieu and not nhay and all(phan)


def khop_bash(mau: str, lenh: str) -> bool:
    if re.match(r"(command|description|timeout|run_in_background)\s*:", mau):
        raise NgoaiMoHinh(f"luật theo tham số: Bash({mau})")
    if mau.endswith(":*"):
        mau = mau[:-2] + " *"
    if mau.endswith(" *") and mau.count("*") == 1 and lenh == mau[:-2]:
        return True  # "git log *" khớp cả "git log"
    return re.fullmatch(_mau_sang_regex(mau), lenh, re.DOTALL) is not None


def _trong(p: str, thu_muc: str) -> bool:
    return Path(p).is_relative_to(thu_muc)


def khop_duong_dan(mau: str, duong_dan: str, du_an: Path, nhom: str) -> bool:
    """Chỉ hiểu mẫu tính từ gốc dự án: /a/b, /a/b/** và ./a (settings của dự án, phiên mở ở gốc dự án)."""
    goc = str(du_an)
    # Đường dẫn được yêu cầu và nơi nó trỏ tới: deny/ask khớp một trong hai, allow phải khớp cả hai
    hai = [(os.path.normpath(os.path.join(goc, duong_dan)), goc), (os.path.realpath(os.path.join(goc, duong_dan)),
                                                               os.path.realpath(goc))]
    du = all if nhom == "allow" else any
    if mau == "*":
        return nhom != "allow" or all(_trong(p, g) for p, g in hai)
    than = mau.removesuffix("/**")
    if not re.match(r"/(?!/)|\./", mau) or "*" in than or than in ("", "."):
        raise NgoaiMoHinh(f"mẫu đường dẫn: {mau}")
    tuong_doi = than.removeprefix(".")[1:]  # "/data/goc" và "./data/goc" -> "data/goc"
    return du(_trong(p, os.path.join(g, tuong_doi)) for p, g in hai)


def _khop(luat: str, nhom: str, tool: str, tham_so: dict[str, Any], du_an: Path) -> bool:
    ten, mau = tach_luat(luat)
    if mau is None:
        return khop_ten(ten, tool, nhom)
    if ten.startswith("mcp__"):
        if nhom == "allow":
            return False  # luật allow cho tool MCP có phần trong ngoặc thì không khớp gì
        raise NgoaiMoHinh(f"luật theo tham số: {luat}")
    if ten == "Bash":
        if tool != "Bash":
            return False
        if mau == "*":
            return True
        lenh = tham_so["command"].strip()
        con, hieu = tach_lenh(lenh)
        if nhom == "allow":  # mọi lệnh con đều phải được duyệt; xet() lo phần nhiều luật cùng duyệt
            return hieu and len(con) == 1 and khop_bash(mau, con[0])
        return any(khop_bash(mau, c) for c in [lenh, *con])
    if ten in ("Write", "NotebookEdit", "Glob", "Grep"):
        return ten == tool and mau == "*"  # Write(duong/dan) không khớp gì: phải viết Edit(duong/dan)
    if ten == "Edit" and tool in TOOL_SUA_FILE:
        if mau == "*" and tool != "Edit":
            raise NgoaiMoHinh(f"Edit(*) với tool {tool}")
        return khop_duong_dan(mau, tham_so[O_DUONG_DAN[tool]], du_an, nhom)
    if ten == "Read" and (tool == "Read" or (nhom == "deny" and tool in ("Edit", "Write") and mau != "*")):
        return khop_duong_dan(mau, tham_so["file_path"], du_an, nhom)
    if ten in ("Edit", "Read"):
        return False
    raise NgoaiMoHinh(f"luật cho tool {ten} có phần trong ngoặc")


def xet(luat: dict[str, list[str]], tool: str, tham_so: dict[str, Any], du_an: Path) -> KetQua:
    """Luật nào quyết định lời gọi này? "khong_khop" nghĩa là chế độ quyền quyết định tiếp."""
    for nhom in THU_TU:
        for r in luat.get(nhom, []):
            if _khop(r, nhom, tool, tham_so, du_an):
                return KetQua(nhom, r)
    if tool == "Bash":  # lệnh ghép: mỗi lệnh con có thể được một luật allow khác nhau duyệt
        con, hieu = tach_lenh(tham_so["command"])
        if hieu and len(con) > 1:
            tung = [xet({"allow": luat.get("allow", [])}, "Bash", {"command": c}, du_an) for c in con]
            if all(k.quyet_dinh == "allow" for k in tung):
                return KetQua("allow", " + ".join(dict.fromkeys(k.luat for k in tung)))
    return KetQua("khong_khop")


if __name__ == "__main__":
    print("Bộ xét luật rút gọn để học. Chạy 02_quyen.py để xem nó làm việc.")
