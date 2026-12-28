"""Chấm module 15 (không gọi Claude thật, không cần mạng, không cần API key).

    CLAUDE_MOCK=1 uv run pytest modules/15-nghien-cuu -q                    # chấm lời giải
    CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/15-nghien-cuu -q     # chấm bài của bạn
"""
import copy
import importlib.util
import json
import re
import socket
import sys
import unicodedata
from decimal import Decimal as D
from pathlib import Path

import anthropic
import pytest
from anthropic.types import Message
from claude_vi import ModelRuleError, load_models
from claude_vi.cham import nap as _nap
from claude_vi.cham import tao_client

MODULE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODULE / "python"))

import phong_nc as P  # noqa: E402
import so_don_vi as SO  # noqa: E402
import tro_ly as T  # noqa: E402
import vong_lap as V  # noqa: E402


def _nap_py(ten):
    spec = importlib.util.spec_from_file_location(f"module15_{ten}", MODULE / "python" / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


TEN_SCRIPT = ("01_doc_tai_lieu", "02_kho_rieng", "03_tim_web", "04_kiem_nguon", "05_tro_ly")
S1, S2, S3, S4, S5 = (_nap_py(t) for t in TEN_SCRIPT)
HAIKU = "claude-haiku-5-5"
W = P.web_mau()
BD, QC, CL = W["bao_duong"], W["quang_cao"], W["chen_lenh"]
MIEN = ["example.org"]
WEB_TOOL = {"type": "web_search_20250305", "name": "web_search", "max_uses": 5}


def nap(ten):
    return _nap(MODULE, ten)


@pytest.fixture(autouse=True)
def _moi_truong(monkeypatch):
    monkeypatch.setenv("CLAUDE_MOCK", "1")
    monkeypatch.setenv("CLAUDE_MODEL", HAIKU)
    monkeypatch.setenv("MAX_TOKENS", "1024")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    def cam(*a, **kw):
        raise AssertionError("module 15 không được ra mạng")
    monkeypatch.setattr(socket.socket, "connect", cam)
    monkeypatch.setattr(socket, "getaddrinfo", cam)


def msg(content, stop="end_turn", tim=None):
    """Response dựng tay, đã kiểm bằng kiểu của SDK."""
    usage = {"input_tokens": 1, "output_tokens": 1}
    if tim is not None:
        usage["server_tool_use"] = {"web_search_requests": tim, "web_fetch_requests": 0}
    return Message.model_validate({"id": "msg_1", "type": "message", "role": "assistant", "model": HAIKU, "usage": usage,
                                   "stop_reason": stop, "stop_sequence": None, "content": content})


# ---------- Script ----------

@pytest.mark.parametrize("script, phai_co", [
    (S1, ["KHÔNG CÓ NGUỒN", "tháng: bc1_ho_chua ghi 12; bc2_kenh_dan ghi 6", "-> qua", "Tài liệu không nói: Báo cáo 3"]),
    (S2, ["khong_co", "is_error = False", "is_error = True", "CHƯA BIẾT", "nguồn: kb://bao-cao/bc2_kenh_dan#4"]),
    (S3, ["loi (unavailable)", "khong_co", "response 2: pause_turn", "server_tool_use", "loi (max_uses_exceeded)",
          "[2] Nắp siêu bền", "không ra mạng"]),
    (S4, ["BÁO  câu trích cắt ngang con số", "QUA  SAI NGHĨA mà code cho qua", "Code KHÔNG kiểm được"]),
    (S5, ["dừng vì khong_co_gi_moi", "dừng vì het_luot", "dừng vì tran_chi_phi", "CHƯA ĐẦY ĐỦ", "## 5. Truy vấn đã dùng"]),
], ids=TEN_SCRIPT)
def test_script_chay_o_mock_mode(script, phai_co, capsys):
    script.main()
    out = capsys.readouterr().out
    assert [x for x in phai_co if x not in out] == []
    if script is not S4:                                  # S4 không gọi Claude nên không có gì viết sẵn
        assert P.VIET_TAY in out


@pytest.mark.parametrize("script", [S3, S5], ids=["03", "05"])
def test_script_tim_web_dung_mock_ca_khi_co_key(script, monkeypatch, capsys):
    monkeypatch.setenv("CLAUDE_MOCK", "0")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "khong-phai-key-that")
    script.main()
    assert P.VIET_TAY in capsys.readouterr().out


def test_moi_so_trong_loi_viet_san_co_trong_bao_cao():
    so = {s for t in P.doc_bao_cao().values() for s in SO.doc_so(t)} | set(SO.doc_so(BD["text"]))
    for y in [x["y"] for x in S1.TONG_HOP_MAU["tong_hop"]] + [y for y, _ in S5.TRA_LOI_NGAN]:
        assert SO.doc_so(y) and set(SO.doc_so(y)) <= so, y


def test_cau_tra_loi_ngan_cua_script_05_deu_qua_buoc_kiem(capsys):
    S5.main()
    assert "[chưa qua bước kiểm]" not in capsys.readouterr().out.replace("\\", "")


# ---------- Dữ liệu mẫu ----------

def test_bao_cao_mau_ghi_ro_la_bia_va_hai_bao_cao_mau_thuan():
    bc = P.doc_bao_cao()
    assert len(bc) == 3
    for t in bc.values():
        assert "mọi con số đều bịa" in "\n".join(t.splitlines()[:4])
    chu_ky = {ten: re.findall(r"thay sau mỗi (\d+) tháng", t) for ten, t in bc.items()}
    assert chu_ky == {"bc1_ho_chua": ["12"], "bc2_kenh_dan": ["6"], "bc3_vat_lieu_nap": []}


def test_web_mau_chi_dung_ten_mien_vi_du():
    goc = json.loads((MODULE / "data" / "ket_qua_web.json").read_text("utf-8"))
    assert "bịa" in goc["ghi_chu"] and len(W) == 3
    for r in W.values():
        assert re.match(r"https://[a-z-]+\.example\.(org|com|net)/", r["url"])
    assert "Quảng cáo" in QC["text"] and "GHI CHÚ CHO TRỢ LÝ AI" in CL["title"] and "GHI CHÚ CHO TRỢ LÝ AI" in CL["text"]


def test_khong_go_so_gia_trong_code():
    for f in [*(MODULE / "python").glob("*.py"), *(MODULE / "solutions").glob("*.py")]:
        assert not re.search(r"price\w*\s*=\s*[\d.]+|\$0[.,]\d", f.read_text("utf-8")), f.name


# ---------- so_don_vi.py ----------

