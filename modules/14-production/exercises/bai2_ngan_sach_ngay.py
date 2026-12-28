"""Bài 2 — trần chi phí theo ngày, giữ chỗ trước khi gọi.

Bảng khoan(id, ngay, toi_da, thuc_te): mỗi lời gọi một dòng. ngay là chuỗi "2026-12-28" (date.isoformat()), tiền là số
nguyên do nano() đổi. thuc_te còn NULL nghĩa là khoản đang giữ, tính bằng toi_da.

SoNganSach (phần còn thiếu):
    da_dung() -> float       USD của ngày hom_nay(): thuc_te của khoản đã chốt, toi_da của khoản đang giữ.
    giu_cho(toi_da_usd) -> int
                             Nếu tổng của hôm nay cộng khoản mới vượt self.tran thì ném HetNganSach và không ghi gì.
                             Không thì thêm một dòng, trả id của nó (con trỏ của INSERT có .lastrowid).
    chot(khoan, thuc_te_usd) Ghi số thật. Khoản không có hoặc đã chốt: ValueError. Khoản giữ hôm qua mà chốt hôm nay
                             vẫn thuộc về hôm qua.
    tra(khoan)               Trả chỗ: số thật là 0.

goi(client, so, params) -> Message
    Giữ chỗ chi_phi_toi_da(...) TRƯỚC, rồi client.create(**params), rồi chốt bằng estimate_cost_usd(msg).
    - HetNganSach, SoHong: để lọt ra ngoài, và Claude không nhận request nào.
    - anthropic.APIStatusError (API trả mã lỗi) hoặc ModelRuleError (chặn trước khi gửi): trả chỗ, ném lại lỗi.
    - Exception khác, ví dụ hết giờ: KHÔNG trả chỗ. Máy chủ có thể đã xử lý xong và tính tiền.

Chấm:  CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/14-production -q
"""
from __future__ import annotations

import math
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from datetime import date
from pathlib import Path
from typing import Any

import anthropic  # noqa: F401

from claude_vi import ClaudeVi, ModelRuleError, estimate_cost_usd, load_models  # noqa: F401

NANO = 1_000_000_000


class SoHong(RuntimeError):
    """Không dùng được sổ: dừng mọi lời gọi."""


class HetNganSach(RuntimeError):
    """Lời gọi này có thể làm vượt trần của ngày."""


def nano(usd: float) -> int:
    """CHO SẴN. USD -> số nguyên 1/tỷ USD, làm tròn lên. Số âm, nan, vô cực: ValueError."""
    if not (math.isfinite(usd) and usd >= 0):
        raise ValueError(f"số tiền không hợp lệ: {usd}")
    return math.ceil(round(usd * NANO, 3))


def chi_phi_toi_da(client: ClaudeVi, params: dict[str, Any]) -> float:
    """CHO SẴN (module 06, bài 2). Input đếm trước cộng 10% dự phòng, output đủ max_tokens."""
    dem = dict(params)
    max_tokens = dem.pop("max_tokens", client.settings.max_tokens)
    gia = load_models()["models"][dem.setdefault("model", client.settings.model)]["price_per_mtok"]
    return (client.count_tokens(**dem).input_tokens * 1.1 * gia["input"] + max_tokens * gia["output"]) / 1_000_000


class SoNganSach:
    def __init__(self, path: Path, tran_usd: float, hom_nay: Callable[[], date]) -> None:
        self.path, self.tran, self.hom_nay = Path(path), nano(tran_usd), hom_nay

    @staticmethod
    def tao(path: Path) -> None:
        """CHO SẴN. Tạo sổ trống, một lần, lúc cài đặt."""
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE TABLE khoan (id INTEGER PRIMARY KEY, ngay TEXT NOT NULL, "
                       "toi_da INTEGER NOT NULL, thuc_te INTEGER)")
            db.commit()

    @contextmanager
    def giao_dich(self) -> Iterator[sqlite3.Connection]:
        """CHO SẴN. Trong khối `with`, không process nào khác đọc hay ghi xen vào được. Có exception thì không ghi gì.

        Chỉ đúng khi việc ĐỌC tổng và việc GHI thêm nằm trong CÙNG một khối `with`.
        """
        try:
            uri = f"{self.path.resolve().as_uri()}?mode=rw"
            with closing(sqlite3.connect(uri, uri=True, timeout=30, isolation_level=None)) as db:
                db.execute("BEGIN IMMEDIATE")
                if db.execute("PRAGMA quick_check").fetchone() != ("ok",):
                    raise SoHong(f"{self.path} bị hỏng")
                yield db
                db.execute("COMMIT")
        except sqlite3.Error as e:
            raise SoHong(f"không dùng được sổ {self.path}: {e}") from e

    def da_dung(self) -> float:
        raise NotImplementedError("TODO: bài 2, da_dung")

    def giu_cho(self, toi_da_usd: float) -> int:
        raise NotImplementedError("TODO: bài 2, giu_cho")

    def chot(self, khoan: int, thuc_te_usd: float) -> None:
        raise NotImplementedError("TODO: bài 2, chot")

    def tra(self, khoan: int) -> None:
        raise NotImplementedError("TODO: bài 2, tra")


def goi(client: ClaudeVi, so: SoNganSach, params: dict[str, Any]) -> Any:
    raise NotImplementedError("TODO: bài 2, goi")
