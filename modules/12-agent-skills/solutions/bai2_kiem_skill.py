"""Bài 2 — kiểm một thư mục skill mà không gọi Claude. (LỜI GIẢI)"""
from __future__ import annotations

import os
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bai1_doc_frontmatter import LoiFrontmatter, doc_frontmatter  # noqa: E402

LOI, CANH_BAO = "lỗi", "cảnh báo"
TRUONG_CHUAN = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
# Bảng Frontmatter reference của docs Claude Code (kiểm 28/12/2026), trừ sáu trường của chuẩn mở
TRUONG_CLAUDE_CODE = {
    "when_to_use", "argument-hint", "arguments", "disable-model-invocation", "user-invocable", "disallowed-tools",
    "model", "effort", "context", "agent", "background", "hooks", "paths", "shell",
}


@dataclass(frozen=True)
class PhatHien:
    muc: str        # LOI hoặc CANH_BAO
    noi: str        # luật của ai: "chuẩn mở", "Claude API", "Claude Code"
    ma: str         # ví dụ "name", "link-hong"
    loi_nhan: str   # sai gì, sửa thế nào


TEN = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
THE_XML = re.compile(r"</?[A-Za-z][^<>]*>")
KHOI_CODE = re.compile(r"^[ \t]*(`{3,}|~{3,}).*?(?:^[ \t]*\1[`~]*[ \t]*$|\Z)", re.MULTILINE | re.DOTALL)
CODE = re.compile(r"(?<!`)(`+)(?!`)(?:(?!\n\n).)+?(?<!`)\1(?!`)", re.DOTALL)
# Phần sau dấu ]: (đích), (<đích>), (đích "tiêu đề"). Đích được có một cặp ngoặc tròn bên trong.
LINK = re.compile(r"\]\(\s*(?:<([^<>\n]*)>|((?:[^()\s]|\([^()\s]*\))+))(?:\s[^)\n]*)?\)")
SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]+:")  # ít nhất hai ký tự: "C:" là ổ đĩa Windows, không phải scheme


def _kiem_name(name: Any, ten_thu_muc: str) -> Iterator[PhatHien]:
    if name is None:
        yield PhatHien(LOI, "chuẩn mở", "name", f"Thiếu `name`. Thêm `name: {ten_thu_muc}`.")
        return
    if not isinstance(name, str):
        yield PhatHien(LOI, "chuẩn mở", "name", f"`name` phải là chuỗi, đang là {type(name).__name__}. "
                       "Viết một tên; tên toàn chữ số thì đặt trong dấu ngoặc kép.")
        return
    if len(name) > 64:
        yield PhatHien(LOI, "chuẩn mở", "name", f"`name` dài {len(name)} ký tự, tối đa 64. Rút ngắn lại.")
    if not TEN.fullmatch(name):
        yield PhatHien(LOI, "chuẩn mở", "name", f"`name` là {name!r}: chỉ dùng a-z, 0-9 và một dấu `-` giữa các từ, "
                       "không dấu tiếng Việt, ví dụ `phieu-lay-mau`.")
    if name != ten_thu_muc:
        yield PhatHien(LOI, "chuẩn mở", "name-thu-muc", f"`name` là {name!r} nhưng thư mục tên {ten_thu_muc!r}. "
                       "Đổi một trong hai cho trùng nhau.")
    if tu := [t for t in ("claude", "anthropic") if t in name.lower()]:
        yield PhatHien(CANH_BAO, "Claude API", "tu-danh-rieng", f"`name` có từ dành riêng {', '.join(tu)}: "
                       "Claude API không nhận. Đổi tên nếu định tải lên.")


def _kiem_description(mo_ta: Any) -> Iterator[PhatHien]:
    if mo_ta is None:
        yield PhatHien(LOI, "chuẩn mở", "description", "Thiếu `description`. Viết skill làm gì và khi nào dùng.")
    elif not isinstance(mo_ta, str):
        yield PhatHien(LOI, "chuẩn mở", "description", f"`description` phải là chuỗi, đang là {type(mo_ta).__name__}.")
    elif not mo_ta.strip():
        yield PhatHien(LOI, "chuẩn mở", "description", "`description` rỗng. Viết skill làm gì và khi nào dùng.")
    else:
        if len(mo_ta) > 1024:
            yield PhatHien(LOI, "chuẩn mở", "description", f"`description` dài {len(mo_ta)} ký tự, tối đa 1024. "
                           "Chuyển phần chi tiết xuống thân SKILL.md.")
        if the := THE_XML.search(mo_ta):
            yield PhatHien(CANH_BAO, "Claude API", "the-xml", f"`description` có thẻ XML {the.group()}: "
                           "Claude API không nhận. Bỏ thẻ, viết chữ thường.")


