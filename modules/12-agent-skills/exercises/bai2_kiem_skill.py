"""Bài 2 — kiểm một thư mục skill mà không gọi Claude. Làm bài 1 trước: bài này dùng doc_frontmatter của bạn.

kiem_skill(thu_muc) -> list[PhatHien]     (danh sách rỗng: bộ kiểm không thấy gì, KHÔNG có nghĩa là skill tốt)
    Mỗi PhatHien có muc (LOI hoặc CANH_BAO), noi (luật của ai), ma (bảng dưới), loi_nhan (chỉ được cách sửa).
    Hàm không ném exception vì nội dung của skill: mọi thứ sai đều thành PhatHien. Một lần chạy báo MỌI thứ thấy
    được, không dừng ở lỗi đầu; riêng bốn mã đầu bảng thì dừng vì không còn gì để kiểm.

LOI, noi = "chuẩn mở" (https://agentskills.io/specification):
    thieu-skill-md     thư mục không có file tên đúng "SKILL.md"
    ma-hoa             SKILL.md không phải UTF-8
    khong-frontmatter  doc_frontmatter trả None
    frontmatter-hong   doc_frontmatter ném LoiFrontmatter (chép lời nhắn của nó)
    name               thiếu; không phải chuỗi (danh sách, số, ngày, true...); dài hơn 64 ký tự; có ký tự ngoài
                       a-z, 0-9, `-`; bắt đầu hay kết thúc bằng `-`; có `--`
    name-thu-muc       name là chuỗi nhưng khác tên thư mục. thu_muc có thể là Path("."): đổi sang đường dẫn
                       tuyệt đối trước khi lấy tên
    description        thiếu; không phải chuỗi; rỗng hoặc chỉ có khoảng trắng; dài hơn 1.024 ký tự
    compatibility      có khai mà không phải chuỗi 1-500 ký tự
    metadata           có khai mà không phải bảng chuỗi -> chuỗi (version: 1.0 là số: phải viết "1.0")
    link-ngoai         link tương đối trong thân trỏ ra ngoài thư mục skill, kể cả đường dẫn tuyệt đối, `file:`,
                       ổ đĩa Windows (C:\\...) và symlink dẫn ra ngoài
    link-hong          link tương đối trỏ tới file không có, hoặc dùng `\\` thay cho `/`
CANH_BAO:
    truong-rieng       noi = "Claude Code": trường trong TRUONG_CLAUDE_CODE. Tải lên API thì bị từ chối
    truong-la          noi = "chuẩn mở": trường không ai biết. Thường là gõ sai chính tả
    allowed-tools      noi = "Claude Code": không phải chuỗi. Chuẩn mở chỉ nhận chuỗi cách nhau bằng khoảng trắng
    tu-danh-rieng      noi = "Claude API": name có chứa "claude" hoặc "anthropic"
    the-xml            noi = "Claude API": description có thẻ XML, ví dụ <b> hay </b>. "pH < 7" thì không phải thẻ
    bom                noi = "chuẩn mở": file bắt đầu bằng BOM. Bài 1 vẫn đọc được, nơi khác thì chưa chắc
    qua-dai            noi = "chuẩn mở": SKILL.md có hơn 500 dòng

Link: chỉ xét dạng Markdown [chữ](đích) và ![chữ](đích), kể cả (<đích có khoảng trắng>) và (đích "tiêu đề").
Bỏ qua link nằm trong khối code ``` hay ~~~ và trong `code`; bỏ qua link web (có scheme như https:, mailto:) và link
trong trang (#muc). Bỏ phần #... và ?... , đổi %20 thành khoảng trắng, rồi mới tìm file.

Chấm:  CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/12-agent-skills -q
Xem kết quả trên các skill mẫu:  CHAM=exercises uv run python modules/12-agent-skills/python/02_kiem_skill.py
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bai1_doc_frontmatter import LoiFrontmatter, doc_frontmatter  # noqa: E402, F401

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


def kiem_skill(thu_muc: Path) -> list[PhatHien]:
    raise NotImplementedError("TODO: bài 2")