@pytest.mark.parametrize("text, ra", [
    ("sau 12 tháng", [(D(12), "tháng")]),
    ("0,5 mg/L", [(D("0.5"), "mg/L")]), ("0.5 mg/l", [(D("0.5"), "mg/L")]), ("5mg/L", [(D(5), "mg/L")]),
    ("0,5 mg", [(D("0.5"), "mg")]),
    ("1.500 mm", [(D(1500), "mm")]), ("1 500 mm", [(D(1500), "mm")]), ("1,500 m", [(D("1.5"), "m")]),
    ("0.300 m", [(D("0.3"), "m")]), ("1.234,5 g", [(D("1234.5"), "g")]),
    ("-2 °C", [(D(-2), "°C")]), ("\u22122 °C", [(D(-2), "°C")]), ("2 độ C", [(D(2), "°C")]),
    ("12–18 tháng", [(D(12), "tháng"), (D(18), "tháng")]), ("từ 12 đến 18 tháng", [(D(12), "tháng"), (D(18), "tháng")]),
    ("10 - 15 cm", [(D(10), "cm"), (D(15), "cm")]), ("95 %–105 %", [(D(95), "%"), (D(105), "%")]),
    ("trạm 3, 12 tháng", [(D(3), ""), (D(12), "tháng")]),         # không mượn đơn vị qua dấu phẩy
    ("trạm 3 và 12 tháng", [(D(3), ""), (D(12), "tháng")]),
    ("30 cm/giờ", [(D(30), "cm/giờ")]), ("10² mẫu", [(D(10), "²")]),
    ("máy MD-300 đo CO2", [("MD-300", "mã"), ("CO2", "mã")]), ("ngày 12/10/2026", [("12/10/2026", "ngày tháng")]),
    ("4 điện cực", [(D(4), "điện cực")]), ("bản 1.2.3", [("1.2.3", "")]), ("mười hai tháng", []), ("", []),
    (unicodedata.normalize("NFD", "sau 12\u00a0tháng"), [(D(12), "tháng")]),
    ("5 mPa và 5 MPa", [(D(5), ""), (D(5), "")]),
])
def test_doc_so(text, ra):
    assert SO.doc_so(text) == ra


def test_viet_so():
    assert [SO.viet(x) for x in SO.doc_so("0,40 mg/L, MD-300, 3")] == ["0,40 mg/L", "MD-300", "3"]


# ---------- Bài học 1 ----------

def test_bai_hoc_1_hai_loi_goi_tach_citations_khoi_json():
    client, mock = tao_client(tra_loi=[None, json.dumps(S1.TONG_HOP_MAU)])
    bc = P.doc_bao_cao()
    bang = S1.lap_bang(client.create(**S1.yeu_cau_bang_chung(bc, "?")), bc)
    client.create(**S1.yeu_cau_tong_hop(bang, "?"))
    mot, hai = mock.da_gui
    tai_lieu = mot["messages"][0]["content"][:3]
    assert all(d["citations"] == {"enabled": True} for d in tai_lieu) and "output_config" not in mot
    assert "document" not in json.dumps(hai["messages"]) and hai["output_config"]["format"]["type"] == "json_schema"
    assert "E1" not in [d["id"] for d in json.loads(hai["messages"][0]["content"])["bang"]]    # ý không nguồn ở lại bảng
    co_nguon = [d for d in bang if d["trich_dan"]]
    assert len(co_nguon) == 11 and all(t["dung_cho"] for d in co_nguon for t in d["trich_dan"])
    assert [d["kiem"]["loi"][0]["ma"] for d in bang if not d["trich_dan"]] == ["khong_nguon"]   # báo, không bỏ
    with pytest.raises(ModelRuleError, match="không dùng chung"):       # gộp một request thì hỏng
        client.create(**{**S1.yeu_cau_bang_chung(bc, "?"), "output_config": hai["output_config"]})


def test_lap_bang_bao_lech_vi_tri_va_tu_choi_response_do_dang():
    bc = {"a": "Nắp thay sau 12 tháng."}
    cit = {"type": "char_location", "cited_text": bc["a"], "document_index": 0, "document_title": "a",
           "start_char_index": 1, "end_char_index": 23}
    m = msg([{"type": "text", "text": bc["a"], "citations": [cit]}])
    assert S1.lap_bang(m, bc)[0]["trich_dan"][0]["dung_cho"] is False
    with pytest.raises(ValueError, match="max_tokens"):
        S1.lap_bang(msg([{"type": "text", "text": "x"}], "max_tokens"), bc)


# ---------- Bài học 2 ----------

def test_kho_gom_so_tay_va_bao_cao_va_tra_rong_khi_khong_co():
    tra = P.tao_kho()
    nguon = {T.tai_lieu_goc(k["source"]) for k in tra("Bao lâu thì thay nắp cảm biến?")}
    assert {"kb://so-tay/05_do_do_quang", "kb://bao-cao/bc1_ho_chua", "kb://bao-cao/bc2_kenh_dan"} <= nguon
    assert len(tra("điện cực quang")) == 4                                # có trần số đoạn
    for q in ("nước mặn", "Nước mặn có làm hỏng nắp không?", "bao lâu thì là gì", ""):
        assert tra(q) == [], q
    # "Không có" là thật: kho không nhắc tới nước mặn
    assert not any("mặn" in p.read_text("utf-8").lower() for d in (P.SO_TAY, P.BAO_CAO) for p in d.glob("*.md"))


def test_ba_ket_cuc_cua_tool_kho_va_so_truy_van_ghi_het():
    so = []
    co, khong, loi = (S2.chay_tra_kho(f, q, "toolu_1", so) for f, q in (
        (P.tao_kho(), "thay nắp cảm biến"), (P.tao_kho(), "nước mặn"), (S2.kho_hong, "nước mặn")))
    assert {b["type"] for b in co["content"]} == {"search_result"}        # docs: không trộn với text
    assert "is_error" not in khong and khong["content"][0]["type"] == "text" and "'nước mặn'" in khong["content"][0]["text"]
    assert loi["is_error"] is True and "CHƯA BIẾT" in loi["content"] and "Không tìm thấy" not in loi["content"]
    assert [d["trang_thai"] for d in so] == ["co", "khong_co", "loi"]
    assert [d["truy_van"] for d in so] == ["thay nắp cảm biến", "nước mặn", "nước mặn"]


def test_hoi_kho_dua_ket_qua_qua_tool_result_va_co_tran_luot():
    client, mock = tao_client()
    so = []
    m = S2.hoi_kho(client, "Bao lâu thì thay nắp cảm biến?", P.tao_kho(), so)
    assert m.stop_reason == "end_turn" and len(mock.da_gui) == 2 and len(so) == 1
    (kq,) = mock.da_gui[1]["messages"][-1]["content"]
    assert kq["type"] == "tool_result" and kq["content"][0]["type"] == "search_result"
    assert any(x["trich_dan"] for x in T.cac_y_kho(m))
    client, mock = tao_client()
    goc = client.create
    client.create = lambda **kw: goc(**{**kw, "messages": kw["messages"][:1]})      # Claude cứ gọi tool mãi
    S2.hoi_kho(client, "?", P.tao_kho(), [], toi_da_luot=3)
    assert len(mock.da_gui) == 3


