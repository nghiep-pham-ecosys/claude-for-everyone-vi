"""Phần dùng chung cho các script module 12: đường dẫn tới skill mẫu và cách nạp hàm của bài tập.

Các script dùng lại chính lời giải trong solutions/, nên module chỉ có một bản của mỗi hàm. File này không gọi Claude.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[3]
MODULE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shared" / "py"))

SKILL_MAU = MODULE / "data" / "skill_mau"      # đúng chuẩn
SKILL_SAI = MODULE / "data" / "skill_sai"      # cố ý sai, để bộ kiểm bắt
SKILL_LA = MODULE / "data" / "skill_la"        # cố ý đáng ngờ, để tập rà


def nap_bai(ten: str, bai_cua_ban: bool = False) -> ModuleType:
    """Nạp solutions/<ten>.py. bai_cua_ban=True: theo biến CHAM (CHAM=exercises là bài bạn viết)."""
    thu_muc = os.getenv("CHAM", "solutions") if bai_cua_ban else "solutions"
    ten_module = f"module12_{thu_muc}_{ten}"
    spec = importlib.util.spec_from_file_location(ten_module, MODULE / thu_muc / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten_module] = mod  # dataclass cần module có trong sys.modules
    spec.loader.exec_module(mod)
    return mod


def cac_skill(goc: Path) -> list[Path]:
    """Mọi thư mục con của goc, theo tên."""
    return sorted(p for p in goc.iterdir() if p.is_dir())


def hien(chu: str) -> str:
    """Chữ lấy từ một skill lạ có thể chứa ký tự điều khiển làm terminal giấu hoặc đổi dòng: in mã của chúng."""
    return "".join(c if c.isprintable() else f"\\u{ord(c):04x}" for c in chu)


if __name__ == "__main__":
    for goc in (SKILL_MAU, SKILL_SAI, SKILL_LA):
        print(f"{goc.name}: {', '.join(p.name for p in cac_skill(goc))}")
