"""Phần dùng chung của module 14: trợ lý phòng thí nghiệm hư cấu, client, và cách đọc mã lỗi.

File này không gọi Claude khi chạy trực tiếp. Sổ tay lấy từ module 04, ghi chú ca đêm lấy từ module 08.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "shared" / "py"))

from claude_vi import ClaudeVi, Settings  # noqa: E402
from claude_vi.mock import MockAnthropic  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
SO_TAY = ROOT / "modules" / "04-rag" / "data" / "so_tay" / "02_ma_loi_md300.md"
GHI_CHU_CA_DEM = ROOT / "modules" / "08-agents-workflows" / "data" / "99_ghi_chu_ca_dem.md"

SYSTEM = "Bạn là trợ lý của phòng thí nghiệm (hư cấu). Trả lời ngắn, chỉ dựa vào trang sổ tay dưới đây."
CAU_HOI = "Máy MD-300 báo E-31 thì làm gì?"
XIN_LOI = "Trợ lý tạm thời không phục vụ được. Hãy xem sổ tay giấy hoặc hỏi người trực."

# Dạng của khoá API và token Anthropic. Dùng để TÌM chuỗi giống khoá, không dùng để in khoá.
MAU_KHOA = re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}")


def tham_so(cau_hoi: str) -> dict[str, Any]:
    """Tham số của một lời gọi hỏi trợ lý."""
    return {"system": f"{SYSTEM}\n\n<so_tay>\n{SO_TAY.read_text('utf-8')}\n</so_tay>",
            "messages": [{"role": "user", "content": cau_hoi}]}


def client_kich_ban(**kich_ban: Any) -> ClaudeVi:
    """Client luôn dùng mock, kể cả khi bạn có khoá: API thật không gây lỗi theo ý muốn."""
    return ClaudeVi(Settings.from_env(), client=MockAnthropic(**kich_ban))


def tao_client(**kich_ban: Any) -> ClaudeVi:
    """CLAUDE_MOCK=1: mock chạy theo kịch bản. Không thì là client thật, kịch bản bị bỏ qua."""
    s = Settings.from_env()
    return ClaudeVi(s, client=MockAnthropic(**kich_ban)) if s.mock else ClaudeVi(s)


def ma_loi(loi: BaseException) -> str | None:
    """error.details.error_code trong body lỗi, hoặc None.

    SDK 1.17.0 chưa có `e.error_code` như docs viết. Body có thể không phải JSON (ví dụ trang lỗi của một proxy),
    nên mỗi bước đều kiểm kiểu.
    """
    x = getattr(loi, "body", None)
    for khoa in ("error", "details", "error_code"):
        x = x.get(khoa) if isinstance(x, dict) else None
    return x if isinstance(x, str) else None