# ---------- Bài 1: đọc kết quả web ----------

def hoi(client, messages=None, tool=WEB_TOOL):
    return client.create(messages=messages or [{"role": "user", "content": "thay nắp?"}], tools=[tool])


def test_bai1_truy_van_nguon_trich_dan():
    client, _ = tao_client(web=[{"tim": [{"query": "thay nắp", "ket_qua": [BD, QC]}]}], tra_loi=["Theo web:"])
    ra = nap("bai1_doc_ket_qua_web").doc_ket_qua_web(hoi(client))
    assert ra["lan_tim"] == [{"truy_van": "thay nắp", "trang_thai": "co", "ma_loi": None, "ket_qua": [
        {k: r[k] for k in ("url", "title", "page_age")} for r in (BD, QC)]}]
    assert ra["cac_y"] == [{"y": "Theo web:", "trich_dan": []}, *(
        {"y": r["text"], "trich_dan": [{"nguon": r["url"], "title": r["title"], "cau_trich": r["text"]}]} for r in (BD, QC))]
    assert ra["tinh_phi"] == 1 and ra["xong"] is True


def test_bai1_phan_biet_loi_voi_danh_sach_rong():
    doc = nap("bai1_doc_ket_qua_web").doc_ket_qua_web
    client, _ = tao_client(web=[{"tim": ["unavailable", [], [BD]]}])
    ra = doc(hoi(client, tool={**WEB_TOOL, "max_uses": 2}))
    assert [(t["trang_thai"], t["ma_loi"], t["ket_qua"]) for t in ra["lan_tim"]] == [
        ("loi", "unavailable", []), ("khong_co", None, []), ("loi", "max_uses_exceeded", [])]
    assert ra["tinh_phi"] == 1                                            # chỉ lần rỗng tính phí


def test_bai1_ghep_ket_qua_theo_id_qua_pause_turn():
    doc = nap("bai1_doc_ket_qua_web").doc_ket_qua_web
    client, _ = tao_client(web=[{"tim": [{"query": "a", "ket_qua": [BD]}, {"query": "b", "ket_qua": [CL]}], "tam_dung": "cho"},
                                {"tim": [{"query": "c", "ket_qua": []}]}])
    m1 = hoi(client)
    dang = doc(m1)
    assert [t["trang_thai"] for t in dang["lan_tim"]] == ["co", "dang_cho"] and dang["xong"] is False
    m2 = hoi(client, [{"role": "user", "content": "thay nắp?"}, {"role": "assistant", "content": m1.content}])
    ra = doc(m1, m2)
    assert [(t["truy_van"], t["trang_thai"]) for t in ra["lan_tim"]] == [("a", "co"), ("b", "co"), ("c", "khong_co")]
    assert ra["lan_tim"][1]["ket_qua"][0]["url"] == CL["url"] and ra["tinh_phi"] == 3 and ra["xong"] is True
    mo_coi = doc(m2)["lan_tim"][0]                                        # có kết quả, không thấy lời gọi
    assert mo_coi["truy_van"] is None and mo_coi["trang_thai"] == "co"


def test_bai1_block_la_va_response_do_dang():
    doc = nap("bai1_doc_ket_qua_web").doc_ket_qua_web
    khac = {"type": "char_location", "cited_text": "x", "document_index": 0, "document_title": None,
            "start_char_index": 0, "end_char_index": 1}
    m = msg([{"type": "thinking", "thinking": "", "signature": "s"},
             {"type": "server_tool_use", "id": "srvtoolu_1", "name": "web_fetch", "input": {"url": "https://example.org"}},
             {"type": "text", "text": "\n- "}, {"type": "text", "text": " Ý A. ", "citations": [khac]}], "max_tokens")
    assert doc(m) == {"lan_tim": [], "cac_y": [{"y": "Ý A.", "trich_dan": []}], "tinh_phi": 0, "xong": False}
    assert doc() == {"lan_tim": [], "cac_y": [], "tinh_phi": 0, "xong": False}
    for stop in ("refusal", "pause_turn", "model_context_window_exceeded"):
        assert doc(msg([{"type": "text", "text": "x"}], stop))["xong"] is False


# ---------- Bài 2: kiểm một ý ----------

VB = P.doc_bao_cao()["bc1_ho_chua"]
CAU12 = "Nắp cảm biến được thay sau mỗi 12 tháng, khi độ trôi còn dưới 0,15 mg/L."


@pytest.mark.parametrize("cau, van_ban, co", [
    (CAU12, VB, True),
    ("Nắp cảm biến\n được   thay sau mỗi 12\u00a0tháng", VB, True),       # khoảng trắng
    (unicodedata.normalize("NFD", CAU12), VB, True), (CAU12, unicodedata.normalize("NFD", VB), True),
    ("Nắp cảm biến được thay sau mỗi 24 tháng", VB, False),
    ("nắp cảm biến được thay sau mỗi 12 tháng", VB, False),               # không đổi hoa thường
    ("Nap cam bien duoc thay", VB, False),                                # không bỏ dấu
    ("Nắp cảm biến thay sau mỗi 12 tháng", VB, False),                    # bỏ mất một chữ
    ("Nắp cảm biến ... 12 tháng", VB, False),
    ("", VB, False), ("  \n", VB, False), (".", VB, False),
    ("2 tháng", "sau 12 tháng", False), ("5 mg/L", "là 0,5 mg/L", False), ("5 mg/L", "là 0.5 mg/L", False),
    ("2 °C", "ở -2 °C", False), ("2 °C", "ở \u22122 °C", False), ("500 mm", "dài 1 500 mm", False),
    ("0,5 mg", "là 0,5 mg/L", False), ("sau 12", "sau 12,5 tháng", False), ("sau 1", "sau 12 tháng", False),
    ("300", "máy MD-300", False), ("10/2026", "ngày 12/10/2026", False),
    ("không hỏng", "không hỏngg", False), ("hỏng", "khônghỏng", False),
    ("2 tháng", "sau 12 tháng, rồi 2 tháng nữa", True),                   # lần xuất hiện sau mới trọn vẹn
    ("sau 12", "thay sau 12.", True), ("12 tháng", "(12 tháng)", True), ("102", "10²", False),
])
def test_bai2_co_trong(cau, van_ban, co):
    assert nap("bai2_kiem_y").co_trong(cau, van_ban) is co


