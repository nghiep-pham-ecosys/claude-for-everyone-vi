"""Sổ ngân sách theo ngày, lưu ở một file SQLite (thư viện chuẩn của Python).

Vì sao SQLite: nhiều process ghi cùng lúc vẫn đúng, và process chết giữa chừng không làm hỏng file. Mỗi lời gọi là một
dòng: giữ chỗ mức tối đa TRƯỚC khi gọi, rồi sửa thành số thật. Dòng chưa sửa (process chết, hết giờ) vẫn tính mức tối đa.

Không đọc được sổ thì KHÔNG gọi Claude: mọi đường hỏng đều ném SoHong, không đường nào bắt đầu lại từ 0.
"""
from __future__ import annotations

import math
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from datetime import date, datetime, timezone
from pathlib import Path

NANO = 1_000_000_000  # tiền lưu bằng số nguyên, đơn vị 1/tỷ USD: cộng số thực hàng nghìn lần sẽ lệch

TAO_BANG = """CREATE TABLE khoan (
    id INTEGER PRIMARY KEY,
    ngay TEXT NOT NULL,
    toi_da INTEGER NOT NULL CHECK (typeof(toi_da) = 'integer' AND toi_da >= 0),
    thuc_te INTEGER CHECK (thuc_te IS NULL OR (typeof(thuc_te) = 'integer' AND thuc_te >= 0)))"""


class SoHong(RuntimeError):
    """Không mở, không đọc hoặc không ghi được sổ. Dừng mọi lời gọi cho tới khi có người xem."""


class HetNganSach(RuntimeError):
    """Lời gọi này có thể làm vượt trần của ngày."""


def ngay_utc() -> date:
    return datetime.now(timezone.utc).date()


def _nano(usd: float) -> int:
    """Làm tròn LÊN, để sổ không bao giờ ghi thiếu. round(…, 3) bỏ sai số của số thực (0.0003 * 1e9)."""
    if not (math.isfinite(usd) and usd >= 0):
        raise ValueError(f"số tiền không hợp lệ: {usd}")
    return math.ceil(round(usd * NANO, 3))


class SoNganSach:
    def __init__(self, path: Path, tran_usd: float, hom_nay: Callable[[], date] = ngay_utc) -> None:
        self.path, self.hom_nay, self._tran = Path(path), hom_nay, _nano(tran_usd)

    @staticmethod
    def tao(path: Path) -> None:
        """Tạo sổ mới. Làm MỘT lần khi cài đặt, không làm trong lúc chạy: nếu mất file mà code tự tạo lại thì
        ngân sách quay về 0."""
        with open(path, "xb"):   # "x": file đã có thì báo lỗi, không ghi đè
            pass
        with closing(sqlite3.connect(path)) as db:
            db.execute(TAO_BANG)
            db.commit()

    @contextmanager
    def _giao_dich(self) -> Iterator[sqlite3.Connection]:
        """Khoá sổ, chạy khối `with`, rồi ghi. Có exception thì đóng kết nối, SQLite tự bỏ phần dở dang.

        BEGIN IMMEDIATE lấy khoá ghi ngay từ đầu: không process nào khác chen vào giữa lúc đọc tổng và lúc ghi thêm.
        """
        try:
            uri = f"{self.path.resolve().as_uri()}?mode=rw"   # rw: file không có thì lỗi, không tự tạo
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
        """USD của hôm nay: số thật của khoản đã chốt, cộng mức tối đa của khoản còn đang giữ."""
        with self._giao_dich() as db:
            return self._tong(db, self.hom_nay()) / NANO

    def giu_cho(self, toi_da_usd: float) -> int:
        """Giữ chỗ trước khi gọi. Trả số của khoản, hoặc ném HetNganSach mà không ghi gì."""
        them, ngay = _nano(toi_da_usd), self.hom_nay()
        with self._giao_dich() as db:
            tong = self._tong(db, ngay)
            if tong + them > self._tran:
                raise HetNganSach(f"ngày {ngay}: đã dùng và giữ ${tong / NANO:.6f}, lời gọi này tối đa "
                                  f"${them / NANO:.6f}, trần ${self._tran / NANO:.6f}")
            return db.execute("INSERT INTO khoan (ngay, toi_da) VALUES (?, ?)", (ngay.isoformat(), them)).lastrowid

    def chot(self, khoan: int, thuc_te_usd: float) -> None:
        """Thay mức tối đa bằng số thật. Khoản thuộc về ngày đã giữ chỗ, dù lúc chốt đã sang ngày mới."""
        with self._giao_dich() as db:
            n = db.execute("UPDATE khoan SET thuc_te = ? WHERE id = ? AND thuc_te IS NULL",
                           (_nano(thuc_te_usd), khoan)).rowcount
            if n != 1:
                raise ValueError(f"khoản {khoan} không có, hoặc đã chốt rồi")

    def tra(self, khoan: int) -> None:
        """Trả chỗ khi biết chắc lời gọi không tạo ra message nào."""
        self.chot(khoan, 0.0)
