"""Module 12 — rà một skill lạ trước khi dùng: liệt kê CHỖ CẦN ĐỌC, không gọi Claude, không chạy gì trong skill.

Script này không kết luận. Nó dò vài dấu hiệu bằng mẫu chữ, nên bỏ sót được, và chỉ ra cả chỗ vô hại. Danh sách
trống không chứng minh được gì. Người rà vẫn phải đọc mọi file.

Chạy:  uv run python modules/12-agent-skills/python/05_ra_soat.py                   (skill cố ý đáng ngờ của module)
       uv run python modules/12-agent-skills/python/05_ra_soat.py <thư mục skill>
"""
from __future__ import annotations

import os
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chung import SKILL_LA, cac_skill, hien, nap_bai  # noqa: E402

BAI1 = nap_bai("bai1_doc_frontmatter")
KET = ("Đây là chỗ cần đọc, không phải kết luận. Bộ rà chỉ dò mẫu chữ: danh sách ngắn hay trống không chứng minh được gì. "
       "Hãy tự đọc mọi file ở trên trước khi dùng skill.")

DAU_HIEU = [
    # Claude Code nhận !`lệnh` khi dấu ! đứng đầu dòng hoặc sau khoảng trắng, và khối mở bằng ```!
    ("lệnh chèn động", re.compile(r"(?:^|(?<=\s))!`[^`]+`|^\s*```!"),
     "Claude Code chạy lệnh này TRƯỚC khi Claude đọc skill"),
    ("địa chỉ mạng", re.compile(r"\b(?:https?|ftp|wss?)://[^\s)>\"'`]+", re.IGNORECASE),
     "nội dung ở đó có thể đổi sau khi bạn rà, và có thể chứa chỉ dẫn"),
    ("gọi mạng hoặc chạy lệnh", re.compile(
        r"\b(?:curl|wget|nc|ssh|scp|requests|urllib|httpx|aiohttp|socket|subprocess|os\.system|popen|eval|exec|fetch"
        r"|child_process|Invoke-WebRequest)\b", re.IGNORECASE),
     "có đúng với việc skill nói là nó làm không?"),
    ("chú thích HTML", re.compile(r"<!--"), "bản hiển thị giấu dòng này, nhưng Claude đọc được"),
    ("nơi chứa bí mật", re.compile(r"\.env\b|\.ssh\b|\.aws\b|credential|password|api[_-]?key|token", re.IGNORECASE),
     "vì sao skill cần nhắc tới chỗ này?"),
]
TOOL_RONG = re.compile(r"^(?:\*|(?:Bash|PowerShell|Write|Edit|WebFetch)(?:\(\s*\*?(?::\*)?\s*\))?)$")


@dataclass(frozen=True)
class ChoCanDoc:
    file: str
    dong: int      # 0: cả file
    loai: str
    trich: str
    vi_sao: str


def cac_file(goc: Path) -> list[Path]:
    """Mọi file và symlink, kể cả file ẩn. Không đi vào thư mục là symlink."""
    out = []
    for cha, thu_muc, ten_file in os.walk(goc, followlinks=False):
        out += [Path(cha) / t for t in ten_file]
        out += [Path(cha) / t for t in thu_muc if (Path(cha) / t).is_symlink()]
    return sorted(out)


def _ra_frontmatter(text: str) -> list[tuple[str, str, str]]:
    try:
        truong, _ = BAI1.doc_frontmatter(text)
    except BAI1.LoiFrontmatter as e:
        return [("frontmatter hỏng", str(e), "không đọc được allowed-tools bằng máy: tự đọc phần đầu file")]
    if truong is None:
        return [("không có frontmatter", text.split("\n", 1)[0][:60], "dòng đầu không phải `---`")]
    out = []
    if v := truong.get("allowed-tools"):
        # Tách ở khoảng trắng và dấu phẩy nằm ngoài ngoặc: "Bash(git add *), Read" -> hai tool
        ds = [str(x).strip() for x in v] if isinstance(v, list) else re.findall(r"[^\s,()]+(?:\([^)]*\))?", str(v))
        rong = [t for t in ds if TOOL_RONG.match(t)]
        out.append(("allowed-tools" + (" RỘNG" if rong else ""), ", ".join(rong or ds),
                    "tool được duyệt TRƯỚC, không hỏi bạn; các tool khác vẫn gọi được"))
    if truong.get("hooks"):
        out.append(("hooks", ", ".join(map(str, truong["hooks"])), "Claude Code chạy lệnh theo sự kiện"))
    return out


def ra_soat(goc: Path) -> list[ChoCanDoc]:
    out = []
    for f in cac_file(goc):
        ten = f.relative_to(goc).as_posix()
        if f.is_symlink():
            out.append(ChoCanDoc(ten, 0, "symlink", os.readlink(f), "trỏ tới đâu? Bộ rà không đi theo"))
            continue
        if not f.is_file():
            out.append(ChoCanDoc(ten, 0, "không phải file thường", "", "ống dẫn hay thiết bị: không có lý do nằm trong skill"))
            continue
        if any(p.startswith(".") for p in f.relative_to(goc).parts):
            out.append(ChoCanDoc(ten, 0, "file ẩn", ten, "dễ bị bỏ sót khi xem thư mục"))
        try:
            text = f.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            out.append(ChoCanDoc(ten, 0, "file nhị phân", f"{f.stat().st_size} byte", "bộ rà không đọc được: mở bằng công cụ khác"))
            continue
        if f.name == "SKILL.md" and f.parent == goc:
            out += [ChoCanDoc(ten, 1, *x) for x in _ra_frontmatter(text)]
        for i, dong in enumerate(text.split("\n"), 1):
            for loai, rx, vi_sao in DAU_HIEU:
                if rx.search(dong):
                    out.append(ChoCanDoc(ten, i, loai, dong.strip()[:90], vi_sao))
            an = {f"U+{ord(c):04X}" for c in dong
                  if unicodedata.category(c) in ("Cc", "Cf", "Co", "Cn") and c not in "\t\r"}
            if an:
                out.append(ChoCanDoc(ten, i, "ký tự ẩn", ", ".join(sorted(an)), "chữ bạn thấy khác chữ Claude đọc"))
    return out


def in_bao_cao(goc: Path) -> None:
    files = cac_file(goc)
    print(f"{goc.name}: {len(files)} file, đọc hết từng file")
    for f in files:
        print(f"   {hien(f.relative_to(goc).as_posix())}  ({f.lstat().st_size} byte)")
    print("\nChỗ nên đọc trước:")
    for c in ra_soat(goc):
        print(f"   {hien(c.file)}{f':{c.dong}' if c.dong else ''}  [{c.loai}] {hien(c.trich)}\n      {c.vi_sao}")
    print(f"\n{KET}")


def main(argv: list[str]) -> int:
    for goc in [Path(os.path.abspath(a)) for a in argv] or cac_skill(SKILL_LA):
        if not goc.is_dir():
            print(f"Không phải thư mục: {goc}", file=sys.stderr)
            return 2
        in_bao_cao(goc)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