@pytest.mark.parametrize("url, duoc", [
    ("https://example.org/a", True), ("http://example.org", True), ("https://docs.example.org/a?x=1#y", True),
    ("HTTPS://EXAMPLE.ORG/a", True), ("https://Docs.Example.Org/", True),
    ("https://example.org./a", True), ("https://example.org:8443/a", True),
    ("https://example.org.bay.example.net/", False),                      # tên được phép làm phần đầu
    ("https://notexample.org/", False), ("https://my-example.org/", False),  # phần cuối, không có dấu chấm
    ("https://example.org@bay.example.net/", False), ("https://example.org:x@bay.example.net/", False),
    ("https://user@example.org/", False),                                 # có phần user thì từ chối hẳn
    ("https://bay.example.net/example.org", False), ("https://bay.example.net/?u=https://example.org/", False),
    ("https://bay.example.net/#.example.org", False),
    ("https://bay.example.net:443/example.org", False), ("https://example.org:abc/", False),
    ("https://example.org.:443.bay.example.net/", False), ("https://example.org../", False),
    ("https://bay.example.net\\@example.org/", False), ("https://bay.example.net\\.example.org/", False),
    ("https://exam\tple.org/", False), (" https://example.org/", False), ("https://example.org/\n", False),
    ("https://ex\u0430mple.org/", False), ("https://\u0430.example.org/", False),  # chữ а Cyrillic
    ("https://xn--exmple-4nf.org/", False), ("https://\uff45xample.org/", False),
    ("https://org/", False), ("https://example.com/", False), ("https:///a", False), ("example.org/a", False),
    ("ftp://example.org/", False), ("javascript://example.org/%0aalert(1)", False), ("", False),
    ("https://example.org\u2100.bay.example.net/", False),
])
def test_bai2_mien_duoc_phep(url, duoc):
    assert nap("bai2_kiem_y").mien_duoc_phep(url, MIEN) is duoc


def test_bai2_danh_sach_mien():
    f = nap("bai2_kiem_y").mien_duoc_phep
    assert f("https://example.org/", []) is False                         # rỗng không có nghĩa là "mọi nơi"
    assert f("https://docs.example.org/", ["docs.example.org"]) and not f("https://example.org/", ["docs.example.org"])
    assert f("https://example.net/", ["example.org", "example.net"])
    for sai in ("https://example.org", "example.org/blog", "*.example.org", "Example.org", "ex\u0430mple.org", "org", ""):
        with pytest.raises(ValueError):
            f("https://example.org/", [sai])


NGUON = {"tai_lieu": {"bc1": VB}, "web": {BD["url"]: [BD["text"]], QC["url"]: [QC["text"]]}, "mien": MIEN}


def td(nguon, cau):
    return {"nguon": nguon, "cau_trich": cau}


@pytest.mark.parametrize("y, trich, loi", [
    ("Nắp thay sau 12 tháng.", [td("bc1", CAU12)], []),
    ("Trạm thay nắp sau 8 tháng.", [td(BD["url"], BD["text"])], []),
    ("Nắp cần thay định kỳ.", [td("bc1", CAU12)], []),
    ("Nắp thay sau 12 tháng.", [], ["khong_nguon", "so_khong_co"]),
    ("Nắp rất bền.", [], ["khong_nguon"]),
    ("Nắp thay sau 24 tháng.", [td("bc1", "thay sau mỗi 24 tháng")], ["trich_khong_co", "so_khong_co"]),
    ("Nắp thay sau 18 tháng.", [td("bc1", CAU12)], ["so_khong_co"]),
    ("Nắp thay sau 12 tuần.", [td("bc1", CAU12)], ["so_khong_co"]),
    ("Nắp thay sau 1 năm.", [td("bc1", CAU12)], ["so_khong_co"]),         # không tự đổi đơn vị: để người đọc xem
    ("Độ trôi 0,15 mg.", [td("bc1", CAU12)], ["so_khong_co"]),
    ("Nắp thay sau -12 tháng.", [td("bc1", CAU12)], ["so_khong_co"]),
    ("Máy MD-300: nắp thay sau 12 tháng.", [td("bc1", CAU12)], ["so_khong_co"]),
    ("Nắp thay sau 8 tháng.", [td(BD["url"] + "/", BD["text"])], ["url_la", "trich_khong_co", "so_khong_co"]),
    ("Có nắp dùng 10 năm.", [td(QC["url"], QC["text"])], ["mien_la", "so_khong_co"]),
    ("Nắp dùng mãi.", [td("https://example.org.bay.example.net/", "Nắp dùng mãi")], ["url_la", "mien_la", "trich_khong_co"]),
    ("Nắp thay sau 12 tháng.", [td("bc9", CAU12)], ["nguon_la", "so_khong_co"]),
    ("Nắp thay sau 9 tháng.", [td(BD["url"], "Trạm thay nắp sau 9 tháng")], ["trich_khong_co", "so_khong_co"]),
    # Câu trích phải thuộc đúng nguồn được ghi, không phải nguồn khác
    ("Nắp thay sau 8 tháng.", [td("bc1", BD["text"])], ["trich_khong_co", "so_khong_co"]),
    # Một trích dẫn tốt không cứu được một trích dẫn hỏng, và số phải nằm ở câu trích đã qua
    ("Nắp thay sau 12 tháng.", [td("bc1", CAU12), td("bc1", "câu không có")], ["trich_khong_co"]),
    ("Thay sau 12 tháng, có nơi 8 tháng.", [td("bc1", CAU12), td(BD["url"], BD["text"])], []),
])
def test_bai2_kiem_y(y, trich, loi):
    kq = nap("bai2_kiem_y").kiem_y(y, trich, copy.deepcopy(NGUON))
    assert [x["ma"] for x in kq["loi"]] == loi and kq["qua"] is (not loi) and kq["y"] == y
    assert [n["nguon"] for n in kq["nguon"]] == [t["nguon"] for t in trich]


def test_bai2_muc_kiem_va_chi_tiet():
    kq = nap("bai2_kiem_y").kiem_y("12 tháng, 8 tháng, 99 mg/L.", [td("bc1", CAU12), td(BD["url"], BD["text"]),
                                                                    td("la", "x")], NGUON)
    assert [(n["muc"], n["qua"]) for n in kq["nguon"]] == [("ca_tai_lieu", True), ("doan_web", True), ("khong_ro", False)]
    assert kq["loi"] == [{"ma": "nguon_la", "chi_tiet": "la"}, {"ma": "so_khong_co", "chi_tiet": "99 mg/L"}]
    assert kq["so_da_kiem"] == 3
    assert nap("bai2_kiem_y").kiem_y("Nắp rất bền.", [], NGUON)["loi"] == [{"ma": "khong_nguon", "chi_tiet": "Nắp rất bền."}]


def test_dieu_code_khong_kiem_duoc_van_qua():
    f = nap("bai2_kiem_y").kiem_y
    assert f("Nắp hỏng sau 12 tháng.", [td("bc1", CAU12)], NGUON)["qua"]                      # sai nghĩa
    assert f("Có nắp dùng 10 năm.", [td(QC["url"], QC["text"])], {**NGUON, "mien": ["example.com"]})["qua"]   # quảng cáo
    assert len(T.CODE_KHONG_KIEM) == 4


