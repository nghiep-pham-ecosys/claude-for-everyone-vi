"""File dùng chung của các module phải khác tên nhau.

pytest chạy cả repo trong một process. Hai module cùng có `x.py` thì `import x` ở module sau lấy nhầm file của module trước.
"""
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_file_dung_chung_khong_trung_ten():
    noi = defaultdict(list)
    for f in ROOT.glob("modules/*/python/*.py"):
        if f.stem.isidentifier():
            noi[f.name].append(str(f.relative_to(ROOT)))
    assert noi, "không tìm thấy file nào"
    assert {ten: ds for ten, ds in noi.items() if len(ds) > 1} == {}
