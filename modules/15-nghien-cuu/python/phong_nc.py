"""Phần dùng chung của module 15: dữ liệu mẫu, client, và tìm kiếm trong kho riêng.

Mọi dữ liệu đều bịa: sổ tay hư cấu của module 04, ba báo cáo và các kết quả web do khoá học tự viết.
File này không gọi Claude khi chạy trực tiếp.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

MODULE = Path(__file__).resolve().parents[1]
ROOT = MODULE.parents[1]
sys.path.insert(0, str(ROOT / "shared" / "py"))

from claude_vi import ClaudeVi, Settings  # noqa: E402
from claude_vi.mock import MockAnthropic  # noqa: E402

BAO_CAO = MODULE / "data" / "bao_cao"
SO_TAY = ROOT / "modules" / "04-rag" / "data" / "so_tay"
VIET_TAY = "LƯU Ý: truy vấn, kết quả web và câu trả lời ở đây do khoá học viết sẵn. Chúng không nói gì về Claude."
CAU_HOI = "Điện cực quang có hợp để đo oxy hoà tan ngoài hiện trường không, và cần bảo dưỡng gì?"


def nap_giai(module_dir: Path, ten: str) -> ModuleType:
    """Nạp solutions/<ten>.py. Luôn là lời giải, kể cả khi CHAM=exercises: script không hỏng vì bài bạn đang viết dở."""
    ten_module = f"giai_{module_dir.name}_{ten}".replace("-", "_")
    if ten_module not in sys.modules:
        spec = importlib.util.spec_from_file_location(ten_module, module_dir / "solutions" / f"{ten}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[ten_module] = mod
        spec.loader.exec_module(mod)
    return sys.modules[ten_module]


_bm25 = nap_giai(ROOT / "modules" / "04-rag", "bai1_bm25")
_chia = nap_giai(ROOT / "modules" / "04-rag", "bai2_chia_doan")


def dang_mock() -> bool:
    return Settings.from_env().mock


def tao_client(tra_loi: list[Any] | None = None, web: list[Any] | None = None, luon_mau: bool = False) -> ClaudeVi:
    """Mock mode: client chạy theo kịch bản. Có API key: client thật, trừ khi luon_mau=True.

    luon_mau dành cho script tìm web: tên miền example.org không có gì để tìm thật.
    """
    s = Settings.from_env()
    if s.mock or luon_mau:
        return ClaudeVi(settings=s, client=MockAnthropic(tra_loi=tra_loi, web=web))
    return ClaudeVi(settings=s)


def doc_bao_cao() -> dict[str, str]:
    """{tên file không đuôi: nội dung} của ba báo cáo."""
    return {p.stem: p.read_text("utf-8") for p in sorted(BAO_CAO.glob("*.md"))}


def web_mau() -> dict[str, Any]:
    d = json.loads((MODULE / "data" / "ket_qua_web.json").read_text("utf-8"))
    d.pop("ghi_chu")
    return d


# ---------- Kho riêng: sổ tay + ba báo cáo ----------

# Từ để hỏi và từ nối: đoạn nào cũng có, nên trùng các từ này không nói lên điều gì
TU_BO_QUA = frozenset("bao lâu nhiêu thì là có không và của ở khi cho để với được một mấy nào gì cần phải các những".split())


def tao_kho(k: int = 4) -> Callable[[str], list[dict[str, Any]]]:
    """Trả hàm tra_kho(truy_van): danh sách block search_result, rỗng khi kho không có gì hợp.

    BM25 của module 04 trả cả đoạn chỉ trùng một từ. Ở đây "không có" phải là một câu trả lời được, nên đoạn phải chứa ít
    nhất hai phần ba số từ có nghĩa của truy vấn. Ngưỡng này do khoá học chọn: cao quá thì bỏ sót, thấp quá thì
    truy vấn nào cũng "có".
    """
    van_ban = {f"so-tay/{p.stem}": p.read_text("utf-8") for p in sorted(SO_TAY.glob("*.md"))}
    van_ban |= {f"bao-cao/{ten}": text for ten, text in doc_bao_cao().items()}
    doan = [d for ten, text in van_ban.items() for d in _chia.chia_doan(_chia.TaiLieu(ten, text))]
    tu = [_bm25.tach_tu(_chia.them_ngu_canh(d)) for d in doan]
    chi_muc = _bm25.BM25().fit(tu)

    def tra_kho(truy_van: str) -> list[dict[str, Any]]:
        hoi = [w for w in dict.fromkeys(_bm25.tach_tu(truy_van)) if w not in TU_BO_QUA]
        du = [i for i, _ in chi_muc.tim(hoi, k=len(doan)) if 3 * len(set(hoi) & set(tu[i])) >= 2 * len(hoi)]
        return [{"type": "search_result", "source": f"kb://{doan[i].id}", "citations": {"enabled": True},
                 "title": " — ".join(x for x in (doan[i].tieu_de, doan[i].muc) if x),
                 "content": [{"type": "text", "text": d.strip()} for d in doan[i].noi_dung.split("\n") if d.strip()]}
                for i in du[:k]]
    return tra_kho