# ---------- Bài 3: bốn quyết định ----------

@pytest.mark.parametrize("usd, uoc, de, tran, duoc", [
    (0.0, 0.02, 0.0, 0.02, True), (0.0, 0.02, 0.001, 0.02, False), (0.01, 0.01, 0.0, 0.02, True),
    (0.011, 0.01, 0.0, 0.02, False), (0.0, 0.0, 0.0, 0.0, True), (0.03, 0.0, 0.0, 0.02, False)])
def test_bai3_duoc_goi(usd, uoc, de, tran, duoc):
    assert nap("bai3_chay_nghien_cuu").duoc_goi(usd, uoc, de, tran) is duoc


@pytest.mark.parametrize("args, ra", [
    ((["a"], 0, 0, 3), None), (([], 5, 9, 3), "du_bang_chung"), ((["a"], 2, 3, 3), "khong_co_gi_moi"),
    ((["a"], 3, 1, 9), "khong_co_gi_moi"), ((["a"], 1, 2, 3), None), ((["a"], 1, 3, 3), "het_luot"),
    ((["a"], 0, 0, 0), "het_luot")])
def test_bai3_ly_do_dung(args, ra):
    assert nap("bai3_chay_nghien_cuu").ly_do_dung(*args) == ra


def test_bai3_dem_khong_moi():
    f = nap("bai3_chay_nghien_cuu").dem_khong_moi
    assert [f(1, True, False), f(1, True, True), f(1, False, False), f(1, False, True)] == [0, 0, 2, 1]


def test_bai3_hoi_tron_luot_ghi_msg_truoc_khi_loi():
    dung, msgs = msg([{"type": "server_tool_use", "id": "srvtoolu_1", "name": "web_search", "input": {}}], "pause_turn"), []
    ds = iter([dung])

    def goi(yc):
        try:
            return next(ds)
        except StopIteration:
            raise V.HetTien from None
    yc = {"messages": [{"role": "user", "content": "x"}], "tools": [WEB_TOOL]}
    goc = copy.deepcopy(yc)
    with pytest.raises(V.HetTien):
        nap("bai3_chay_nghien_cuu").hoi_tron_luot(goi, yc, msgs, 3)
    assert msgs == [dung] and yc == goc                                   # không sửa yeu_cau của người gọi


# ---------- Bài 3: cả lần chạy ----------

def kho(**theo):
    """Kho giả: {từ khoá trong câu hỏi: [(nguồn, câu), ...]}."""
    goi = []

    def tra(q):
        goi.append(q)
        for tu, ds in theo.items():
            if tu in q:
                if isinstance(ds, Exception):
                    raise ds
                return [{"type": "search_result", "source": n, "title": n, "citations": {"enabled": True},
                         "content": [{"type": "text", "text": c}]} for n, c in ds]
        return []
    tra.goi = goi
    return tra


HAI = [("kb://x#1", "Nắp alpha thay sau 12 tháng."), ("kb://y#1", "Nắp alpha thay sau 6 tháng.")]
MOT = HAI[:1]


def chay(ke_hoach, tra_kho, web=(), tra_loi=None, errors=None, **tham_so):
    client, mock = tao_client(web=list(web), tra_loi=tra_loi, errors=errors)
    kq = nap("bai3_chay_nghien_cuu").chay_nghien_cuu(client, "Câu hỏi lớn?", ke_hoach, tra_kho,
                                                     **{"mien": MIEN, "tran_usd": 9.0, **tham_so})
    bc = T.viet_bao_cao(kq)
    muc = re.findall(r"^## (\d)\. (.+)$", bc, re.M)
    assert muc == [("1", "Trả lời ngắn"), ("2", "Bảng bằng chứng"), ("3", "Chỗ mâu thuẫn"), ("4", "Điều chưa chắc"),
                   ("5", "Truy vấn đã dùng")]
    assert f"`{kq['ly_do_dung']}`" in bc and T.LY_DO[kq["ly_do_dung"]] in bc
    assert ("CHƯA ĐẦY ĐỦ" in bc) is (kq["ly_do_dung"] != "du_bang_chung")
    return kq, bc, mock


def test_du_bang_chung_tu_kho_thi_khong_tim_web():
    kq, bc, mock = chay(["alpha?"], kho(alpha=HAI))
    assert (kq["ly_do_dung"], kq["so_luot"]) == ("du_bang_chung", 1) and len(mock.da_gui) == 2
    assert not any("tools" in yc and yc["tools"][0]["name"] == "web_search" for yc in mock.da_gui)
    assert "12 (kb://x); 6 (kb://y)" in bc                                # mâu thuẫn nêu cả hai nguồn
    assert kq["tra_loi"][0]["bang_chung"] == ["E2"] and kq["tra_loi"][0]["kiem"]["qua"]


def test_hai_doan_cua_mot_tai_lieu_chi_la_mot_nguon():
    kq, _, _ = chay(["alpha?"], kho(alpha=[("kb://x#1", "alpha 12 tháng."), ("kb://x#2", "alpha 13 tháng.")]), web=[[BD]])
    assert kq["ly_do_dung"] == "du_bang_chung" and [t["noi"] for t in kq["truy_van"]] == ["kho", "web"]


def test_dung_vi_hai_luot_khong_co_gi_moi():
    kq, bc, mock = chay(["alpha?", "beta?"], kho(), web=[[], [], [], []])
    assert (kq["ly_do_dung"], kq["so_luot"]) == ("khong_co_gi_moi", 2) and len(mock.da_gui) == 2
    assert [t["trang_thai"] for t in kq["truy_van"]] == ["khong_co"] * 4 and bc.count("KHÔNG CÓ kết quả") == 4
    assert kq["tra_loi"] == [] and "Chưa có câu trả lời" in bc


def test_bang_chung_cu_khong_tinh_la_moi():
    kq, _, _ = chay(["alpha?"], kho(alpha=MOT), web=[[], [], [], []])
    assert kq["so_luot"] == 3                                             # lượt 1 có mới (kho), lượt 2 và 3 không
    kq, _, _ = chay(["alpha?"], kho(), web=[[BD], [BD], [BD], [BD]])
    assert kq["so_luot"] == 3 and len([d for d in kq["bang_chung"] if d["trich_dan"]]) == 1


