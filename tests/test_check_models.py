"""Test scripts/check_models.py trên một repo giả trong tmp_path. Không gọi mạng."""
from __future__ import annotations

from datetime import date

import pytest
import yaml
from check_models import ROOT, scan

TODAY = date(2026, 12, 28)
CONFIG = {
    "default_model": "claude-haiku-5-5",
    "models": {
        "claude-haiku-5-5": {"status": "active"},
        "claude-sonnet-4-5-20250929": {"status": "retired", "retired_on": date(2026, 11, 30)},
        "claude-opus-5-5": {"status": "deprecated", "retire_on": date(2027, 1, 22)},     # lịch bịa, chỉ để test
    },
}


@pytest.fixture()
def repo(tmp_path):
    def write(rel, text):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, "utf-8")
        return tmp_path
    return write


def test_unknown_and_retired_are_errors(repo):
    repo("modules/a.md", "dùng claude-khong-co hay claude-haiku-9\n")
    root = repo("modules/b.py", 'MODEL = "claude-sonnet-4-5-20250929"\n')
    errors, warnings = scan(root, CONFIG, TODAY)
    assert sorted(errors) == ["modules/a.md:1: 'claude-haiku-9' không có trong config/models.yaml",
                              "modules/b.py:1: 'claude-sonnet-4-5-20250929' đã retired"]
    assert warnings == []


def test_retired_allowed_only_in_legacy_and_docs(repo):
    repo("legacy/README.md", "claude-sonnet-4-5-20250929\n")
    root = repo("docs/ghi-chu.md", "claude-sonnet-4-5-20250929\n")
    assert scan(root, CONFIG, TODAY) == ([], [])


def test_deprecated_warns_then_fails_on_retire_date(repo):
    root = repo("modules/a.py", 'MODEL = "claude-opus-5-5"\n')
    errors, warnings = scan(root, CONFIG, TODAY)
    assert errors == [] and "retire 2027-01-22" in warnings[0]
    errors, warnings = scan(root, CONFIG, date(2027, 1, 22))        # YAML chưa sửa nhưng model đã ngừng
    assert "đã retired" in errors[0] and warnings == []


def test_default_model_must_be_active(repo):
    root = repo("a.md", "")
    errors, _ = scan(root, {**CONFIG, "default_model": "claude-sonnet-4-5-20250929"}, TODAY)
    assert errors == ["config/models.yaml: default_model 'claude-sonnet-4-5-20250929' không active"]


def test_this_repo_is_clean():
    config = yaml.safe_load((ROOT / "config" / "models.yaml").read_text("utf-8"))
    assert scan(ROOT, config)[0] == []
