"""Chấm module 11 (không gọi Claude, không gọi lệnh `claude`, không cần mạng hay API key).

    uv run pytest modules/11-claude-code -q                    # chấm lời giải
    CHAM=exercises uv run pytest modules/11-claude-code -q     # chấm bài của bạn
"""
import asyncio
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from claude_vi.cham import nap as _nap

MODULE = Path(__file__).resolve().parents[1]
ROOT = MODULE.parents[1]
MAU = MODULE / "du_an_mau"
sys.path.insert(0, str(MODULE / "python"))

import bo_xet_luat as BX
import du_an as DA


def _nap_py(ten):
    spec = importlib.util.spec_from_file_location(f"module11_{ten}", MODULE / "python" / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


S1, S2, S3, S4, S5 = (_nap_py(t) for t in ("01_claude_md", "02_quyen", "03_hook", "04_noi_mcp", "05_khong_tuong_tac"))


def nap(ten):
    return _nap(MODULE, ten)


@pytest.fixture
def ban_sao(tmp_path):
    return Path(shutil.copytree(MAU, tmp_path / "du_an_mau"))


def lien_ket(dich, nguon, thu_muc=False):
    try:
        nguon.symlink_to(dich, target_is_directory=thu_muc)
    except OSError:
        pytest.skip("máy này không cho tạo liên kết tượng trưng")


# ---------- Dự án mẫu phải an toàn ----------

def test_du_an_mau_khong_co_quyen_rong():
    s = DA.settings()
    q = s["permissions"]
    # Chỉ duyệt sẵn đúng hai tool chỉ đọc của server hư cấu; không tự cho server chạy, không đổi chế độ quyền
    assert q["allow"] == ["mcp__ptn__tra_lich", "mcp__ptn__xem_mau"]
    assert q["defaultMode"] == "default"
    assert set(s) == {"permissions", "hooks"} and set(q) == {"defaultMode", "allow", "ask", "deny"}
    assert "Edit(/data/goc/**)" in q["deny"]


def test_du_an_mau_chi_co_mot_hook_va_hook_khong_ghi_file(ban_sao):
    s = DA.settings()
    assert list(s["hooks"]) == ["PreToolUse"] and len(s["hooks"]["PreToolUse"]) == 1
    (hook,) = s["hooks"]["PreToolUse"][0]["hooks"]
    assert hook["onFailure"] == "block" and hook["type"] == "command"
    assert [f.name for f in (MAU / ".claude" / "hooks").glob("*.py")] == ["chan_so_lieu_goc.py"]

    def chup():
        return {p.relative_to(ban_sao): p.read_bytes() for p in ban_sao.rglob("*") if p.is_file()}
    truoc = chup()
    for sk in (DA.su_kien("edit", ban_sao), DA.su_kien("bash", ban_sao), {}):
        S3.chay_hook(hook, json.dumps(sk), ban_sao)
    assert chup() == truoc


def test_cau_hinh_nam_trong_du_an_mau_khong_o_goc_repo():
    assert not (ROOT / ".claude" / "settings.json").exists() and not (ROOT / ".mcp.json").exists()


def test_khong_script_nao_goi_lenh_claude():
    for f in [*MODULE.glob("python/*.py"), *MODULE.glob("solutions/*.py"), *MAU.rglob("*.py")]:
        chu = f.read_text("utf-8")
        assert not re.search(r"(subprocess\.\w+|os\.system|Popen)\([^)]*claude\b", chu), f
        if f.name == "05_khong_tuong_tac.py":
            assert "import subprocess" not in chu


def test_script_cua_du_an_mau():
    r = subprocess.run([sys.executable, str(MAU / "thong_ke_lo.py")], capture_output=True, encoding="utf-8", check=True,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert "số lần đo: 6" in r.stdout and "1001.0" in r.stdout


# ---------- Script bài 1 ----------

def test_s1_ban_mau_sach_va_ban_cu_co_loi():
    moi, cu = S1.soat(MAU / "CLAUDE.md", MAU), S1.soat(MODULE / "data" / "claude_md_truoc_khi_sua.md", MAU)
    assert (moi.hong, moi.mo_ho, moi.nhung) == ([], [], ["docs/quy_uoc_so_lieu.md"])
    assert moi.so_dong < moi.so_dong_ca_nhung < 200  # nhúng file làm ngữ cảnh dài ra, không ngắn lại
    assert cu.hong == ["docs/huong_dan_cu.md"] and len(cu.mo_ho) == 6


def test_s1_bo_qua_code_va_email():
    assert S1.tim_nhung("`@a.md` xem @b.md, viết cho x@y.vn\n```\n@c.md\n```\n@Thu\\ muc/d.md") == ["b.md", "Thu muc/d.md"]


def test_s1_nhung_de_quy_toi_da_4_buoc_va_ngoai_du_an(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("@a1.md @../ngoai.md @~/rieng.md", "utf-8")
    for i in range(1, 7):
        (tmp_path / f"a{i}.md").write_text(f"@a{i + 1}.md" if i < 6 else "hết", "utf-8")
    bc = S1.soat(tmp_path / "CLAUDE.md", tmp_path)
    assert bc.nhung == ["a1.md", "a2.md", "a3.md", "a4.md"]
    assert bc.ngoai_du_an == ["../ngoai.md", "~/rieng.md"]


# ---------- Bộ xét luật của bài 2 ----------

@pytest.mark.parametrize("luat, tool, tham_so, mong", [
    ({"deny": ["Bash(git *)"], "allow": ["Bash(git log *)"]}, "Bash", {"command": "git log"}, "deny"),
    ({"ask": ["Bash(git *)"], "allow": ["Bash(git log *)"]}, "Bash", {"command": "git log"}, "ask"),
    ({"allow": ["Bash(ls *)"]}, "Bash", {"command": "lsof"}, "khong_khop"),
    ({"allow": ["Bash(ls*)"]}, "Bash", {"command": "lsof"}, "allow"),
    ({"allow": ["Bash(ls:*)"]}, "Bash", {"command": "ls"}, "allow"),
    ({"allow": ["Bash(* --help *)"]}, "Bash", {"command": "npm --help"}, "khong_khop"),
    ({"allow": ["Bash(git log *)", "Bash(wc *)"]}, "Bash", {"command": "git log | wc -l"}, "allow"),
    ({"allow": ["Bash(git log *)"]}, "Bash", {"command": "git log | sh"}, "khong_khop"),
    ({"allow": ["Bash(git log *)"]}, "Bash", {"command": "git log $(rm -rf x)"}, "khong_khop"),
    ({"allow": ["Bash(git log *)"]}, "Bash", {"command": "git log > x"}, "khong_khop"),
    ({"allow": ["Bash(git log *)"]}, "Bash", {"command": "git log &&"}, "khong_khop"),
    ({"allow": ["Bash(echo *)"]}, "Bash", {"command": "echo 'a && b'"}, "allow"),
    ({"allow": ["Bash(echo *)"]}, "Bash", {"command": 'echo "$(rm x)"'}, "khong_khop"),
    ({"deny": ["Bash(rm *)"], "allow": ["Bash"]}, "Bash", {"command": "ls; rm -rf x"}, "deny"),
    ({"deny": ["Bash(rm *)"]}, "Bash", {"command": "/bin/rm x"}, "khong_khop"),
    ({"allow": ["*", "mcp__*", "B*"]}, "Bash", {"command": "ls"}, "khong_khop"),
    ({"allow": ["mcp__*"]}, "mcp__ptn__tra_lich", {}, "khong_khop"),
    ({"deny": ["mcp__*"]}, "mcp__ptn__tra_lich", {}, "deny"),
    ({"allow": ["mcp__ptn"]}, "mcp__ptn__tra_lich", {}, "allow"),
    ({"allow": ["mcp__ptn"]}, "mcp__ptn2__tra_lich", {}, "khong_khop"),
    ({"allow": ["mcp__ptn__tra_lich(ma:HV)"]}, "mcp__ptn__tra_lich", {"ma": "HV"}, "khong_khop"),
    ({"deny": ["Write(/data/goc/**)"]}, "Write", {"file_path": "data/goc/a"}, "khong_khop"),
    ({"deny": ["Edit(/data/goc/**)"]}, "Write", {"file_path": "data/goc/a"}, "deny"),
    ({"deny": ["Edit(/data/goc/**)"]}, "NotebookEdit", {"notebook_path": "data/goc/a.ipynb"}, "deny"),
    ({"deny": ["Edit(/data/goc/**)"]}, "Read", {"file_path": "data/goc/a"}, "khong_khop"),
    ({"deny": ["Edit(/data/goc/**)"]}, "Edit", {"file_path": "data/goc2/a"}, "khong_khop"),
    ({"deny": ["Read(./.env)"]}, "Read", {"file_path": ".env"}, "deny"),
    ({"deny": ["Read(/.env)"]}, "Read", {"file_path": "x/../.env"}, "deny"),
    ({"deny": ["Read(./.env)"]}, "Read", {"file_path": "env"}, "khong_khop"),
    ({"deny": ["Read(./.env)"]}, "Write", {"file_path": ".env"}, "deny"),
    ({"allow": ["Edit(*)"]}, "Edit", {"file_path": "/etc/hosts"}, "khong_khop"),
])
def test_s2_bo_xet_luat(luat, tool, tham_so, mong):
    assert BX.xet(luat, tool, tham_so, MAU).quyet_dinh == mong


@pytest.mark.parametrize("luat, tool, tham_so", [
    ("Edit(src/**)", "Edit", {"file_path": "a"}), ("Read(~/.ssh/**)", "Read", {"file_path": "a"}),
    ("Read(//etc/**)", "Read", {"file_path": "a"}), ("Bash(run_in_background:true)", "Bash", {"command": "ls"}),
    ("mcp__ptn__x(a:b)", "mcp__ptn__x", {}), ("WebFetch(domain:example.com)", "WebFetch", {"url": "x"}),
])
def test_s2_luat_ngoai_mo_hinh_thi_bao_loi_khong_doan(luat, tool, tham_so):
    with pytest.raises(BX.NgoaiMoHinh):
        BX.xet({"deny": [luat]}, tool, tham_so, MAU)


def test_s2_lien_ket_deny_khop_mot_trong_hai_allow_phai_khop_ca_hai(ban_sao):
    lien_ket(ban_sao / "data" / "goc", ban_sao / "tat", thu_muc=True)
    f = {"file_path": "tat/lo_LN-1200.csv"}
    assert BX.xet({"deny": ["Edit(/data/goc/**)"]}, "Edit", f, ban_sao).quyet_dinh == "deny"
    assert BX.xet({"allow": ["Edit(/tat/**)"]}, "Edit", f, ban_sao).quyet_dinh == "khong_khop"


def test_s2_gop_cap_khong_go_duoc_deny():
    luat = BX.gop_luat({"permissions": {"allow": ["Edit(/data/goc/**)"]}}, DA.settings(), {})
    assert len(luat["allow"]) == 3
    assert BX.xet(luat, "Edit", {"file_path": "data/goc/a"}, MAU).quyet_dinh == "deny"


# ---------- Hook: hook của dự án mẫu và bài 1 cùng một bộ ca ----------

def _chay_mau(goc, dau_vao, **_):
    lenh = [sys.executable, str(goc / ".claude" / "hooks" / "chan_so_lieu_goc.py")]
    return subprocess.run(lenh, input=dau_vao, capture_output=True, check=False, cwd=goc)


def _chay_bai1(goc, dau_vao, tham_so=("data/goc", "data/hieu_chuan"), env=None):
    file = MODULE / os.getenv("CHAM", "solutions") / "bai1_hook_chan_ghi.py"
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(goc)} if env is None else env
    return subprocess.run([sys.executable, str(file), *tham_so], input=dau_vao, capture_output=True, check=False,
                          cwd=goc, env=env)


CHAY = pytest.mark.parametrize("chay", [_chay_mau, _chay_bai1], ids=["hook_mau", "bai1"])


def _sk(goc, duong_dan, tool="Edit", **them):
    o = "notebook_path" if tool == "NotebookEdit" else "file_path"
    return json.dumps({**DA.su_kien("edit", goc), "tool_name": tool, "tool_input": {o: duong_dan}, **them}).encode()


def _phai_chan(r):
    assert r.returncode == 2 and r.stderr.decode("utf-8").strip() and not r.stdout, r


def _phai_qua(r):
    assert r.returncode == 0 and not r.stdout and not r.stderr, r


@CHAY
@pytest.mark.parametrize("tool", ["Edit", "Write", "NotebookEdit"])
@pytest.mark.parametrize("duong_dan", ["{g}/data/goc/lo_LN-1200.csv", "{g}/data/goc/moi/sau.csv",
                                       "{g}/docs/../data/goc/a.csv", "{g}/data/da_xu_ly/../goc/a.csv",
                                       "data/goc/a.csv", "./docs/../data/goc/a.csv", "{g}/DATA/Goc/a.csv"])
def test_hook_chan(chay, tool, duong_dan, ban_sao):
    r = chay(ban_sao, _sk(ban_sao, duong_dan.format(g=ban_sao), tool))
    _phai_chan(r)
    assert "data/goc" in r.stderr.decode("utf-8")


@CHAY
@pytest.mark.parametrize("duong_dan", ["{g}/thong_ke_lo.py", "{g}/data/da_xu_ly/a.csv", "{g}/data/goc2/a.csv",
                                       "{g}/data/goc/../da_xu_ly/a.csv", "{g}/data/số liệu.csv", "thong_ke_lo.py"])
def test_hook_cho_qua(chay, duong_dan, ban_sao):
    _phai_qua(chay(ban_sao, _sk(ban_sao, duong_dan.format(g=ban_sao))))


@CHAY
def test_hook_duong_dan_tuong_doi_tinh_tu_cwd_cua_su_kien(chay, ban_sao):
    _phai_chan(chay(ban_sao, _sk(ban_sao, "goc/a.csv", cwd=str(ban_sao / "data"))))
    _phai_qua(chay(ban_sao, _sk(ban_sao, "goc/a.csv", cwd=str(ban_sao / "docs"))))


@CHAY
def test_hook_di_qua_lien_ket_tuong_trung(chay, ban_sao, tmp_path):
    lien_ket(ban_sao / "data" / "goc", ban_sao / "tat", thu_muc=True)
    lien_ket(ban_sao / "data" / "goc" / "lo_LN-1200.csv", ban_sao / "tat.csv")
    (tmp_path / "ngoai.csv").write_text("x", "utf-8")
    lien_ket(tmp_path / "ngoai.csv", ban_sao / "data" / "goc" / "ra_ngoai.csv")
    for p in ("tat/moi.csv", "tat.csv", "data/goc/ra_ngoai.csv"):
        _phai_chan(chay(ban_sao, _sk(ban_sao, str(ban_sao / p))))


@CHAY
def test_hook_khi_du_an_duoc_mo_qua_lien_ket(chay, ban_sao, tmp_path):
    lien_ket(ban_sao, tmp_path / "loi_tat", thu_muc=True)
    goc = tmp_path / "loi_tat"
    for viet in (goc, ban_sao):
        _phai_chan(chay(goc, _sk(goc, f"{viet}/data/goc/a.csv")))


@CHAY
@pytest.mark.parametrize("dau_vao", [
    b"", b"{hong", b"[]", b"null", b'"Edit"', b"\xff\xfe", b"{}", b'{"tool_name": "Edit"}', b'{"tool_name": 5}',
    b'{"tool_name": "Edit", "tool_input": null}', b'{"tool_name": "Edit", "tool_input": {}}',
    b'{"tool_name": "Edit", "tool_input": {"file_path": 5}}', b'{"tool_name": "Edit", "tool_input": {"file_path": " "}}',
    b'{"tool_name": "NotebookEdit", "tool_input": {"file_path": "/a"}}',
    b'{"tool_name": "Edit", "tool_input": {"file_path": "thieu_cwd.csv"}}',
    b'{"tool_name": "Edit", "tool_input": {"file_path": "/a\\u0000b"}}',
])
def test_hook_input_hong_thi_chan(chay, dau_vao, ban_sao):
    _phai_chan(chay(ban_sao, dau_vao))


@CHAY
def test_hook_khong_y_kien_voi_tool_khac(chay, ban_sao):
    _phai_qua(chay(ban_sao, json.dumps(DA.su_kien("bash", ban_sao)).encode()))


def test_bai1_nhieu_thu_muc_va_neu_dung_ten(ban_sao):
    r = _chay_bai1(ban_sao, _sk(ban_sao, f"{ban_sao}/data/hieu_chuan/a.csv"))
    _phai_chan(r)
    assert "data/hieu_chuan" in r.stderr.decode("utf-8")
    _phai_qua(_chay_bai1(ban_sao, _sk(ban_sao, f"{ban_sao}/data/hieu_chuan/a.csv"), tham_so=("data/goc",)))


def test_bai1_cau_hinh_sai_thi_chan(ban_sao):
    sk = _sk(ban_sao, f"{ban_sao}/thong_ke_lo.py")
    _phai_chan(_chay_bai1(ban_sao, sk, tham_so=()))
    _phai_chan(_chay_bai1(ban_sao, sk, env={k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}))


# ---------- Script bài 3 ----------

def test_s3_lenh_shell_lot_qua_hook_cua_edit(ban_sao):
    """Cùng một file: Edit bị chặn, còn lệnh shell không bị hook nào xét và ghi được thật."""
    file = ban_sao / "data" / "goc" / "lo_LN-1200.csv"
    truoc = file.read_text("utf-8")
    assert S3.xet_su_kien(DA.su_kien("edit", ban_sao), ban_sao)[0] == "chặn"
    bash = DA.su_kien("bash", ban_sao)
    assert S3.chon_hook(DA.settings(ban_sao), "Bash") == []
    assert S3.xet_su_kien(bash, ban_sao) == ("đi tiếp", "")
    subprocess.run(bash["tool_input"]["command"], shell=True, cwd=ban_sao, check=True)
    assert file.read_text("utf-8") != truoc


def test_s3_hook_mat_file_van_chan_nho_onfailure(ban_sao):
    (ban_sao / ".claude" / "hooks" / "chan_so_lieu_goc.py").unlink()
    sk = {**DA.su_kien("edit", ban_sao), "tool_input": {"file_path": str(ban_sao / "thong_ke_lo.py")}}
    # python báo mã 2 khi không mở được script, nên dùng mã 1 để thấy riêng tác dụng của onFailure
    assert S3.xet_su_kien(sk, ban_sao)[0] == "chặn"
    assert S3.ket_cuc(1, "", "block") == "chặn" and S3.ket_cuc(1) == "đi tiếp"


@pytest.mark.parametrize("matcher, tool, khop", [
    ("Edit|Write", "Write", True), ("Edit, Write", "Write", True), ("Edit|Write", "NotebookEdit", False),
    ("mcp__ptn", "mcp__ptn__tra_lich", False), ("mcp__ptn__.*", "mcp__ptn__tra_lich", True),
    ("Edit.*", "NotebookEdit", True), ("^Edit$", "NotebookEdit", False), ("", "Bash", True), ("*", "Bash", True),
])
def test_s3_matcher(matcher, tool, khop):
    assert S3.khop_matcher(matcher, tool) is khop


def test_s3_ket_cuc_voi_json():
    def j(qd):
        return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": qd}})
    assert S3.ket_cuc(0, j("deny")) == "chặn" and S3.ket_cuc(1, j("deny")) == "chặn"
    assert S3.ket_cuc(2, j("allow")) == "chặn" and S3.ket_cuc(0, j("ask")) == "hỏi bạn"
    assert S3.ket_cuc(1, j("allow"), "block") == "chặn"
    assert S3.ket_cuc(0, "{hỏng}") == "đi tiếp" and S3.ket_cuc(0, "{hỏng}", "block") == "chặn"


# ---------- Script bài 4, 5 và đầu ra của mọi script ----------

def test_s4_duong_dan_trong_mcp_json_tro_toi_may_chu_module_10():
    (cau_hinh,) = DA.doc_json(MAU / ".mcp.json")["mcpServers"].values()
    (file,) = [a for a in cau_hinh["args"] if a.endswith(".py")]
    assert (MAU / file).resolve() == ROOT / "modules" / "10-mcp" / "python" / "may_chu_ptn.py"
    assert (MAU / file).is_file()


def test_s4_mo_bien():
    assert S4.mo_bien("${A}/${B:-x}/${C}", {"A": "1"}) == "1/x/${C}"
    assert S4.mo_bien("${B:-x}", {"B": ""}) == ""  # đặt rỗng vẫn tính là đã đặt


def test_s4_chay_that_qua_stdio(capsys):
    asyncio.run(S4.main())
    dong = {d.split()[0]: d.split()[-1] for d in capsys.readouterr().out.splitlines() if "->" in d}
    assert dong == {"mcp__ptn__tra_lich": "allow", "mcp__ptn__xem_mau": "allow", "mcp__ptn__ghi_nhat_ky": "ask"}


def test_s5_lenh_luon_co_gioi_han():
    lenh = S5.tao_lenh("Hỏi; rm -rf x", ["Read"], toi_da_luot=3, tran_usd=0.1, schema={"type": "object"})
    assert lenh[:3] == ["claude", "-p", "Hỏi; rm -rf x"]  # câu hỏi là MỘT tham số, không thành cú pháp shell
    for co, gia_tri in {"--permission-mode": "dontAsk", "--allowedTools": "Read", "--max-turns": "3",
                        "--max-budget-usd": "0.10", "--output-format": "json", "--json-schema": '{"type": "object"}'}.items():
        assert lenh[lenh.index(co) + 1] == gia_tri


@pytest.mark.parametrize("hoi, cong_cu, luot, tran", [("a", ["Bash"], 1, 1), ("a", ["mcp__*"], 1, 1), ("a", [], 0, 1),
                                                      ("a", [], 1, 0), (" ", [], 1, 1), ("--bare", [], 1, 1)])
def test_s5_tu_choi_lenh_khong_gioi_han(hoi, cong_cu, luot, tran):
    with pytest.raises(ValueError):
        S5.tao_lenh(hoi, cong_cu, toi_da_luot=luot, tran_usd=tran)


@pytest.mark.parametrize("script, phai_co", [
    (S1, ["docs/huong_dan_cu.md", "không kiểm chứng được"]),
    (S2, ["deny, do luật Bash(git *)", "allow, do luật Bash(git log *) + Bash(wc *)"]),
    (S3, ["mã 1                     -> đi tiếp", "8 -> 9"]),
    (S5, ["claude -p", "loi_api"]),
], ids=["01", "02", "03", "05"])
def test_script_in_dung_dieu_bai_hoc_noi(script, phai_co, capsys):
    script.main()
    out = capsys.readouterr().out
    assert all(x in out for x in phai_co), out


# ---------- Bài 2 ----------

@pytest.mark.parametrize("luat, tool, lenh, mong", [
    ({"deny": ["Bash(git *)"], "allow": ["Bash(git log *)"]}, "Bash", "git log -5", "deny"),   # deny rộng thắng
    ({"ask": ["Bash(git *)"], "allow": ["Bash(git log)"]}, "Bash", "git log", "ask"),
    ({"deny": ["Bash(rm *)"], "ask": ["Bash"]}, "Bash", "rm x", "deny"),
    ({"allow": ["Read"]}, "Edit", None, "ask"),
    ({}, "Read", None, "ask"),
    ({"allow": ["Read"]}, "Read", None, "allow"),
    ({"deny": ["Bash(*)"]}, "Bash", "echo $HOME", "deny"),
    ({"allow": ["Bash(*)"]}, "Bash", "echo $HOME", "allow"),
    ({"allow": ["Bash"]}, "Bash", "echo $HOME", "allow"),
    ({"allow": ["Bash(git log *)"]}, "Bash", "git log", "allow"),
    ({"allow": ["Bash(git log *)"]}, "Bash", "git logx", "ask"),
    ({"allow": ["Bash(git log *)"]}, "Bash", "  git log -5 ", "allow"),
    ({"allow": ["Bash(* --help *)"]}, "Bash", "npm --help", "ask"),
    ({"allow": ["Bash(git log)"]}, "Bash", "git log -5", "ask"),
    ({"allow": ["Bash(a.c *)"]}, "Bash", "abc x", "ask"),                                      # dấu . không phải regex
    ({"allow": ["Bash(git log *)"]}, "Bash", "git log && rm -rf x", "ask"),
    ({"allow": ["Bash(git log *)", "Bash(wc *)"]}, "Bash", "git log | wc -l", "allow"),
    ({"allow": ["Bash(git log *)"]}, "Bash", "git log $(rm x)", "ask"),
    ({"allow": ["Bash(git log *)"], "deny": ["Bash(rm *)"]}, "Bash", "git log; rm x", "deny"),
    ({"allow": ["Bash(git log *)"], "ask": ["Bash(rm *)"]}, "Bash", "git log; rm x", "ask"),
    ({"deny": ["Bash(rm *)"], "allow": ["Bash"]}, "Bash", "rm $HOME/x", "deny"),
    ({"allow": ["mcp__ptn__tra_lich"]}, "mcp__ptn__tra_lich", None, "allow"),
    ({"allow": ["mcp__ptn__tra_lich"]}, "mcp__ptn__ghi_nhat_ky", None, "ask"),
    ({"allow": ["mcp__ptn__tra"]}, "mcp__ptn__tra_lich", None, "ask"),
    ({"allow": ["mcp__ptn__*"]}, "mcp__ptn__tra_lich", None, "allow"),
    ({"allow": ["mcp__ptn"]}, "mcp__ptn__tra_lich", None, "allow"),
    ({"allow": ["mcp__ptn", "mcp__ptn__*"]}, "mcp__ptn2__tra_lich", None, "ask"),
    ({"allow": ["mcp__ptn__*"], "deny": ["mcp__ptn__ghi_nhat_ky"]}, "mcp__ptn__ghi_nhat_ky", None, "deny"),
    ({"allow": ["*", "mcp__*"]}, "mcp__ptn__tra_lich", None, "ask"),
    ({"deny": ["mcp__*"], "allow": ["mcp__ptn__tra_lich"]}, "mcp__ptn__tra_lich", None, "deny"),
    ({"deny": ["*"], "allow": ["Read"]}, "Read", None, "deny"),
])
def test_bai2_xet_quyen(luat, tool, lenh, mong):
    assert nap("bai2_xet_quyen").xet_quyen(luat, tool, {} if lenh is None else {"command": lenh}) == mong


# ---------- Bài 3 ----------

def _mau(ten):
    return (MODULE / "data" / "ket_qua" / f"{ten}.json").read_text("utf-8")


def test_bai3_thanh_cong():
    kq = nap("bai3_doc_ket_qua").doc_ket_qua(_mau("thanh_cong"))
    assert kq.noi_dung.startswith("Lò LN-1200") and kq.chi_phi_usd == 0.0021 and kq.bi_tu_choi == []


def test_bai3_bao_tool_bi_tu_choi():
    assert nap("bai3_doc_ket_qua").doc_ket_qua(_mau("bi_tu_choi")).bi_tu_choi == ["mcp__ptn__ghi_nhat_ky"]


def _loi(chu, chua=(), chi_phi=None, **kw):
    b3 = nap("bai3_doc_ket_qua")
    with pytest.raises(b3.LoiChay) as e:
        b3.doc_ket_qua(chu, **kw)
    assert all(x in str(e.value) for x in chua), str(e.value)
    assert e.value.chi_phi_usd == chi_phi and (chi_phi is None) == (e.value.chi_phi_usd is None)


def test_bai3_is_error_thang_subtype():
    _loi(_mau("loi_api"), ["success", "giới hạn tốc độ"], chi_phi=0.0)


def test_bai3_het_luot_van_tra_chi_phi():
    _loi(_mau("het_luot"), ["error_max_turns", "số lượt tối đa"], chi_phi=0.0064)


@pytest.mark.parametrize("doi", [{"is_error": None}, {"is_error": "BO"}, {"is_error": "false"},
                                 {"subtype": "error_max_budget_usd"}, {"subtype": "BO"}])
def test_bai3_khong_chac_thanh_cong_thi_la_loi(doi):
    kq = {k: v for k, v in {**json.loads(_mau("thanh_cong")), **doi}.items() if v != "BO"}
    _loi(json.dumps(kq), chi_phi=0.0021)


@pytest.mark.parametrize("chu", ["", "Not logged in", "[]", "null"])
def test_bai3_khong_phai_object_json(chu):
    _loi(chu)


def test_bai3_cau_truc():
    b3 = nap("bai3_doc_ket_qua")
    assert b3.doc_ket_qua(_mau("co_cau_truc"), can_cau_truc=True).noi_dung == {"cao_nhat": 1001.0, "so_lan_do": 6}
    _loi(_mau("thieu_cau_truc"), chi_phi=0.0021, can_cau_truc=True)
    rong = {**json.loads(_mau("co_cau_truc")), "structured_output": []}
    assert b3.doc_ket_qua(json.dumps(rong), can_cau_truc=True).noi_dung == []


@pytest.mark.parametrize("gia, mong", [("BO", None), (None, None), ("0.1", None), (True, None), (0, 0.0), (1, 1.0)])
def test_bai3_chi_phi_khong_biet_khac_0(gia, mong):
    kq = {k: v for k, v in {**json.loads(_mau("thanh_cong")), "total_cost_usd": gia}.items() if v != "BO"}
    doc = nap("bai3_doc_ket_qua").doc_ket_qua(json.dumps(kq)).chi_phi_usd
    assert doc == mong and (doc is None) == (mong is None)