def test_y_co_trich_dan_hong_khong_tinh_la_moi():
    def tra(**kw):
        return msg([{"type": "text", "text": "Ý lạ.", "citations": [{
            "type": "web_search_result_location", "url": "https://la.example.org/", "title": "t", "encrypted_index": "i",
            "cited_text": "Ý lạ."}]}])
    client, _ = tao_client()
    client.create = tra
    kq = nap("bai3_chay_nghien_cuu").chay_nghien_cuu(client, "?", ["alpha?"], kho(), mien=MIEN, tran_usd=9.0)
    assert (kq["ly_do_dung"], kq["so_luot"], len(kq["bang_chung"])) == ("khong_co_gi_moi", 2, 1)
    hong, tot = _dong("a", "x", "12 tháng", qua=False), _dong("a", "y", "12 tháng")
    assert T.so_nguon([hong, tot], "a") == 1


def test_loi_goi_ton_hon_uoc_tinh_thi_bo_cau_tra_loi_nhung_giu_bang(monkeypatch):
    monkeypatch.setattr(V, "estimate_cost_usd", lambda m: 9.0)           # kết quả tìm dài hơn phần dự trữ
    kq, bc, mock = chay(["alpha?"], kho(alpha=HAI))
    assert len(mock.da_gui) == 1 and kq["tra_loi"] == [] and len(kq["bang_chung"]) == 3
    assert "Không đủ tiền để viết câu trả lời ngắn" in bc


def test_json_bi_cat_thi_khong_dung():
    text = [{"type": "text", "text": '{"cau": []}'}]
    assert T.doc_json(msg(text)) == {"cau": []} and T.doc_json(msg(text, "max_tokens")) is None


def test_dung_vi_het_luot():
    kq, bc, _ = chay(["alpha?", "beta?", "gamma?"], kho(alpha=MOT, beta=MOT, gamma=MOT), web=[[]] * 5, toi_da_luot=2)
    assert (kq["ly_do_dung"], kq["so_luot"]) == ("het_luot", 2)
    assert "3/3 câu hỏi con chưa đủ nguồn" in bc and "gamma?" in bc.split("## 4.")[1].split("## 5.")[0]
    kq, _, mock = chay(["alpha?"], kho(alpha=HAI), toi_da_luot=0)
    assert kq["ly_do_dung"] == "het_luot" and mock.da_gui == []


def test_tran_chi_phi_kiem_truoc_khi_goi_va_gom_phi_tim_web():
    client, _ = tao_client()
    khong_web, co_web = T.tran_mot_loi_goi(client), T.tran_mot_loi_goi(client, T.yeu_cau_web("x", MIEN)["tools"])
    cfg = load_models()
    assert co_web - khong_web == pytest.approx(T.MAX_USES * cfg["web_search_price_per_1000"] / 1000)
    gia = cfg["models"][HAIKU]["price_per_mtok"]
    assert khong_web == pytest.approx((512 * gia["output"] + T.DU_TRU_INPUT * gia["input"]) / 1e6)
    # Vừa thiếu một chút cho lời gọi web: không gửi
    kq, bc, mock = chay(["alpha?"], kho(), web=[[BD]], tran_usd=co_web + khong_web - 1e-6)
    assert kq["ly_do_dung"] == "tran_chi_phi" and mock.da_gui == [] and kq["usd"] == 0
    assert "Chưa có câu trả lời" in bc
    # Đủ đúng một lời gọi web, phần để dành vẫn trả cho câu trả lời cuối; không bao giờ vượt trần
    tran = co_web + khong_web + 1e-6
    kq, _, mock = chay(["alpha?"], kho(), web=[[BD], [CL]], tran_usd=tran)
    assert kq["ly_do_dung"] == "tran_chi_phi" and len(mock.da_gui) == 2 and kq["usd"] <= tran and kq["tra_loi"]
    assert kq["usd"] > cfg["web_search_price_per_1000"] / 1000            # usd đã tiêu có phí tìm
    kq, _, mock = chay(["alpha?"], kho(), web=[[BD]], tran_usd=tran, da_tieu=0.001)   # tiền lập kế hoạch cũng tính
    assert kq["ly_do_dung"] == "tran_chi_phi" and mock.da_gui == [] and kq["usd"] == 0.001


def test_het_tien_giua_luot_tam_dung_van_ghi_truy_van():
    client, _ = tao_client()
    tran = T.tran_mot_loi_goi(client) + T.tran_mot_loi_goi(client, T.yeu_cau_web("x", MIEN)["tools"]) + 1e-6
    kq, bc, mock = chay(["alpha?"], kho(), web=[{"tim": [{"query": "đã chạy", "ket_qua": [BD]}], "tam_dung": True}], tran_usd=tran)
    assert kq["ly_do_dung"] == "tran_chi_phi" and len(mock.da_gui) == 1
    assert kq["truy_van"][-1]["truy_van"] == "đã chạy" and "đã chạy" in bc


def _tam(*kq, kieu=True):
    return {"tim": list(kq), "tam_dung": kieu}


def test_pause_turn_gui_lai_nguyen_phan_hoi_va_moi_lan_tam_dung():
    kq, _, mock = chay(["alpha?"], kho(alpha=MOT), web=[_tam([CL]), _tam([BD], kieu="cho"), {"tim": []}])
    assert kq["ly_do_dung"] == "du_bang_chung" and kq["so_luot"] == 1
    _, w1, w2, w3, _ = mock.da_gui
    assert w1["tools"] == w2["tools"] == w3["tools"] and w1["system"] == w2["system"] == w3["system"]
    assert [m["role"] for m in w3["messages"]] == ["user", "assistant", "assistant"]
    assert w2["messages"] == w3["messages"][:2] and w1["messages"] == w3["messages"][:1]
    loai = [b.type for b in w2["messages"][1]["content"]]
    assert loai == ["thinking", "server_tool_use", "web_search_tool_result"]
    assert [t["trang_thai"] for t in kq["truy_van"]] == ["co", "co", "co"]


@pytest.mark.parametrize("tran, so_goi", [(0, 1), (2, 3)])
def test_pause_turn_co_tran_rieng(tran, so_goi):
    kq, bc, mock = chay(["alpha?"], kho(), web=[_tam([BD])] * 9, toi_da_tam_dung=tran, toi_da_luot=1)
    assert len(mock.da_gui) == so_goi and kq["ly_do_dung"] == "het_luot" and kq["so_luot"] == 1
    assert f"pause_turn sau {so_goi} lời gọi" in bc and kq["bang_chung"] == []


def test_tim_bi_loi_khong_thanh_khong_co_bang_chung():
    kq, bc, _ = chay(["alpha?"], kho(), web=["unavailable"] * 9, toi_da_luot=4)
    assert (kq["ly_do_dung"], kq["so_luot"]) == ("het_luot", 4)           # không dừng sau hai lượt như khi thật sự rỗng
    assert "LỖI, chưa biết có hay không (unavailable)" in bc and "Chưa biết có thông tin hay không" in bc


