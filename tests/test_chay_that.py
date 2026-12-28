"""scripts/chay_that.py: hạn của một script phải đủ cho script nhiều lời gọi nhất. Không gọi API."""
import importlib.util
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "chay_that.py"


def test_time_limit_covers_the_longest_script(monkeypatch):
    spec = importlib.util.spec_from_file_location("chay_that", SCRIPT)
    ct = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ct)
    han = []
    monkeypatch.setattr(ct, "kiem_dieu_kien", lambda: None)
    monkeypatch.setattr(ct.subprocess, "run",
                        lambda cmd, **kw: han.append(kw["timeout"]) or subprocess.CompletedProcess(cmd, 0))
    assert ct.main(["--dong-y", "--chi", "13-evals/python/05"]) == 0
    assert len(han) == 1 and han[0] >= 96 * 15      # 96 lời gọi: test_module13 kiểm con số này
