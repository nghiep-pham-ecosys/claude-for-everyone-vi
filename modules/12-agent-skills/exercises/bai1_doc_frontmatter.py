"""Bài 1 — tách frontmatter YAML và phần thân của một file SKILL.md.

doc_frontmatter(text) -> (truong, than)
    truong: dict các trường YAML, hoặc None nếu file không có frontmatter. than: phần chữ sau frontmatter.
    - Bỏ một ký tự BOM ("\\ufeff") ở đầu text nếu có. Đổi mọi "\\r\\n" (Windows) thành "\\n" trước khi tách.
    - Dòng ĐẦU TIÊN phải là `---`. Không phải (có dòng trống, chú thích, khoảng trắng thụt vào...) thì không có
      frontmatter: trả (None, cả text đã chuẩn hoá). Claude Code cũng coi như vậy.
    - Frontmatter kết thúc ở dòng `---` KẾ TIẾP. Dòng `---` sau đó thuộc về thân (đường kẻ ngang Markdown).
      Với cả hai dòng `---`, bỏ qua khoảng trắng ở CUỐI dòng. `----` không phải là `---`.
    - Hai dòng `---` liền nhau: truong là {}.

    Ném LoiFrontmatter, lời nhắn tiếng Việt nói được sai ở đâu, khi:
    - thiếu dòng `---` đóng: lời nhắn có chữ "đóng";
    - YAML không đọc được: lời nhắn có chữ "YAML" và số dòng TRONG FILE nếu biết (e.problem_mark.line đếm từ 0,
      tính từ dòng ngay sau `---` mở). Dùng yaml.safe_load, không dùng yaml.load. Ngày không có thật (2026-02-31)
      làm safe_load ném ValueError chứ không phải yaml.YAMLError: bắt cả hai;
    - YAML đọc được nhưng không phải bảng "khoá: giá trị" (ví dụ là danh sách hay một chuỗi): lời nhắn có tên
      kiểu nhận được (`list`, `str`...).

Chấm:  CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/12-agent-skills -q
"""
from __future__ import annotations

from typing import Any


class LoiFrontmatter(ValueError):
    """Frontmatter có mở nhưng không dùng được."""


def doc_frontmatter(text: str) -> tuple[dict[str, Any] | None, str]:
    raise NotImplementedError("TODO: bài 1")