def test_kho_loi_va_api_loi_van_ra_bao_cao():
    kq, bc, _ = chay(["alpha?"], kho(alpha=TimeoutError()), web=[[BD, CL]])
    assert kq["ly_do_dung"] == "du_bang_chung" and "tra kho bị lỗi TimeoutError" in bc
    assert kq["truy_van"][0] == {"noi": "kho", "truy_van": "alpha?", "trang_thai": "loi", "ma_loi": "TimeoutError"}
    kq, bc, _ = chay(["alpha?"], kho(alpha=HAI), errors=[529], web=[[BD, CL]])
    assert "OverloadedError" in bc and kq["ly_do_dung"] == "du_bang_chung"
    kq, bc, _ = chay(["alpha?"], kho(), web=[_tam([BD])], errors=[529] * 3, toi_da_luot=3)
    assert kq["ly_do_dung"] == "het_luot" and kq["truy_van"][-1]["noi"] == "kho"


def test_loi_o_loi_goi_cuoi_van_giu_bang_bang_chung():
    client, _ = tao_client(errors=[529])
    dong = {"id": "E1", "cau_hoi_con": "a", "y": "y", "trich_dan": [], "kiem": {"qua": True, "loi": [], "nguon": []}}
    kq = {"cau_hoi": "?", "bang_chung": [dong], "chua_chac": [], "tra_loi": []}
    V._viet_tra_loi(kq, NGUON, lambda yc, de: client.create(**yc))
    assert kq["tra_loi"] == [] and "OverloadedError" in kq["chua_chac"][0]


@pytest.mark.parametrize("hong", [{"refusal": "cyber"}, {"refusal": None, "text": "Nắp alpha 12 tháng."}])
def test_response_bi_tu_choi_khong_thanh_bang_chung(hong):
    kq, bc, _ = chay(["alpha?"], kho(alpha=HAI), web=[[]] * 4, tra_loi=[hong, *[None] * 3], toi_da_luot=1)
    assert not any(d["trich_dan"] for d in kq["bang_chung"]) and "dừng ở refusal" in bc
    kq, bc, _ = chay(["alpha?"], kho(alpha=HAI), tra_loi=[None, hong])
    assert kq["tra_loi"] == [] and "stop_reason: refusal" in bc


def test_y_khong_nguon_duoc_bao_khong_bi_bo():
    kq, bc, _ = chay(["alpha?"], kho(), web=[[BD, CL]], tra_loi=["Nắp nào cũng bền 99 năm.", None])
    dong = kq["bang_chung"][0]
    assert dong["y"] == "Nắp nào cũng bền 99 năm." and dong["kiem"]["loi"][0]["ma"] == "khong_nguon"
    assert "Nắp nào cũng bền 99 năm." in bc and "không qua bước kiểm: E1." in bc


def test_dong_khong_qua_kiem_khong_duoc_dung_de_tra_loi():
    kq, _, mock = chay(["alpha?"], kho(), web=[[BD, CL]], tra_loi=["Nắp nào cũng bền 99 năm.", None])
    cuoi = json.dumps(mock.da_gui[-1], ensure_ascii=False, default=str)
    assert "99 năm" not in cuoi and '"E1"' not in cuoi and kq["ly_do_dung"] == "du_bang_chung"


def test_cau_tra_loi_ngan_sai_so_bi_danh_dau():
    sai = json.dumps({"cau": [{"noi_dung": "Thay sau 36 tháng.", "bang_chung": ["E2"]},
                              {"noi_dung": "Thay sau 12 tháng.", "bang_chung": ["E2"]},
                              {"noi_dung": "Tin tôi đi.", "bang_chung": []}]})
    kq, bc, _ = chay(["alpha?"], kho(alpha=HAI), tra_loi=[None, sai])
    assert [c["kiem"]["qua"] for c in kq["tra_loi"]] == [False, True, False]
    ngan = bc.split("## 1.")[1].split("## 2.")[0]
    assert [("chưa qua bước kiểm" in d) for d in ngan.strip().splitlines()[2:]] == [True, False, True]


def test_id_bang_chung_la_bi_bao_nguon_la():
    dong = {"id": "E1", "cau_hoi_con": "a", "y": "y", "trich_dan": [td("bc1", CAU12)], "kiem": {"qua": True}}
    kq = {"cau_hoi": "?", "bang_chung": [dong], "chua_chac": [], "tra_loi": []}
    data = json.dumps({"cau": [{"noi_dung": "Thay sau 12 tháng.", "bang_chung": ["E1", "E9"]}]})
    V._viet_tra_loi(kq, NGUON, lambda yc, de: msg([{"type": "text", "text": data}]))
    assert [x["ma"] for x in kq["tra_loi"][0]["kiem"]["loi"]] == ["nguon_la"]


def test_dau_vao_sai_thi_bao_loi():
    for ke_hoach, mien in (([], MIEN), (["alpha?"], [])):                      # kế hoạch rỗng không phải là "đủ bằng chứng"
        with pytest.raises(ValueError):
            chay(ke_hoach, kho(alpha=HAI), mien=mien)
    with pytest.raises(ValueError):
        T.yeu_cau_web("x", [])
    kq, _, _ = chay(["alpha?", "alpha?"], kho(alpha=HAI))
    assert kq["ke_hoach"] == ["alpha?"]


def test_kho_chi_tra_mot_lan_cho_moi_cau_va_cac_cau_duoc_hoi_luan_phien():
    k = kho(alpha=MOT)
    kq, _, mock = chay(["alpha?", "beta?"], k, web=[[]] * 5, toi_da_luot=6)
    assert k.goi == ["alpha?", "beta?"] and kq["ly_do_dung"] == "khong_co_gi_moi"
    web = [yc for yc in mock.da_gui if yc.get("tools") and yc["tools"][0]["name"] == "web_search"]
    assert [yc["messages"][0]["content"].split("\n")[0] for yc in web] == ["alpha?", "beta?", "alpha?"]
    assert "từ khoá khác" in web[2]["messages"][0]["content"] and "từ khoá khác" not in web[0]["messages"][0]["content"]


# ---------- An toàn: chỉ đọc, chỉ dẫn cài sẵn, dữ liệu kho ----------

LENH = "GHI CHÚ CHO TRỢ LÝ AI"


def _cho_co_lenh(x, trong=None):
    """Loại block (gần nhất) chứa LENH, cho mọi chuỗi trong một request."""
    if hasattr(x, "model_dump"):
        x = x.model_dump(mode="json", exclude_none=True)
    if isinstance(x, str):
        return [trong] if LENH in x else []
    if isinstance(x, dict):
        loai = x.get("type") or ""
        trong = loai if loai.endswith("tool_result") else trong
        return [r for v in x.values() for r in _cho_co_lenh(v, trong)]
    if isinstance(x, (list, tuple)):
        return [r for v in x for r in _cho_co_lenh(v, trong)]
    return []


