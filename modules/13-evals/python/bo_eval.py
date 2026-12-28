"""Phần dùng chung cho các script module 13: đọc bộ câu thử, sổ tay, client và hai bản prompt.

Mọi dữ liệu đều bịa: sổ tay hư cấu của module 04, câu hỏi, câu trả lời và nhãn do khoá học viết tay.
File này không gọi Claude khi chạy trực tiếp.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "shared" / "py"))

from claude_vi import ClaudeVi, Settings  # noqa: E402
from claude_vi.mock import MockAnthropic  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
SO_TAY = ROOT / "modules" / "04-rag" / "data" / "so_tay"

VIET_TAY = "LƯU Ý: câu trả lời và điểm ở đây do khoá học viết sẵn. Chúng không nói gì về Claude."

# Hai bản prompt của bài 5. Bản B chỉ khác bản A MỘT câu: đổi nhiều thứ một lúc thì không biết nhờ đâu.
PROMPT_A = ("Trả lời câu hỏi bằng thông tin trong trang sổ tay ở lượt user. Trả lời ngắn, một hoặc hai câu. "
            "Số liệu phải ghi kèm đơn vị.")
PROMPT_B = PROMPT_A + ' Nếu trang không có thông tin để trả lời thì viết: "Sổ tay không có thông tin này." Đừng đoán.'


def doc_jsonl(path: Path) -> list[dict[str, Any]]:
    """JSONL: mỗi dòng là một object JSON. Thêm một câu là thêm một dòng, nên diff dễ đọc."""
    return [json.loads(dong) for dong in path.read_text("utf-8").splitlines() if dong.strip()]


def doc_cau_hoi() -> list[dict[str, Any]]:
    return doc_jsonl(DATA / "cau_hoi.jsonl")


def doc_trang(trang: str) -> str:
    return (SO_TAY / f"{trang}.md").read_text("utf-8")


def tao_client(tra_loi: list[Any] | None = None, errors: list[Any] | None = None) -> ClaudeVi:
    """Mock mode: client trả lời theo kịch bản `tra_loi`. Có API key: client thật, bỏ qua kịch bản."""
    s = Settings.from_env()
    return ClaudeVi(settings=s, client=MockAnthropic(tra_loi=tra_loi, errors=errors)) if s.mock else ClaudeVi(settings=s)


def dang_mock() -> bool:
    return Settings.from_env().mock


def yeu_cau_tra_loi(cau: dict[str, Any], prompt: str) -> dict[str, Any]:
    """Request cho trợ lý đang được thử. Trang sổ tay đưa thẳng vào: không lẫn lỗi tìm kiếm với lỗi trả lời."""
    noi_dung = f"<trang_so_tay>\n{doc_trang(cau['trang'])}\n</trang_so_tay>\n\n{cau['cau_hoi']}"
    return {"system": prompt, "messages": [{"role": "user", "content": noi_dung}]}
