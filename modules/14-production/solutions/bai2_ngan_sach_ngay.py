"""Bài 2 — trần chi phí theo ngày, giữ chỗ trước khi gọi. (LỜI GIẢI)"""
from __future__ import annotations

import math
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from datetime import date
from pathlib import Path
from typing import Any

import anthropic

from claude_vi import ClaudeVi, ModelRuleError, estimate_cost_usd, load_models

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

    @staticmethod
    def _tong(db: sqlite3.Connection, ngay: date) -> int:
        return db.execute("SELECT COALESCE(SUM(COALESCE(thuc_te, toi_da)), 0) FROM khoan WHERE ngay = ?",
                          (ngay.isoformat(),)).fetchone()[0]

    def da_dung(self) -> float:
        with self.giao_dich() as db:
            return self._tong(db, self.hom_nay()) / NANO

    def giu_cho(self, toi_da_usd: float) -> int:
        them, ngay = nano(toi_da_usd), self.hom_nay()
        with self.giao_dich() as db:
            if self._tong(db, ngay) + them > self.tran:
                raise HetNganSach(f"ngày {ngay}: không còn đủ chỗ cho ${toi_da_usd:.6f}")
            return db.execute("INSERT INTO khoan (ngay, toi_da) VALUES (?, ?)", (ngay.isoformat(), them)).lastrowid

    def chot(self, khoan: int, thuc_te_usd: float) -> None:
        with self.giao_dich() as db:
            n = db.execute("UPDATE khoan SET thuc_te = ? WHERE id = ? AND thuc_te IS NULL",
                           (nano(thuc_te_usd), khoan)).rowcount
            if n != 1:
                raise ValueError(f"khoản {khoan} không có, hoặc đã chốt rồi")

    def tra(self, khoan: int) -> None:
        self.chot(khoan, 0.0)


def goi(client: ClaudeVi, so: SoNganSach, params: dict[str, Any]) -> Any:
    khoan = so.giu_cho(chi_phi_toi_da(client, params))
    try:
        msg = client.create(**params)
    except (anthropic.APIStatusError, ModelRuleError):
        so.tra(khoan)
        raise
    so.chot(khoan, estimate_cost_usd(msg))
    return msg
