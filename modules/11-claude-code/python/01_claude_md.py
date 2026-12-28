"""Module 11, bài 1 — soát một file CLAUDE.md: độ dài, link nhúng @ hỏng, câu mơ hồ.

Con số 200 dòng, tối đa 4 bước nhúng và luật "bỏ qua @ trong code" lấy từ docs. Danh sách câu mơ hồ là của
khoá học, không phải của Claude Code. Không gọi Claude, không cần API key.

Chạy:  uv run python modules/11-claude-code/python/01_claude_md.py
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from du_an import DATA, DU_AN

NEN_DUOI = 200  # docs Memory: nên dưới 200 dòng mỗi file
TOI_DA_BUOC = 4  # docs Memory: nhúng đệ quy tối đa 4 bước
MO_HO = ("sạch đẹp", "cẩn thận", "kiểm tra kỹ", "hợp lý", "gọn gàng", "khi cần", "khi không cần thiết", "nếu có thể")
NHUNG = re.compile(r"(?:^|(?<=\s))@((?:\\ |\S)+)")


@dataclass
class BaoCao:
    so_dong: int
    so_dong_ca_nhung: int = 0
    nhung: list[str] = field(default_factory=list)
    hong: list[str] = field(default_factory=list)
    ngoai_du_an: list[str] = field(default_factory=list)
    mo_ho: list[tuple[int, str]] = field(default_factory=list)


def bo_code(chu: str) -> str:
    """Bỏ khối code và `code`: @ trong đó không phải link nhúng."""
    chu = re.sub(r"^(```|~~~).*?^\1", "", chu, flags=re.MULTILINE | re.DOTALL)
    return re.sub(r"(`+).+?\1", "", chu)


def tim_nhung(chu: str) -> list[str]:
    # Bỏ dấu câu dính ở cuối đường dẫn là quy ước của script này
    return [m.replace("\\ ", " ").rstrip(".,;:)") for m in NHUNG.findall(bo_code(chu))]


def soat(file: Path, du_an: Path) -> BaoCao:
    chu = file.read_text("utf-8")
    bc = BaoCao(so_dong=len(chu.splitlines()))
    bc.mo_ho = [(i, cum) for i, dong in enumerate(chu.splitlines(), 1) for cum in MO_HO if cum in dong.lower()]
    da_doc: set[Path] = set()

    def doc(f: Path, noi_dung: str, buoc: int) -> None:
        da_doc.add(f.resolve())
        bc.so_dong_ca_nhung += len(noi_dung.splitlines())
        for link in tim_nhung(noi_dung):
            dich = (f.parent / Path(link).expanduser()).resolve()  # tương đối thì tính từ file chứa link
            if not dich.is_relative_to(du_an.resolve()):
                bc.ngoai_du_an.append(link)  # chỉ báo, không mở file ngoài dự án
            elif not dich.is_file():
                bc.hong.append(link)
            elif dich not in da_doc and buoc < TOI_DA_BUOC:
                bc.nhung.append(link)
                doc(dich, dich.read_text("utf-8"), buoc + 1)

    # File mẫu "trước khi sửa" nằm ngoài dự án mẫu, nhưng được soát như thể nó là CLAUDE.md ở gốc dự án
    doc(du_an / "CLAUDE.md", chu, 0)
    return bc


def in_bao_cao(nhan: str, bc: BaoCao) -> None:
    print(nhan)
    print(f"   số dòng: {bc.so_dong} (docs khuyên dưới {NEN_DUOI}); tính cả file nhúng: {bc.so_dong_ca_nhung}")
    print(f"   link nhúng đọc được: {bc.nhung or 'không có'}")
    print(f"   link nhúng hỏng: {bc.hong or 'không có'}")
    if bc.ngoai_du_an:
        print(f"   link ra ngoài dự án (Claude Code hỏi duyệt lần đầu): {bc.ngoai_du_an}")
    for dong, cum in bc.mo_ho:
        print(f"   dòng {dong}: \"{cum}\" không kiểm chứng được")
    print()


def main() -> None:
    in_bao_cao("1) Trước khi sửa: data/claude_md_truoc_khi_sua.md", soat(DATA / "claude_md_truoc_khi_sua.md", DU_AN))
    in_bao_cao("2) Sau khi sửa: du_an_mau/CLAUDE.md", soat(DU_AN / "CLAUDE.md", DU_AN))
    print("Nhúng file giúp chia nhỏ để dễ đọc, KHÔNG làm ngữ cảnh nhỏ đi: file nhúng được nạp cùng CLAUDE.md.")
    print("Và câu \"đừng sửa số liệu gốc\" vẫn chỉ là ngữ cảnh. Bài 2 và 3 mới chặn thật.")


if __name__ == "__main__":
    main()
