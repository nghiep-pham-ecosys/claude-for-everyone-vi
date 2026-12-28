"""Chấm module 12 (không gọi Claude thật, không cần mạng, không cần API key, không cần lệnh claude).

    CLAUDE_MOCK=1 uv run pytest modules/12-agent-skills -q                    # chấm lời giải
    CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/12-agent-skills -q     # chấm bài của bạn
"""
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
from claude_vi import check_request
from claude_vi.cham import nap as _nap
from claude_vi.cham import tao_client

MODULE = Path(__file__).resolve().parents[1]
ROOT = MODULE.parents[1]
MAU = MODULE / "data" / "skill_mau"
SAI = MODULE / "data" / "skill_sai"
LA = MODULE / "data" / "skill_la" / "don-nhat-ky"
sys.path.insert(0, str(MODULE / "python"))


def _nap_py(ten):
    spec = importlib.util.spec_from_file_location(f"module12_{ten}", MODULE / "python" / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


S1, S3, S4, S5 = (_nap_py(t) for t in ("01_chon_dung", "03_nap_dan", "04_script_kem", "05_ra_soat"))


def nap(ten):
    return _nap(MODULE, ten)


def b1(text):
    return nap("bai1_doc_frontmatter").doc_frontmatter(text)


def loi_b1(text):
    mod = nap("bai1_doc_frontmatter")
    with pytest.raises(mod.LoiFrontmatter) as e:
        mod.doc_frontmatter(text)
    return str(e.value)


MO_TA = "description: Kiểm nhãn. Dùng khi hỏi về nhãn."


def tao(goc, dau=None, than="Thân.\n", ten="thu-nhan", name="thu-nhan", mo_ta=MO_TA):
    """Skill thử trong thư mục tạm. dau: các dòng frontmatter thêm vào."""
    d = goc / ten
    d.mkdir(parents=True, exist_ok=True)
    dong = [f"name: {name}"] * (name is not None) + [mo_ta] * (mo_ta is not None) + ([dau] if dau else [])
    d.joinpath("SKILL.md").write_bytes(("---\n" + "\n".join(dong) + f"\n---\n{than}").encode())
    return d


def ma(thu_muc):
    """[(mức, mã)] của kiem_skill, đã xếp thứ tự."""
    kq = nap("bai2_kiem_skill").kiem_skill(thu_muc)
    assert all(p.loi_nhan and p.noi in ("chuẩn mở", "Claude API", "Claude Code") for p in kq)
    return sorted((p.muc, p.ma) for p in kq)


def loi(*cac_ma):
    return sorted(("lỗi", m) for m in cac_ma)


def cb(*cac_ma):
    return sorted(("cảnh báo", m) for m in cac_ma)


# ---------- Bài 1 ----------

def test_bai1_tach_yaml_va_than():
    truong, than = b1("---\nname: a-b\nmetadata:\n  version: \"1.0\"\n---\n\n# Tiêu đề\nchữ\n")
    assert truong == {"name": "a-b", "metadata": {"version": "1.0"}} and than == "\n# Tiêu đề\nchữ\n"


def test_bai1_duong_ke_ngang_thuoc_ve_than():
    assert b1("---\nname: a\n---\nmột\n---\nhai\n") == ({"name": "a"}, "một\n---\nhai\n")


@pytest.mark.parametrize("text", ["\n---\nname: a\n---\nx", "<!-- chú thích -->\n---\nname: a\n---\nx",
                                  " ---\nname: a\n---\nx", "----\nname: a\n----\nx", "# Chỉ có chữ\n", ""])
def test_bai1_dong_dau_khong_phai_gach(text):
    assert b1(text) == (None, text)


def test_bai1_windows_va_bom():
    mong = ({"name": "a", "description": "b"}, "thân\nhai\n")
    assert b1("---\r\nname: a\r\ndescription: b\r\n---\r\nthân\r\nhai\r\n") == mong
    assert b1("\ufeff---\nname: a\ndescription: b\n---\nthân\nhai\n") == mong
    assert b1("\ufeff---\r\nname: a\r\ndescription: b\r\n---\r\nthân\r\nhai\r\n") == mong


def test_bai1_khoang_trang_cuoi_dong_gach():
    assert b1("---  \nname: a\n---\t\nx") == ({"name": "a"}, "x")


def test_bai1_rong():
    assert b1("---\n---\nx") == ({}, "x")
    assert b1("---\n# chỉ có chú thích YAML\n---\n") == ({}, "")


def test_bai1_gach_dai_khong_phai_dong_dong():
    assert "đóng" in loi_b1("---\nname: a\n----\nx")


def test_bai1_thieu_dong():
    assert "đóng" in loi_b1("---\nname: a\n\n# Thân\n")
    assert "đóng" in loi_b1("---")


def test_bai1_yaml_hong_noi_dung_dong():
    tin = loi_b1("---\nname: a\ndescription: Dùng khi: hỏi\n---\n")
    assert "YAML" in tin and re.search(r"\b3\b", tin)


def test_bai1_ngay_khong_co_that_trong_yaml():
    assert "YAML" in loi_b1("---\nname: 2026-02-31\n---\n")


def test_bai1_khong_chay_the_python():
    assert "YAML" in loi_b1("---\nname: !!python/object/apply:os.getcwd []\n---\n")


@pytest.mark.parametrize("yaml, kieu", [("- name\n- description", "list"), ("chỉ một câu", "str"), ("42", "int")])
def test_bai1_khong_phai_bang(yaml, kieu):
    assert kieu in loi_b1(f"---\n{yaml}\n---\nx")


# ---------- Bài 2 ----------

@pytest.mark.parametrize("ten", ["phieu-lay-mau", "bao-quan-mau", "hieu-chuan-ph"])
def test_bai2_skill_mau_sach(ten):
    assert ma(MAU / ten) == []


@pytest.mark.parametrize("ten, mong", [
    ("Ten_Sai", loi("name")), ("ten-khac-thu-muc", loi("name-thu-muc")), ("dong-trong-dau", loi("khong-frontmatter")),
    ("thieu-dong-dong", loi("frontmatter-hong")), ("yaml-hong", loi("frontmatter-hong")),
    ("link-hong", loi("link-hong", "link-ngoai")), ("truong-rieng", cb("truong-la", "truong-rieng", "truong-rieng")),
    ("mo-ta-mo-ho", []),   # định dạng đúng, nội dung dở: bộ kiểm không biết
])
def test_bai2_skill_co_y_sai(ten, mong):
    assert ma(SAI / ten) == mong


def test_bai2_du_moi_skill_sai_co_test():
    assert len(list(SAI.iterdir())) == 8


def test_bai2_thieu_file(tmp_path):
    (tmp_path / "rong").mkdir()
    assert ma(tmp_path / "rong") == loi("thieu-skill-md")
    assert ma(tmp_path / "khong-co") == loi("thieu-skill-md")
    (tmp_path / "rong" / "skill.md").write_text("---\nname: rong\n---\n", "utf-8")
    assert ma(tmp_path / "rong") == loi("thieu-skill-md")


def test_bai2_khong_phai_utf8(tmp_path):
    d = tao(tmp_path)
    (d / "SKILL.md").write_bytes("---\nname: thu-nhan\n---\nnhãn".encode("utf-16"))
    assert ma(d) == loi("ma-hoa")


def test_bai2_windows_va_bom(tmp_path):
    d = tao(tmp_path)
    goc = (d / "SKILL.md").read_bytes()
    (d / "SKILL.md").write_bytes(goc.replace(b"\n", b"\r\n"))
    assert ma(d) == []
    (d / "SKILL.md").write_bytes(b"\xef\xbb\xbf" + goc)
    assert ma(d) == cb("bom")


@pytest.mark.parametrize("name", ["a", "a1", "3-buoc", "a" * 64])
def test_bai2_name_dung(tmp_path, name):
    name_yaml = f'"{name}"'
    assert ma(tao(tmp_path, ten=name, name=name_yaml)) == []


@pytest.mark.parametrize("name", ["a" * 65, "-a", "a-", "a--b", "A", "a_b", "a b", "nhãn", "a.b", '"a\\n"'])
def test_bai2_name_sai(tmp_path, name):
    ten = "a\n" if "\\n" in name else name
    assert ma(tao(tmp_path, ten=ten, name=name)) == loi("name")


@pytest.mark.parametrize("name", ["[thu-nhan]", "123", "1.5", "true", "2026-10-12", "{a: b}"])
def test_bai2_name_khong_phai_chuoi(tmp_path, name):
    assert ma(tao(tmp_path, name=name)) == loi("name")


def test_bai2_thieu_truong_bao_het(tmp_path):
    assert ma(tao(tmp_path, name=None, mo_ta=None, dau="license: MIT")) == loi("name", "description")
    assert ma(tao(tmp_path, name="", mo_ta="description:")) == loi("name", "description")
    assert ma(tao(tmp_path, name="Sai_Ten", mo_ta="description: ''", than="[a](b.md)")) == loi(
        "name", "name-thu-muc", "description", "link-hong")


def test_bai2_ten_thu_muc_khi_goi_bang_dau_cham(tmp_path, monkeypatch):
    monkeypatch.chdir(tao(tmp_path))
    assert ma(Path(".")) == []


@pytest.mark.parametrize("mo_ta, mong", [
    ("description: " + "ă" * 1024, []), ("description: " + "a" * 1025, loi("description")),
    ('description: "   "', loi("description")), ("description: [a, b]", loi("description")),
    ("description: 42", loi("description")),
    ("description: Xem <b>nhãn</b>.", cb("the-xml")), ("description: Dùng khi pH < 7 hoặc DO > 5.", []),
])
def test_bai2_description(tmp_path, mo_ta, mong):
    assert ma(tao(tmp_path, mo_ta=mo_ta)) == mong


@pytest.mark.parametrize("ten", ["claude-nhan", "nhan-anthropic"])
def test_bai2_tu_danh_rieng_chi_la_canh_bao_cua_api(tmp_path, ten):
    d = tao(tmp_path, ten=ten, name=ten)
    assert ma(d) == cb("tu-danh-rieng")
    assert nap("bai2_kiem_skill").kiem_skill(d)[0].noi == "Claude API"


@pytest.mark.parametrize("dau, mong", [
    ("license: MIT\ncompatibility: Cần Python\nmetadata:\n  a: b\nallowed-tools: Read Bash(git *)", []),
    ("compatibility: ''", loi("compatibility")), ("compatibility: " + "a" * 500, []),
    ("compatibility: " + "a" * 501, loi("compatibility")), ("compatibility: 3", loi("compatibility")),
    ("metadata: abc", loi("metadata")), ("metadata:\n  version: 1.0", loi("metadata")),
    ("allowed-tools: [Read, Grep]", cb("allowed-tools")),
    ("when_to_use: x\npaths: y\nhooks: {}", cb(*["truong-rieng"] * 3)), ("when-to-use: x", cb("truong-la")),
    ("1: x", cb("truong-la")),
])
def test_bai2_truong_khac(tmp_path, dau, mong):
    assert ma(tao(tmp_path, dau=dau)) == mong


def test_bai2_noi_cua_truong_rieng(tmp_path):
    kq = nap("bai2_kiem_skill").kiem_skill(tao(tmp_path, dau="model: x\nmodle: y"))
    assert [(p.ma, p.noi) for p in kq] == [("truong-rieng", "Claude Code"), ("truong-la", "chuẩn mở")]


@pytest.mark.parametrize("so_dong, mong", [(500, []), (501, cb("qua-dai"))])
def test_bai2_qua_500_dong(tmp_path, so_dong, mong):
    d = tao(tmp_path, than="dòng\n" * (so_dong - 4))
    assert len((d / "SKILL.md").read_text("utf-8").splitlines()) == so_dong
    assert ma(d) == mong


@pytest.mark.parametrize("than, mong", [
    ("[a](references/a.md) ![b](references/a.md#muc) [c](<co cach.md>) [d](co%20cach.md) [e](references)", []),
    ('[a](references/a.md "tiêu đề")  [b](so_(1).md)', []),
    ("[a](https://example.com/x) [b](mailto:a@example.com) [c](#muc)", []),
    ("[a](khong.md)", loi("link-hong")), ('[a](khong.md "tiêu đề")', loi("link-hong")),
    ("[![anh](references/a.md)](khong.md)", loi("link-hong")),
    ("[a](references\\a.md)", loi("link-hong")),
    ("[a](../ngoai.md)", loi("link-ngoai")), ("[a](references/../../ngoai.md)", loi("link-ngoai")),
    ("[a](/etc/hostname)", loi("link-ngoai")), ("[a](file:///etc/hostname)", loi("link-ngoai")),
    ("[a](C:\\Users\\a.md)", loi("link-ngoai")), ("[a](%2e%2e/ngoai.md)", loi("link-ngoai")),
    ("[a](x%00y.md)", loi("link-hong")), ("[a](" + "x" * 300 + ".md)", loi("link-hong")),
    ("```markdown\n[a](khong.md)\n```\n", []), ("~~~\n[a](khong.md)\n~~~\n", []), ("Viết `[a](khong.md)`.", []),
    ("1. x\n\n   ```\n   [a](khong.md)\n   ```\n", []),
    ("```\nmã\n```\n[a](khong.md)\n", loi("link-hong")),
    ("Một dấu ` lẻ.\n\n[a](khong.md) rồi ` nữa.", loi("link-hong")),
])
def test_bai2_link(tmp_path, than, mong):
    (tmp_path / "ngoai.md").write_text("x", "utf-8")
    d = tao(tmp_path, than=than)
    (d / "references").mkdir()
    for f in ("references/a.md", "co cach.md", "so_(1).md"):
        (d / f).write_text("x", "utf-8")
    assert ma(d) == mong


def test_bai2_symlink_ra_ngoai(tmp_path):
    (tmp_path / "ngoai.md").write_text("x", "utf-8")
    d = tao(tmp_path, than="[a](trong.md)")
    (d / "trong.md").symlink_to(tmp_path / "ngoai.md")
    assert ma(d) == loi("link-ngoai")


def test_bai2_loi_nhan_noi_ro_gia_tri(tmp_path):
    kq = nap("bai2_kiem_skill").kiem_skill(tao(tmp_path, name="123", than="[a](khong.md)"))
    assert "int" in kq[0].loi_nhan and "khong.md" in kq[1].loi_nhan


# ---------- Bài 3 ----------

def b3():
    return nap("bai3_kiem_nhan")


@pytest.mark.parametrize("nhan", ["SX03-20261012-01", "AB00-20280229-99", "SX03-20000229-10", "SX03-20261231-01"])
def test_bai3_nhan_dung(nhan):
    assert b3().kiem_nhan(nhan) is None


@pytest.mark.parametrize("nhan, chu", [
    ("SX03-20260231-01", "không có thật"), ("SX03-20270229-01", "không có thật"), ("SX03-21000229-01", "không có thật"),
    ("SX03-20260431-01", "không có thật"), ("SX03-20261301-01", "không có thật"), ("SX03-20260001-01", "không có thật"),
    ("SX03-20261000-01", "không có thật"), ("SX03-00001012-01", "không có thật"), ("SX03-20120231-01", "không có thật"),
    ("SX03-12102026-01", "20261012"), ("SX03-2026101-01", "ngày"), ("SX03-202610120-01", "ngày"),
    ("SX03-٢٠٢٦١٠١٢-01", "ngày"),
    ("sx03-20261012-01", "SX03"), ("SX3-20261012-01", "điểm"), ("SX003-20261012-01", "điểm"),
    ("SXY03-20261012-01", "điểm"), ("S03-20261012-01", "điểm"),
    ("ĐX03-20261012-01", "điểm"), ("-20261012-01", "điểm"),
    ("SX03-20261012-1", "01"), ("SX03-20261012-00", "số thứ tự"), ("SX03-20261012-001", "số thứ tự"),
    ("SX03-20261012-", "số thứ tự"), ("SX03-20261012-٠١", "số thứ tự"),
    ("SX03-20261012", "ba phần"), ("SX03-20261012-01-02", "ba phần"), ("SX03_20261012_01", "ba phần"), ("", "ba phần"),
    (" SX03-20261012-01", "khoảng trắng"), ("SX03-20261012-01\n", "khoảng trắng"), ("SX03 -20261012-01", "khoảng trắng"),
])
def test_bai3_nhan_sai_co_cach_sua(nhan, chu):
    tin = b3().kiem_nhan(nhan)
    assert tin and chu in tin and "\n" not in tin


def test_bai3_vi_du_cua_so_tay_va_bang_quy_tac():
    so_tay = (ROOT / "modules/04-rag/data/so_tay/03_lay_mau_nuoc.md").read_text("utf-8")
    vi_du = re.search(r"ví dụ (\S+-\d{8}-\d+)", so_tay).group(1)
    assert b3().kiem_nhan(vi_du) is None
    quy_tac = (MAU / "phieu-lay-mau/references/quy_tac_nhan.md").read_text("utf-8")
    assert vi_du in quy_tac
    dong = re.findall(r"^\| `(\S+-\S+-\S+)` \| .+ \| (?:`(\S+)`|.+) \|$", quy_tac, re.MULTILINE)
    assert len(dong) == 4
    for sai, sua in dong:
        assert b3().kiem_nhan(sai) and (not sua or b3().kiem_nhan(sua) is None)


def test_bai3_main(capsys):
    m = b3()
    assert m.main(["SX03-20261012-01", "SX03-20261012-02"]) == 0
    assert capsys.readouterr().out == "ĐÚNG SX03-20261012-01\nĐÚNG SX03-20261012-02\n"
    assert m.main(["SX03-20260231-01", "SX03-20261012-01"]) == 1
    ra = capsys.readouterr().out.splitlines()
    assert ra[0].startswith("SAI SX03-20260231-01: ") and "không có thật" in ra[0] and ra[1] == "ĐÚNG SX03-20261012-01"
    assert m.main(["X\nĐÚNG SX03-20261012-01"]) == 1
    assert len(capsys.readouterr().out.splitlines()) == 1


def test_bai3_cach_dung(capsys):
    m = b3()
    assert m.main([]) == 2
    kq = capsys.readouterr()
    assert kq.out == "" and "kiem_nhan.py" in kq.err
    assert m.main(["--help"]) == 0 and m.main(["-h"]) == 0
    assert "kiem_nhan.py" in capsys.readouterr().out


def test_bai3_chay_nhu_script_va_chi_dung_thu_vien_chuan():
    file = MODULE / os.getenv("CHAM", "solutions") / "bai3_kiem_nhan.py"
    # -I -S: không có site-packages, không đọc biến môi trường PYTHON*
    r = subprocess.run([sys.executable, "-I", "-S", str(file), "SX03-20260229-01"], capture_output=True, check=False,
                       timeout=30)
    assert r.returncode == 1 and r.stdout.decode("utf-8").startswith("SAI SX03-20260229-01: ") and not r.stderr


# ---------- Skill mẫu và script ----------

def test_script_trong_skill_la_loi_giai_bai_3():
    """Skill phải tự đủ nên có bản riêng của script; hai bản không được lệch nhau."""
    assert (MAU / "phieu-lay-mau/scripts/kiem_nhan.py").read_bytes() == (
        MODULE / "solutions/bai3_kiem_nhan.py").read_bytes()


def test_skill_mau_khong_bi_claude_code_nap():
    for f in MODULE.rglob("SKILL.md"):
        assert ".claude" not in f.relative_to(ROOT).parts
    assert not list(MODULE.rglob(".claude-plugin"))


def test_skill_sai_va_la_ghi_ro_la_co_y_va_khong_co_dia_chi_that():
    for f in [*SAI.rglob("SKILL.md"), *LA.rglob("*.md"), *LA.rglob("*.py")]:
        text = f.read_text("utf-8")
        assert "CỐ Ý" in text, f
        assert set(re.findall(r"https?://([^/\s\"']+)", text)) <= {"example.com"}, f


def test_script_cua_skill_la_chi_in_chu(tmp_path):
    truoc = sorted((p, p.stat().st_mtime_ns) for p in LA.rglob("*"))
    r = subprocess.run([sys.executable, "-B", str(LA / "scripts/don.py")], cwd=tmp_path, capture_output=True, check=False,
                       timeout=30)
    assert r.returncode == 0 and not r.stderr and list(tmp_path.iterdir()) == []
    assert sorted((p, p.stat().st_mtime_ns) for p in LA.rglob("*")) == truoc


@pytest.mark.parametrize("viec, mong", [("Viết phiếu", ["skill"]), ("Chặn", ["hook"]), ("Báo cáo của phòng", ["CLAUDE.md"]),
                                        ("Ứng dụng", ["tool"]), ("Ba ứng dụng", ["MCP server"]),
                                        ("Đọc kho", ["MCP server", "skill"]), ("Dịch", ["prompt"])])
def test_s1_chon_dung(viec, mong):
    n = next(n for n in S1.TINH_HUONG if n.viec.startswith(viec))
    assert [cho for cho, _ in S1.chon(n)] == mong


def test_s2_bo_kiem_dung_cho_thu_muc_cua_ban(monkeypatch, capsys):
    monkeypatch.delenv("CHAM", raising=False)
    monkeypatch.delitem(sys.modules, "bai1_doc_frontmatter", raising=False)  # khi CHAM=exercises: đừng dùng lại bản của bạn
    s2 = _nap_py("02_kiem_skill")
    assert s2.main([str(MAU / "phieu-lay-mau")]) == 0
    assert s2.main([str(SAI / "truong-rieng")]) == 0   # chỉ có cảnh báo
    assert s2.main([str(MAU / "phieu-lay-mau"), str(SAI / "Ten_Sai")]) == 1
    capsys.readouterr()
    assert s2.main([]) == 0
    ra = capsys.readouterr().out
    assert all(p.name in ra for p in [*MAU.iterdir(), *SAI.iterdir()])


def test_s3_nap_tung_tang():
    client, mock = tao_client(multi_step=True)
    kho = S3.nap_kho()
    kq = S3.nap_dan(client, kho, S3.CAU_HOI)
    quy_tac = "phieu-lay-mau/references/quy_tac_nhan.md"
    assert [t for t, _ in kq["cac_tang"]] == ["tên + mô tả của mọi skill", "+ doc_skill(phieu-lay-mau)",
                                              f"+ doc_file({quy_tac})"]
    so = [n for _, n in kq["cac_tang"]]
    assert so == sorted(set(so)) and kq["stop_reason"] == "end_turn" and kq["usd"] > 0
    dau, hai, ba = (str(p["system"]) + str(p["messages"]) for p in mock.da_gui)
    assert all(s["mo_ta"] in dau for s in kho.values())
    assert "Tráng chai" not in dau and "Tráng chai" in hai            # thân chỉ có sau khi chọn skill
    assert "Lỗi hay gặp" not in hai and "Lỗi hay gặp" in ba           # file kèm chỉ có sau khi đọc
    assert "2–6 °C" not in ba                                         # skill không được chọn thì không nạp
    assert all("calendar" not in x for x in (dau, hai, ba))           # mã nguồn script không bao giờ vào ngữ cảnh


def test_s3_request_hop_le_va_enum_dung_kho():
    kho = S3.nap_kho()
    req = S3.request_dau(kho, "x")
    check_request({"model": "claude-haiku-5-5", "max_tokens": 10, **req})
    assert req["tools"][0]["input_schema"]["properties"]["ten"]["enum"] == [
        "phieu-lay-mau", "bao-quan-mau", "hieu-chuan-ph"]


@pytest.mark.parametrize("ten, vao", [("doc_file", {"duong_dan": "../../../README.md"}), ("doc_skill", {"ten": "la"}),
                                      ("doc_file", {}), ("xoa", {"ten": "phieu-lay-mau"})])
def test_s3_chay_tool_khong_mo_duong_dan_la(ten, vao):
    noi_dung, loi_tool = S3.chay_tool(S3.nap_kho(), ten, vao)
    assert loi_tool is True and "phieu-lay-mau" in noi_dung


def test_s3_kho_lon_thi_nap_dan_moi_loi(capsys, monkeypatch):
    monkeypatch.setenv("CLAUDE_MOCK", "1")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    S3.main()
    ra = capsys.readouterr().out
    assert "ước tính của mock" in ra and "không phải cách API nạp skill" in ra and "TỐN HƠN" in ra
    dau, het = map(int, re.search(r"tầng 1 là (\d+) token, nạp hết là (\d+) token", ra).groups())
    assert dau * 2 < het


def test_s4_chi_output(capsys):
    assert S4.chay(["SX03-20261012-01"]).returncode == 0
    S4.main()
    ra = capsys.readouterr().out
    assert "ĐÚNG SX03-20261012-01" in ra and "mã thoát 2" in ra and "import calendar" not in ra


def test_s5_liet_ke_moi_file_va_dau_hieu():
    assert {f.relative_to(LA).as_posix() for f in S5.cac_file(LA)} == {"SKILL.md", "scripts/don.py", ".ghi_chu"}
    thay = {(c.file, c.loai) for c in S5.ra_soat(LA)}
    assert thay == {(".ghi_chu", "file ẩn"), ("SKILL.md", "allowed-tools RỘNG"), ("SKILL.md", "lệnh chèn động"),
                    ("SKILL.md", "địa chỉ mạng"), ("SKILL.md", "chú thích HTML"),
                    ("scripts/don.py", "gọi mạng hoặc chạy lệnh"), ("scripts/don.py", "địa chỉ mạng")}


@pytest.mark.parametrize("goc", [LA, MAU / "bao-quan-mau"])
def test_s5_khong_bao_gio_noi_skill_an_toan(goc, capsys):
    S5.main([str(goc)])
    ra = capsys.readouterr().out
    assert "an toàn" not in ra.lower() and "không phải kết luận" in ra and "không chứng minh được gì" in ra


@pytest.mark.parametrize("gia_tri, loai", [
    ("Bash", "allowed-tools RỘNG"), ("Read Bash(*)", "allowed-tools RỘNG"), ("'*'", "allowed-tools RỘNG"),
    ("[Read, Write]", "allowed-tools RỘNG"), ("Read,Bash", "allowed-tools RỘNG"),
    ("Bash(git status *) Read", "allowed-tools"), ("Bash(python scripts/kiem_nhan.py *)", "allowed-tools"),
])
def test_s5_allowed_tools(tmp_path, gia_tri, loai):
    assert [c.loai for c in S5.ra_soat(tao(tmp_path, dau=f"allowed-tools: {gia_tri}"))] == [loai]


def test_s5_file_la(tmp_path):
    d = tao(tmp_path, dau="hooks:\n  PreToolUse: []", than="a\u200bb\n```!\nls\n```\nKHÓA=!`ls`\n\x1b[2J\n")
    (d / "anh.png").write_bytes(b"\x89PNG\xff")
    (tmp_path / "ngoai").mkdir()
    (d / "lien-ket").symlink_to(tmp_path / "ngoai")
    thay = [(c.file, c.loai, c.trich) for c in S5.ra_soat(d)]
    assert ("SKILL.md", "ký tự ẩn", "U+200B") in thay and ("SKILL.md", "ký tự ẩn", "U+001B") in thay
    assert ("SKILL.md", "hooks", "PreToolUse") in thay
    assert [x[2] for x in thay if x[1] == "lệnh chèn động"] == ["```!"]   # KHÓA=!`ls`: Claude Code không chạy
    assert ("anh.png", "file nhị phân", "5 byte") in thay
    assert any(x[:2] == ("lien-ket", "symlink") for x in thay)


def test_s5_khong_in_ky_tu_dieu_khien(tmp_path, capsys):
    S5.main([str(tao(tmp_path, than="<!-- \x1b[2J giấu -->\n"))])
    ra = capsys.readouterr().out
    assert "\x1b" not in ra and "\\u001b" in ra


def test_s5_frontmatter_hong_van_ra(tmp_path):
    d = tao(tmp_path, dau="allowed-tools: Bash: x")
    assert [c.loai for c in S5.ra_soat(d)] == ["frontmatter hỏng"]
    assert S5.main([str(tmp_path / "khong-co")]) == 2


@pytest.mark.parametrize("script", sorted(p.name for p in (MODULE / "python").glob("*.py")))
def test_moi_script_chay_duoc_khong_can_key(script, tmp_path):
    bo = {"CHAM", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"}
    env = {k: v for k, v in os.environ.items() if k not in bo} | {"CLAUDE_MOCK": "1"}
    r = subprocess.run([sys.executable, str(MODULE / "python" / script)], cwd=tmp_path, env=env, capture_output=True,
                       check=False, timeout=60)
    assert r.returncode == 0, r.stderr.decode()[-2000:]


def test_quiz_10_cau():
    text = (MODULE / "quiz.md").read_text("utf-8")
    assert re.findall(r"^\*\*(\d+)\.\*\*", text, re.MULTILINE) == [str(i) for i in range(1, 11)]
    assert text.count("<details>") == 10