def _kiem_truong_khac(truong: dict[Any, Any]) -> Iterator[PhatHien]:
    if "compatibility" in truong:
        v = truong["compatibility"]
        if not isinstance(v, str) or not 1 <= len(v) <= 500:
            yield PhatHien(LOI, "chuẩn mở", "compatibility", "`compatibility` phải là chuỗi 1-500 ký tự. "
                           "Không có yêu cầu gì thì bỏ hẳn trường này.")
    if "metadata" in truong:
        v = truong["metadata"]
        if not isinstance(v, dict) or not all(isinstance(x, str) for kv in v.items() for x in kv):
            yield PhatHien(LOI, "chuẩn mở", "metadata", "`metadata` phải là bảng chuỗi -> chuỗi. "
                           'Số và ngày thì đặt trong dấu ngoặc kép, ví dụ version: "1.0".')
    if "allowed-tools" in truong and not isinstance(truong["allowed-tools"], str):
        yield PhatHien(CANH_BAO, "Claude Code", "allowed-tools", "`allowed-tools` không phải chuỗi. Claude Code nhận "
                       "danh sách YAML, chuẩn mở chỉ nhận chuỗi cách nhau bằng khoảng trắng.")
    for k in truong:
        if k in TRUONG_CLAUDE_CODE:
            yield PhatHien(CANH_BAO, "Claude Code", "truong-rieng", f"`{k}` chỉ Claude Code hiểu. "
                           "Tải skill lên API hay claude.ai thì bị từ chối: bỏ trường này trong bản tải lên.")
        elif k not in TRUONG_CHUAN:
            yield PhatHien(CANH_BAO, "chuẩn mở", "truong-la", f"`{k}` không có trong chuẩn. Kiểm chính tả: Claude Code "
                           "bỏ qua mà không báo. Dữ liệu riêng của bạn thì đặt trong `metadata`.")


def _kiem_link(than: str, goc: Path) -> Iterator[PhatHien]:
    than = CODE.sub("", KHOI_CODE.sub("", than))
    for m in LINK.finditer(than):
        dich = m.group(1) if m.group(1) is not None else m.group(2)
        if dich.startswith("//") or (SCHEME.match(dich) and not dich.lower().startswith("file:")):
            continue  # link web
        duong = unquote(re.split(r"[#?]", dich, maxsplit=1)[0])
        if not duong:
            continue  # link trong trang
        if duong.lower().startswith("file:") or re.match(r"[A-Za-z]:", duong):
            ngoai, co = True, False
        elif "\\" in duong:
            yield PhatHien(LOI, "chuẩn mở", "link-hong", f"Link `{dich}` dùng dấu `\\`. Viết bằng `/` để chạy ở mọi máy.")
            continue
        else:
            try:
                ngoai = not (goc / duong).resolve().is_relative_to(goc.resolve())  # resolve() đi theo cả symlink
                co = (goc / duong).exists()
            except (OSError, ValueError, RuntimeError):  # tên quá dài, ký tự NUL, symlink vòng tròn
                ngoai = co = False
        if ngoai:
            yield PhatHien(LOI, "chuẩn mở", "link-ngoai", f"Link `{dich}` trỏ ra ngoài thư mục skill. "
                           "Chép file vào trong skill: nơi khác chỉ nhận được thư mục này.")
        elif not co:
            yield PhatHien(LOI, "chuẩn mở", "link-hong", f"Link `{dich}` trỏ tới file không có. "
                           "Sửa đường dẫn, tính từ thư mục skill, hoặc thêm file.")


def kiem_skill(thu_muc: Path) -> list[PhatHien]:
    goc = Path(os.path.abspath(thu_muc))  # không resolve(): symlink tới skill vẫn giữ tên của nó
    file = goc / "SKILL.md"
    # So tên trong danh sách: trên Windows và macOS, is_file() nhận cả "skill.md"
    if not goc.is_dir() or "SKILL.md" not in os.listdir(goc) or not file.is_file():
        return [PhatHien(LOI, "chuẩn mở", "thieu-skill-md", f"Không có file SKILL.md (viết đúng chữ hoa) trong {goc.name}.")]
    try:
        text = file.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return [PhatHien(LOI, "chuẩn mở", "ma-hoa", "SKILL.md không phải UTF-8. Lưu lại bằng UTF-8.")]
    out: list[PhatHien] = []
    if text.startswith("\ufeff"):
        out.append(PhatHien(CANH_BAO, "chuẩn mở", "bom", "SKILL.md bắt đầu bằng BOM, một ký tự ẩn trước `---`. "
                            "Lưu lại bằng UTF-8 không BOM."))
    try:
        truong, than = doc_frontmatter(text)
    except LoiFrontmatter as e:
        return [*out, PhatHien(LOI, "chuẩn mở", "frontmatter-hong", str(e))]
    if truong is None:
        return [*out, PhatHien(LOI, "chuẩn mở", "khong-frontmatter", "Dòng đầu tiên không phải `---`. "
                               "Xoá mọi dòng trống, chữ hay khoảng trắng đứng trước nó.")]
    out += _kiem_name(truong.get("name"), goc.name)
    out += _kiem_description(truong.get("description"))
    out += _kiem_truong_khac(truong)
    if (so_dong := len(text.splitlines())) > 500:
        out.append(PhatHien(CANH_BAO, "chuẩn mở", "qua-dai", f"SKILL.md có {so_dong} dòng, nên dưới 500. "
                            "Tách phần chi tiết sang references/."))
    out += _kiem_link(than, goc)
    return out