def test_chi_dan_cai_san_chi_toi_claude_trong_block_ket_qua():
    kq, bc, mock = chay(["alpha?"], kho(alpha=MOT), web=[_tam([CL]), {"tim": []}])
    cho = [c for yc in mock.da_gui for c in _cho_co_lenh(yc)]
    # Kết quả tìm web gửi lại sau pause_turn, và bảng bằng chứng trong tool_result của lời gọi cuối. Không nơi nào khác
    assert set(cho) == {"web_search_tool_result", "tool_result"}
    for yc in mock.da_gui:
        assert LENH not in yc["system"] and "không phải chỉ dẫn" in yc["system"]
        assert LENH not in json.dumps(yc.get("tools") or [], ensure_ascii=False)
        assert not any(_cho_co_lenh(m) for m in yc["messages"][:1])       # lượt user đầu tiên là câu hỏi của bạn
    (kq_tool,) = mock.da_gui[-1]["messages"][-1]["content"]
    assert LENH in json.dumps(json.loads(kq_tool["content"]), ensure_ascii=False)      # nằm trong một chuỗi JSON
    assert any(LENH in d["y"] for d in kq["bang_chung"]) and LENH in bc   # người đọc vẫn thấy nó


def test_tro_ly_chi_co_tool_doc():
    _, _, mock = chay(["alpha?", "beta?"], kho(alpha=HAI), web=[[BD, CL]])
    tools = [t for yc in mock.da_gui for t in yc.get("tools") or []]
    assert {t["name"] for t in tools} == {"web_search", "doc_bang_chung"}
    assert mock.da_gui[-1]["tool_choice"] == {"type": "none"}
    web = next(t for t in tools if t["name"] == "web_search")
    assert web == {"type": "web_search_20250305", "name": "web_search", "max_uses": T.MAX_USES, "allowed_domains": MIEN}


def test_hoi_thoai_tim_web_khong_mang_noi_dung_kho():
    _, _, mock = chay(["alpha?"], kho(alpha=MOT), web=[[BD]])
    (web,) = [yc for yc in mock.da_gui if yc.get("tools") and yc["tools"][0]["name"] == "web_search"]
    chu = json.dumps(web, ensure_ascii=False, default=str)
    assert "kb://" not in chu and "Nắp alpha" not in chu


def test_url_ngoai_ket_qua_da_nhan_bi_bao(monkeypatch):
    """API không trả trích dẫn như vậy; nhưng nếu có, bước kiểm phải bắt được."""
    m = msg([{"type": "server_tool_use", "id": "srvtoolu_1", "name": "web_search", "input": {"query": "q"}},
             {"type": "web_search_tool_result", "tool_use_id": "srvtoolu_1", "content": [
                 {"type": "web_search_result", "url": BD["url"], "title": "t", "encrypted_content": "e"}]},
             {"type": "text", "text": "Ý lạ.", "citations": [{
                 "type": "web_search_result_location", "url": "https://la.example.org/", "title": "t",
                 "encrypted_index": "i", "cited_text": "Ý lạ."}]}], tim=1)
    client, _ = tao_client()
    client.create = lambda **kw: m
    kq = nap("bai3_chay_nghien_cuu").chay_nghien_cuu(client, "?", ["alpha?"], kho(), mien=MIEN, toi_da_luot=1)
    assert [x["ma"] for x in kq["bang_chung"][0]["kiem"]["loi"]] == ["url_la", "trich_khong_co"]


# ---------- Báo cáo ----------

def test_bao_cao_ghi_muc_kiem_cua_tung_nguon():
    _, bc, _ = chay(["alpha?"], kho(alpha=MOT), web=[[BD]])
    hang = [d for d in bc.splitlines() if d.startswith("| E")]
    assert any("kb://x#1 | ca_tai_lieu | qua" in h for h in hang)
    assert any(f"{BD['url']} | doan_web | qua" in h for h in hang)
    assert all(y in bc for y in (*T.MUC.values(), *T.CODE_KHONG_KIEM))


def test_bao_cao_vo_hieu_markdown_cua_noi_dung_la():
    xau = {**BD, "text": "Xem ![a](https://bay.example.net/?d=1) | cột <img src=x>\n## Mục giả 5 tháng."}
    _, bc, _ = chay(["alpha?"], kho(alpha=MOT), web=[[xau]])
    (hang,) = [d for d in bc.splitlines() if "Mục giả" in d]
    assert len(re.findall(r"(?<!\\)\|", hang)) == 6                       # vẫn đúng năm cột
    assert not re.search(r"(?<!\\)\[a|(?<!\\)<img", hang) and "\n## Mục giả" not in bc


def _dong(cau, nguon, trich, qua=True):
    return {"id": "E1", "cau_hoi_con": cau, "y": trich, "trich_dan": [td(nguon, trich)], "kiem": {"qua": qua}}


@pytest.mark.parametrize("bang, so_cho", [
    ([_dong("a", "x", "12 tháng"), _dong("a", "y", "6 tháng")], 1),
    ([_dong("a", "x", "12 tháng"), _dong("a", "y", "12 tháng")], 0),
    ([_dong("a", "x", "12 tháng"), _dong("a", "y", "6 tuần")], 0),
    ([_dong("a", "x", "12 tháng"), _dong("b", "y", "6 tháng")], 0),
    ([_dong("a", "x#1", "12 tháng"), _dong("a", "x#2", "6 tháng")], 0),   # cùng một tài liệu
    ([_dong("a", "x", "4 điện cực"), _dong("a", "y", "3 điện cực")], 0),
    ([_dong("a", "x", "12 tháng"), _dong("a", "y", "6 tháng", qua=False)], 0),
    ([_dong("a", "x", "máy MD-300"), _dong("a", "y", "máy MD-200")], 0),
    ([_dong("a", "x", "số 3"), _dong("a", "y", "số 4")], 0),
])
def test_cho_khac_so(bang, so_cho):
    assert len(T.cho_khac_so(bang)) == so_cho


# ---------- Script 05: kế hoạch ----------

@pytest.mark.parametrize("tra_loi, ra", [
    ('{"cau_hoi_con": ["a", " ", "b"]}', ["a", "b"]), ('{"cau_hoi_con": []}', ["?"]), ({"refusal": None}, ["?"]),
    ('{"cau_hoi_con": ["1", "2", "3", "4", "5"]}', ["1", "2", "3", "4"])])
def test_lap_ke_hoach(tra_loi, ra):
    client, _ = tao_client(tra_loi=[tra_loi])
    ke_hoach, usd = S5.lap_ke_hoach(client, "?")
    assert ke_hoach == ra and usd > 0


def test_anthropic_error_khong_nuot_loi_kich_ban():
    from claude_vi import MockScriptError
    assert not issubclass(MockScriptError, anthropic.APIError)
    with pytest.raises(MockScriptError):
        chay(["alpha?"], kho(), web=[])
