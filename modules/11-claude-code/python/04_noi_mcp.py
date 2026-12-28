"""Module 11, bài 4 — đọc .mcp.json của dự án mẫu, mở đúng server đó và đối chiếu tool với luật quyền.

Client của gói `mcp` đóng vai Claude Code. Server là may_chu_ptn.py của module 10, chạy trên máy bạn.
Không gọi Claude, không cần API key.

Chạy:  uv run python modules/11-claude-code/python/04_noi_mcp.py
"""
from __future__ import annotations

import asyncio
import os
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bo_xet_luat import gop_luat, xet
from du_an import DU_AN, doc_json, settings
from mcp import Client, StdioServerParameters


def mo_bien(chu: str, env: dict[str, str]) -> str:
    """${TEN} và ${TEN:-mặc định}. Biến chưa đặt và không có mặc định thì giữ nguyên chữ, như docs mô tả."""
    def thay(m: re.Match[str]) -> str:
        return env.get(m.group(1), m.group(2) if m.group(2) is not None else m.group(0))
    return re.sub(r"\$\{(\w+)(?::-([^}]*))?\}", thay, chu)


def tham_so(cau_hinh: dict[str, Any], du_an: Path) -> StdioServerParameters:
    env = dict(os.environ)
    return StdioServerParameters(
        command=mo_bien(cau_hinh["command"], env), args=[mo_bien(a, env) for a in cau_hinh.get("args", [])],
        env={k: mo_bien(v, env) for k, v in cau_hinh.get("env", {}).items()} or None,
        cwd=du_an)  # đường dẫn tương đối tính từ nơi gõ `claude`, không phải từ chỗ đặt .mcp.json


async def main() -> None:
    luat = gop_luat(settings())
    for ten, cau_hinh in doc_json(DU_AN / ".mcp.json")["mcpServers"].items():
        print(f"Server {ten!r}: {cau_hinh['command']} {' '.join(cau_hinh['args'])}")
        async with Client(tham_so(cau_hinh, DU_AN), read_timeout_seconds=60) as mcp:
            for t in (await mcp.list_tools()).tools:
                day_du = f"mcp__{ten}__{t.name}"
                kq = xet(luat, day_du, {}, DU_AN)
                print(f"   {day_du:<24} -> {kq.quyet_dinh}")
            kq = await mcp.call_tool("tra_lich", {"ma_thiet_bi": "LN-1200"})
            print(f"   gọi thử tra_lich(LN-1200): {kq.structured_content}")


if __name__ == "__main__":
    asyncio.run(main())
