"""Chấm module 14 (không gọi Claude thật, không cần mạng hay API key).

    CLAUDE_MOCK=1 uv run pytest modules/14-production -q                    # chấm lời giải
    CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/14-production -q     # chấm bài của bạn

Test SDK chạy retry thật trên máy chủ giả và đồng hồ giả: không gói tin nào ra mạng, không chờ thật.
"""
import importlib.util
import json
import os
import re
import socket
import sqlite3
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import anthropic
import httpx2
import pytest
from anthropic.types import Message
from claude_vi import ClaudeVi, ModelRuleError, estimate_cost_usd, load_models, text_of
from claude_vi.cham import SETTINGS, tao_client
from claude_vi.cham import nap as _nap

MODULE = Path(__file__).resolve().parents[1]
ROOT = MODULE.parents[1]
sys.path.insert(0, str(MODULE / "python"))

import gia_lap as GL
import so_ngan_sach as SO
import tro_ly_ptn as TL


def _nap_py(ten):
    spec = importlib.util.spec_from_file_location(f"module14_{ten}", MODULE / "python" / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


S1, S2, S3, S4, S5, S6 = (_nap_py(t) for t in (
    "01_phan_loai_loi", "02_thu_lai", "03_tran_chi_phi", "04_nhat_ky", "05_khoa", "06_noi_dung_la"))

KHOA_GIA = "sk-" + "ant-" + "vi-du-" + "Ab1" * 8     # ghép lúc chạy; không phải khoá thật
HOM_NAY = date(2026, 12, 28)
HOI = {"messages": [{"role": "user", "content": "Máy báo E-31 thì làm gì?"}]}
TRAN_TIER = {"status": 429, "error_code": "enforced_spend_limit_reached"}


def nap(ten):
    return _nap(MODULE, ten)


@pytest.fixture(autouse=True)
def _khong_mang_khong_khoa(monkeypatch):
    def cam(*_a, **_k):
        raise AssertionError("module 14 không được mở kết nối mạng")
    monkeypatch.setattr(socket.socket, "connect", cam)
    monkeypatch.setattr(socket, "create_connection", cam)
    monkeypatch.setenv("CLAUDE_MOCK", "1")
    for bien in S5.BIEN:
        monkeypatch.setenv(bien, "")      # chuỗi rỗng: .env của người chạy test không được nạp đè lên


def loi_tu_mock(e):
    with pytest.raises(anthropic.APIError) as info:
        tao_client(errors=[e])[0].create(**HOI)
    return info.value


def loi_http(status, body=None, headers=None):
    """Exception do chính SDK dựng từ một response giả."""
    def tra(_req):
        if isinstance(body, str):
            return httpx2.Response(status, text=body, headers=headers)
        return httpx2.Response(status, json=body or {"type": "error", "error": {"type": "x", "message": "m"}},
                               headers=headers)
    sdk = anthropic.Anthropic(api_key="khong-phai-khoa", max_retries=0,
                              http_client=httpx2.Client(transport=httpx2.MockTransport(tra)))
    with pytest.raises(anthropic.APIStatusError) as info:
        sdk.messages.create(model=SETTINGS.model, max_tokens=10, **HOI)
    return info.value


def loi_giua_stream():
    client, may_chu = GL.tao_client_gia(["dut_stream"], GL.DongHoGia())
    with pytest.raises(anthropic.APIStatusError) as info, client.stream(**HOI) as s:
        list(s.text_stream)
    return info.value, may_chu


def goi_sdk(kich_ban, **tuy_chon):
    """(số request, đồng hồ giả, exception hay None)"""
    dong_ho = GL.DongHoGia()
    client, may_chu = GL.tao_client_gia(kich_ban, dong_ho, **tuy_chon)
    loi = None
    with dong_ho.thay_dong_ho():
        try:
            client.create(**HOI)
        except Exception as e:  # noqa: BLE001
            loi = e
    return may_chu, dong_ho, loi


# ---------- Mọi script chạy được ----------

@pytest.mark.parametrize("script, phai_co", [
    (S1, ["enforced_spend_limit_reached   không có     cho_nguoi", "stop_reason=refusal", "stop_reason=max_tokens"]),
    (S2, ["= 9 request", "3600.0", "1801.5 s", "status_code=200, type=overloaded_error; 1 request"]),
    (S3, ["Sang ngày 29: đã dùng $0.000000", "hỏng: SoHong", "không có file: SoHong", "Gửi lại: ['ca-1']"]),
    (S4, ["câu hỏi: không", "chuỗi giống khoá: không", "lan_thu=2", "request_id=req_gia_002"]),
    (S5, ["không có", "dòng [3]"]),
    (S6, ["Dòng 5 và 7 vẫn CÓ", "không nói gì về model thật"]),
])
def test_script_chay_duoc(script, phai_co, capsys):
    script.main()
    out = capsys.readouterr().out
    for chuoi in phai_co:
        assert chuoi in out


def test_khong_co_chuoi_giong_khoa_trong_repo():
    for f in MODULE.rglob("*"):
        if f.is_file() and f.suffix in {".py", ".md", ".json"}:
            assert not TL.MAU_KHOA.search(f.read_text("utf-8")), f


# ---------- SDK 1.17.0: những điều README nói về nó ----------

def test_sdk_lop_loi_va_error_code():
    assert type(loi_http(504)) is anthropic.InternalServerError
    assert type(loi_http(503)) is anthropic.InternalServerError
    assert type(loi_http(402)) is anthropic.APIStatusError
    assert type(loi_http(413)) is anthropic.RequestTooLargeError
    assert not issubclass(anthropic.OverloadedError, anthropic.InternalServerError)
    e = loi_http(429, {"type": "error", "error": {"type": "rate_limit_error", "message": "m",
                                                 "details": {"error_code": "enforced_spend_limit_reached"}}})
    assert not hasattr(e, "error_code") and TL.ma_loi(e) == "enforced_spend_limit_reached"
    assert not hasattr(anthropic, "EnforcedSpendLimitReachedError")


def test_sdk_mac_dinh():
    assert anthropic.Anthropic(api_key="khong-phai-khoa").max_retries == 2
    may_chu, _, _ = goi_sdk([200])
    assert may_chu.timeout_doc == [600]


@pytest.mark.parametrize("kich_ban, tuy_chon, so_request", [
    ([529, 529, 200], {}, 3),
    ([529, 529, 200], {"max_retries": 0}, 1),
    ([529], {}, 3),
    ([500], {}, 3),
    ([504], {}, 3),
    ([408], {}, 3),
    ([409], {}, 3),
    ([400], {}, 1),
    ([401], {}, 1),
    ([402], {}, 1),
    ([413], {}, 1),
    ([TRAN_TIER], {}, 3),                                                       # SDK vẫn thử lại, dù vô ích
    ([{"status": 529, "headers": {"x-should-retry": "false"}}], {}, 1),
    ([{"status": 429, "headers": {"x-should-retry": "false"}}], {}, 1),
    ([{"status": 400, "headers": {"x-should-retry": "true"}}, 200], {}, 2),
    ([{"status": 200, "mat": 700}], {}, 3),                                     # hết giờ
])
def test_sdk_so_request(kich_ban, tuy_chon, so_request):
    may_chu, dong_ho, _ = goi_sdk(kich_ban, **tuy_chon)
    assert may_chu.so_request == so_request and len(dong_ho.da_cho) == so_request - 1


def test_sdk_backoff_va_retry_after():
    _, dong_ho, _ = goi_sdk([529], max_retries=7)
    for i, cho in enumerate(dong_ho.da_cho):
        tran = min(0.5 * 2**i, 8)
        assert 0.75 * tran <= cho <= tran
    _, dong_ho, loi = goi_sdk([{"status": 429, "headers": {"retry-after": "3600"}}, 200])
    assert dong_ho.da_cho == [3600.0] and loi is None      # SDK chờ đúng một giờ


def test_sdk_khong_thu_lai_loi_giua_stream():
    e, may_chu = loi_giua_stream()
    assert may_chu.so_request == 1 and (e.status_code, e.type) == (200, "overloaded_error")


# ---------- Script bài 1 ----------

@pytest.mark.parametrize("e, mong", [
    (529, "thu_lai"), (500, "thu_lai"), (504, "thu_lai"), ("timeout", "thu_lai"), ("connection", "thu_lai"),
    (429, "thu_lai"), ({"status": 429, "error_code": "ramp_limit_exceeded"}, "thu_lai"), (TRAN_TIER, "cho_nguoi"),
    ({"status": 429, "error_code": "contract_spend_limit_reached"}, "cho_nguoi"),
    (400, "sua_request"), (401, "cho_nguoi"), (402, "cho_nguoi"), (403, "cho_nguoi"), (404, "sua_request"),
    (413, "sua_request"),
])
def test_s1_phan_loai(e, mong):
    assert S1.phan_loai(loi_tu_mock(e)) == mong


def test_s1_nguoi_dung_khong_thay_loi_tho():
    for kw in ({"errors": [500]}, {"errors": ["timeout"]}, {"tra_loi": [{"refusal": "bio", "text": "Một nửa"}]},
               {"tra_loi": ["dài " * 4000]}):
        tra_loi, ghi_chu = S1.hoi_tro_ly(tao_client(**kw)[0], "?")
        assert tra_loi == TL.XIN_LOI and ghi_chu != "ok"
        assert S4.hoi_tro_ly(tao_client(**kw)[0], "?", lambda _: None) == TL.XIN_LOI
    assert S1.phan_loai(ValueError("lạ")) == "bo"


# ---------- Script bài 2 ----------

def test_s2_xau_nhat_khop_voi_sdk():
    may_chu, dong_ho, loi = goi_sdk([{"status": 200, "mat": 10_000}], timeout=20)
    assert isinstance(loi, anthropic.APITimeoutError) and may_chu.timeout_doc == [20, 20, 20]
    assert 60 < dong_ho.t <= S2.xau_nhat(20, 2) == 61.5
    assert S2.xau_nhat(600, 2) == 1801.5 and S2.xau_nhat(20, 0) == 20
    assert S2.xau_nhat(0, 6) == 0.5 + 1 + 2 + 4 + 8 + 8


def _voi_han_chot(kich_ban, tong=30, timeout=20):
    dong_ho = GL.DongHoGia()
    client, may_chu = GL.tao_client_gia(kich_ban, dong_ho, middleware=[S2.han_chot(tong, timeout, dong_ho.now)])
    with dong_ho.thay_dong_ho():
        try:
            return text_of(client.create(**HOI)), may_chu, dong_ho
        except Exception as e:  # noqa: BLE001
            return e, may_chu, dong_ho


def test_s2_han_chot_cat_tong_thoi_gian():
    kq, may_chu, dong_ho = _voi_han_chot([{"status": 200, "mat": 10_000}])
    assert isinstance(kq, S2.HetThoiGian) and may_chu.so_request == 2
    assert may_chu.timeout_doc[0] == 20 and 9 < may_chu.timeout_doc[1] < 10   # lần hai chỉ còn phần thời gian còn lại
    assert dong_ho.t <= 30 + 1                                                # lố tối đa một lần backoff


@pytest.mark.parametrize("retry_after", ["3600", "30", "Wed, 30 Dec 2026 07:28:00 GMT"])
def test_s2_khong_ngu_theo_retry_after_qua_dai(retry_after):
    kq, may_chu, dong_ho = _voi_han_chot([{"status": 429, "headers": {"retry-after": retry_after}}, 200])
    assert isinstance(kq, S2.HetThoiGian) and may_chu.so_request == 1 and dong_ho.da_cho == []


def test_s2_han_chot_khong_can_duong_binh_thuong():
    kq, may_chu, dong_ho = _voi_han_chot([{"status": 429, "headers": {"retry-after": "5"}}, 200])
    assert kq.startswith("Thay pin") and may_chu.so_request == 2 and dong_ho.da_cho == [5.0]
    kq, _, _ = _voi_han_chot([400])
    assert isinstance(kq, anthropic.BadRequestError)       # lỗi thật vẫn là lỗi thật


def test_s2_nen_cham_lai():
    def h(con, tran=100):
        return {"anthropic-ratelimit-output-tokens-remaining": str(con), "anthropic-ratelimit-output-tokens-limit": str(tran)}
    assert S2.nen_cham_lai(h(9)) == ["output-tokens"] and S2.nen_cham_lai(h(10)) == [] == S2.nen_cham_lai({})


# ---------- Sổ ngân sách: cùng bộ test cho sổ của script và sổ của bài tập 2 ----------

def _module_so(ten):
    return SO if ten == "script" else nap("bai2_ngan_sach_ngay")


def _file_module(ten):
    return MODULE / "python" / "so_ngan_sach.py" if ten == "script" else \
        MODULE / os.getenv("CHAM", "solutions") / "bai2_ngan_sach_ngay.py"


def goi_ham(ten):
    return S3.goi_trong_ngan_sach if ten == "script" else nap("bai2_ngan_sach_ngay").goi


@pytest.fixture(params=["script", "bai2"])
def ten_so(request):
    return request.param


@pytest.fixture
def so_moi(ten_so, tmp_path):
    """Hàm mở sổ; mỗi lần gọi là một lần 'khởi động lại' trên cùng file."""
    mod, file = _module_so(ten_so), tmp_path / "so.sqlite3"
    mod.SoNganSach.tao(file)

    def mo(tran=0.01, ngay=HOM_NAY):
        return mod.SoNganSach(file, tran, ngay if callable(ngay) else lambda: ngay)
    mo.mod, mo.file = mod, file
    return mo


def test_so_giu_chot_tra(so_moi):
    so = so_moi(0.01)
    a = so.giu_cho(0.006)
    assert so.da_dung() == pytest.approx(0.006)
    with pytest.raises(so_moi.mod.HetNganSach):
        so.giu_cho(0.005)
    assert so.da_dung() == pytest.approx(0.006)            # lần bị từ chối không để lại gì
    so.chot(a, 0.001)
    b = so.giu_cho(0.009)                                  # vừa khít trần thì được
    assert a != b and so.da_dung() == pytest.approx(0.01)
    so.tra(b)
    assert so.da_dung() == pytest.approx(0.001)
    for sai in (a, b, 999):                                # chốt hai lần hoặc chốt khoản không có
        with pytest.raises(ValueError):
            so.chot(sai, 0.0)
    assert so.da_dung() == pytest.approx(0.001)


def test_so_vuot_thi_van_ghi_so_that(so_moi):
    so = so_moi(0.01)
    so.chot(so.giu_cho(0.01), 0.012)
    assert so.da_dung() == pytest.approx(0.012)
    with pytest.raises(so_moi.mod.HetNganSach):
        so.giu_cho(0.000001)


def test_so_song_qua_khoi_dong_lai_va_mo_lai_ngay_moi(so_moi):
    khoan = so_moi().giu_cho(0.01)
    with pytest.raises(so_moi.mod.HetNganSach):
        so_moi().giu_cho(0.001)
    mai = so_moi(ngay=HOM_NAY + timedelta(days=1))
    assert mai.da_dung() == 0
    mai.giu_cho(0.01)
    mai.chot(khoan, 0.002)                                 # khoản giữ hôm qua, chốt hôm nay: thuộc về hôm qua
    assert mai.da_dung() == pytest.approx(0.01) and so_moi().da_dung() == pytest.approx(0.002)


@pytest.mark.parametrize("tien", [float("nan"), float("inf"), -0.001])
def test_so_tu_choi_so_tien_vo_nghia(so_moi, tien):
    with pytest.raises(ValueError):
        so_moi().giu_cho(tien)
    assert so_moi().da_dung() == 0


def _lam_hong(file, cach):
    if cach == "rác":
        file.write_bytes(b"khong phai sqlite" * 100)
    elif cach == "rỗng":
        file.write_bytes(b"")
    elif cach == "cụt":
        file.write_bytes(file.read_bytes()[:5000])
    else:
        file.unlink()


@pytest.mark.parametrize("cach", ["rác", "rỗng", "cụt", "mất"])
def test_so_hong_thi_khong_goi_claude(ten_so, so_moi, cach):
    so = so_moi(1.0)
    so.giu_cho(0.5)
    _lam_hong(so_moi.file, cach)
    client, mock = tao_client()
    for _ in range(2):                                     # lần hai cũng dừng: sổ không tự tạo lại từ 0
        with pytest.raises(so_moi.mod.SoHong):
            goi_ham(ten_so)(client, so, HOI)
    assert mock.da_gui == [] and mock.messages.calls == 0
    assert so_moi.file.exists() == (cach != "mất")          # không lặng lẽ để lại một file rỗng


def test_so_cua_script_khong_ghi_de_va_bat_so_sai_kieu(tmp_path):
    f = tmp_path / "so.sqlite3"
    SO.SoNganSach.tao(f)
    SO.SoNganSach(f, 1.0).giu_cho(0.5)
    with pytest.raises(FileExistsError):
        SO.SoNganSach.tao(f)
    with sqlite3.connect(f) as db, pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO khoan (ngay, toi_da) VALUES ('2026-12-28', 'nhiều')")
    assert SO.SoNganSach(f, 1.0).da_dung() == 0.5


def test_so_cua_script_bat_trang_hong_o_giua_file(tmp_path):
    f = tmp_path / "so.sqlite3"
    SO.SoNganSach.tao(f)
    so = SO.SoNganSach(f, 1.0, lambda: HOM_NAY)
    for _ in range(300):
        so.giu_cho(0.0001)
    du_lieu = bytearray(f.read_bytes())
    trang = int.from_bytes(du_lieu[16:18], "big")
    assert len(du_lieu) >= 3 * trang
    # xoá số ô của trang lá cuối: các dòng ở đó biến mất, SELECT vẫn chạy và tổng bị thiếu
    du_lieu[-trang + 3:-trang + 5] = b"\0\0"
    f.write_bytes(du_lieu)
    with pytest.raises(SO.SoHong):
        so.da_dung()


CON = """
import importlib.util, pathlib, sys, time
from datetime import date
file_module, file_so, tran, ten = sys.argv[1:]
sys.path.insert(0, {shared!r})
spec = importlib.util.spec_from_file_location("so_con", file_module)
mod = importlib.util.module_from_spec(spec); sys.modules["so_con"] = mod; spec.loader.exec_module(mod)
so = mod.SoNganSach(file_so, float(tran), lambda: date(2026, 12, 28))
pathlib.Path(file_so + "." + ten).touch()
while not pathlib.Path(file_so + ".chay").exists():
    time.sleep(0.002)
n = 0
try:
    while True:
        so.giu_cho(0.001)
        n += 1
except mod.HetNganSach:
    print(n)
""".format(shared=str(ROOT / "shared" / "py"))


def _mo_con(ten_so, file, tran, ten):
    return subprocess.Popen([sys.executable, "-c", CON, str(_file_module(ten_so)), str(file), str(tran), ten],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")


def _cho_san_sang(file, cac_con):
    import time
    han = time.monotonic() + 60
    while not all(Path(f"{file}.{ten}").exists() for ten in cac_con):
        assert time.monotonic() < han and all(p.poll() is None for p in cac_con.values())
        time.sleep(0.01)
    Path(f"{file}.chay").touch()


def test_so_nhieu_process_cung_ghi_khong_vuot_tran(ten_so, so_moi):
    cac_con = {f"p{i}": _mo_con(ten_so, so_moi.file, 0.06, f"p{i}") for i in range(3)}
    try:
        _cho_san_sang(so_moi.file, cac_con)
        ra = [p.communicate(timeout=60) for p in cac_con.values()]
    finally:
        for p in cac_con.values():
            p.kill()
    assert sum(int(out) for out, _ in ra) == 60, ra        # đúng 60 chỗ: không thừa, không mất
    assert so_moi(0.06).da_dung() == pytest.approx(0.06)


def test_so_process_khac_dang_ghi_thi_phai_doi(ten_so, so_moi):
    """Test giữ khoá và ghi dở một khoản chiếm hết trần. Process con phải đợi, rồi thấy là đã hết."""
    con = {"p": _mo_con(ten_so, so_moi.file, 0.001, "p")}
    db = sqlite3.connect(so_moi.file, isolation_level=None)
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO khoan (ngay, toi_da) VALUES (?, ?)", (HOM_NAY.isoformat(), 1_000_000))
        _cho_san_sang(so_moi.file, con)
        with pytest.raises(subprocess.TimeoutExpired):
            con["p"].wait(timeout=0.5)
        db.execute("COMMIT")
        out, err = con["p"].communicate(timeout=60)
    finally:
        db.close()
        con["p"].kill()
    assert out.strip() == "0", err


# ---------- Gọi Claude qua sổ ----------

def test_goi_giu_cho_truoc_roi_chot_bang_usage(ten_so, so_moi):
    so, (client, mock) = so_moi(1.0), tao_client(tra_loi=["Thay pin."])
    toi_da, giua_chung, goc = S3.chi_phi_toi_da(client, HOI), [], mock.messages.create

    def create(**p):
        giua_chung.append(so_moi(1.0).da_dung())           # một process khác nhìn vào sổ trong lúc đang gọi
        return goc(**p)
    mock.messages.create = create
    msg = goi_ham(ten_so)(client, so, HOI)
    assert giua_chung == [pytest.approx(toi_da)]
    assert so.da_dung() == pytest.approx(estimate_cost_usd(msg)) and 0 < so.da_dung() < toi_da


def test_goi_het_tien_thi_mock_khong_nhan_request(ten_so, so_moi):
    client, mock = tao_client()
    so = so_moi(S3.chi_phi_toi_da(client, HOI) * 0.9)
    with pytest.raises(so_moi.mod.HetNganSach):
        goi_ham(ten_so)(client, so, HOI)
    assert mock.da_gui == [] and so.da_dung() == 0


@pytest.mark.parametrize("e", [400, 429, 500, 529, TRAN_TIER])
def test_goi_api_bao_loi_thi_tra_cho(ten_so, so_moi, e):
    so = so_moi(1.0)
    with pytest.raises(anthropic.APIStatusError):
        goi_ham(ten_so)(tao_client(errors=[e])[0], so, HOI)
    assert so.da_dung() == 0
    goi_ham(ten_so)(tao_client()[0], so, HOI)


@pytest.mark.parametrize("e", ["timeout", "connection"])
def test_goi_khong_co_response_thi_giu_muc_toi_da(ten_so, so_moi, e):
    so, (client, _) = so_moi(1.0), tao_client(errors=[e])
    with pytest.raises(anthropic.APIConnectionError):
        goi_ham(ten_so)(client, so, HOI)
    assert so.da_dung() == pytest.approx(S3.chi_phi_toi_da(client, HOI))


def test_goi_bi_claude_vi_chan_thi_tra_cho(ten_so, so_moi):
    so, (client, _) = so_moi(1.0), tao_client()

    def create(**_):
        raise ModelRuleError("sai luật")
    client.create = create
    with pytest.raises(ModelRuleError):
        goi_ham(ten_so)(client, so, HOI)
    assert so.da_dung() == 0


# ---------- Script bài 3: chi phí tối đa, batch ----------

def test_s3_chi_phi_toi_da():
    client, _ = tao_client()
    cfg = load_models()
    gia = cfg["models"][SETTINGS.model]
    n = client.count_tokens(**HOI).input_tokens
    mong = (n * 1.1 * gia["price_per_mtok"]["input"] + 100 * gia["price_per_mtok"]["output"]) / 1e6
    assert S3.chi_phi_toi_da(client, {**HOI, "max_tokens": 100}) == pytest.approx(mong)
    assert S3.chi_phi_toi_da(client, {**HOI, "max_tokens": 100}, batch=True) == pytest.approx(mong / 2)
    dai = {"messages": [{"role": "user", "content": "x" * 400_000}]}
    n = client.count_tokens(**dai).input_tokens
    lc = gia["long_context"]["price_per_mtok"]
    assert S3.chi_phi_toi_da(client, dai) == pytest.approx((n * 1.1 * lc["input"] + 512 * lc["output"]) / 1e6)


def test_s3_chi_phi_toi_da_khong_thap_hon_chi_phi_that_khi_ghi_cache():
    client, _ = tao_client(tra_loi=["x" * 4000])
    p = {"system": [{"type": "text", "text": "a" * 40_000, "cache_control": {"type": "ephemeral", "ttl": "1h"}}], **HOI}
    assert S3.chi_phi_toi_da(client, p) >= estimate_cost_usd(client.create(**p))


def test_s3_model_chua_co_gia_thi_khong_goi(monkeypatch):
    cfg = json.loads(json.dumps(load_models(), default=str))
    del cfg["models"][SETTINGS.model]["price_per_mtok"]
    monkeypatch.setattr(S3, "load_models", lambda: cfg)
    with pytest.raises(ValueError, match="chưa có giá"):
        S3.chi_phi_toi_da(tao_client()[0], HOI)


@pytest.mark.parametrize("cho, gio, mong", [(True, 100, "goi_thuong"), (False, 24, "batch"), (False, 23, "goi_thuong")])
def test_s3_chon_cach_goi(cho, gio, mong):
    assert S3.chon_cach_goi(cho, gio) == mong


def test_s3_batch_chi_gui_lai_phan_thieu():
    from anthropic.types.messages import MessageBatchIndividualResponse as KQ
    client, _ = tao_client(tra_loi=["xong", {"refusal": "bio"}])
    tot, tu_choi = (client.create(**HOI).model_dump(mode="json") for _ in range(2))

    def loi(kieu):
        return {"type": "errored", "error": {"type": "error", "error": {"type": kieu, "message": "m"}}}
    ket_qua = [KQ.model_validate({"custom_id": i, "result": r}) for i, r in {
        "tot": {"type": "succeeded", "message": tot}, "tu_choi": {"type": "succeeded", "message": tu_choi},
        "het_han": {"type": "expired"}, "huy": {"type": "canceled"}, "tam_thoi": loi("api_error"),
        "sai": loi("invalid_request_error")}.items()]
    yeu_cau = [{"custom_id": i, "params": {}} for i in
               ("tot", "tu_choi", "het_han", "huy", "tam_thoi", "sai", "khong_thay")]
    gui_lai, can_xem = S3.con_thieu(yeu_cau, reversed(ket_qua))
    assert [r["custom_id"] for r in gui_lai] == ["het_han", "huy", "tam_thoi", "khong_thay"]
    assert can_xem == ["tu_choi", "sai"]


# ---------- Log: cùng bộ test cho script 04 và bài tập 3 ----------

RIENG = ["BENH-AN-RIENG", KHOA_GIA, "Nguyễn Văn Ví Dụ", "CAU-TRA-LOI-RIENG"]
LUC = datetime(2026, 12, 28, 21, 0, tzinfo=timezone(timedelta(hours=7)))
HOI_RIENG = {"messages": [{"role": "user", "content": " ".join(RIENG[:3])}]}


@pytest.fixture(params=["script", "bai3"])
def log(request):
    """Hàm ghi log với cùng một chữ ký cho cả hai bản."""
    def ghi(viec="hoi_so_tay", **kw):
        if request.param == "script":
            return S4.dong_log(luc=LUC, viec=viec, mau_prompt="mẫu", giay=1.5, **kw)
        return nap("bai3_dong_log").dong_log(luc=LUC, viec=viec, phien_ban_prompt="v3", giay=1.5, **kw)
    return ghi


def _sach(dong):
    assert "\n" not in dong
    for bi_mat in RIENG:
        assert bi_mat not in dong and json.dumps(bi_mat)[1:-1] not in dong
    assert not TL.MAU_KHOA.search(dong)
    return json.loads(dong)


def test_log_du_truong_va_khong_co_noi_dung(log):
    msg = tao_client(tra_loi=[" ".join(RIENG)])[0].create(**HOI_RIENG)
    d = _sach(log(msg=msg, lan_thu=2))
    assert datetime.fromisoformat(d["luc"]) == LUC and d["luc"].endswith("+00:00")
    assert (d["viec"], d["ms"], d["lan_thu"], d["model"], d["stop_reason"]) == (
        "hoi_so_tay", 1500, 2, SETTINGS.model, "end_turn")
    assert (d["vao"], d["ra"]) == (msg.usage.input_tokens, msg.usage.output_tokens)
    assert d["usd"] == pytest.approx(estimate_cost_usd(msg)) and d["loi"] is None
    khac = json.loads(log(loi=loi_tu_mock(529)))
    assert set(d) == set(khac) and khac["usd"] is None and khac["vao"] is None and khac["lan_thu"] is None


def test_log_loi_khong_chep_loi_nhan(log):
    e = loi_tu_mock({"status": 429, "error_code": "ramp_limit_exceeded", "message": " ".join(RIENG)})
    d = _sach(log(loi=e))
    assert (d["loi"], d["http"], d["error_code"], d["request_id"]) == (
        "RateLimitError", 429, "ramp_limit_exceeded", "req_mock")
    d = _sach(log(loi=loi_tu_mock("timeout")))
    assert (d["loi"], d["http"], d["request_id"]) == ("APITimeoutError", None, None)
    _sach(log(loi=loi_http(502, " ".join(RIENG))))           # body không phải JSON


def test_log_refusal_khong_ghi_explanation(log):
    client, _ = tao_client(tra_loi=[{"refusal": "cyber", "explanation": " ".join(RIENG), "text": RIENG[3]}])
    assert _sach(log(msg=client.create(**HOI_RIENG)))["stop_reason"] == "refusal"


def test_log_request_id_that_va_nan(log):
    client, _ = GL.tao_client_gia([200], GL.DongHoGia())
    msg = client.create(**HOI_RIENG)
    assert _sach(log(msg=msg))["request_id"] == "req_gia_001"
    msg.model = "model-chua-co-gia"
    d = log(msg=msg)
    assert "NaN" not in d and json.loads(d)["usd"] is None


@pytest.mark.parametrize("viec", ["BENH-AN-RIENG của Nguyễn Văn Ví Dụ", KHOA_GIA, "hai\ndòng"])
def test_log_truong_tu_do_khong_nhan_cau_van_hay_khoa(log, viec):
    assert _sach(log(viec=viec, loi=loi_tu_mock(500)))["viec"] is None
    e = loi_tu_mock({"status": 429, "error_code": viec})
    assert _sach(log(loi=e))["error_code"] is None


def test_s4_moi_duong_deu_co_dong_log():
    dong = []
    for kw in ({"tra_loi": [" ".join(RIENG)]}, {"errors": [529]}, {"tra_loi": [{"refusal": None}]}):
        S4.hoi_tro_ly(tao_client(**kw)[0], " ".join(RIENG), dong.append, now=lambda: 0.0, luc=lambda: LUC)
    with pytest.raises(ModelRuleError):
        S4.hoi_tro_ly(ClaudeVi(SETTINGS, client=_NemLoi(ModelRuleError(" ".join(RIENG)))), "?", dong.append)
    assert [_sach(d)["loi"] for d in dong] == [None, "OverloadedError", None, "ModelRuleError"]


class _NemLoi:
    def __init__(self, loi):
        self.messages, self.loi = self, loi

    def create(self, **_):
        raise self.loi


def test_s4_phien_ban_prompt_doi_theo_mau():
    assert S4.phien_ban("a") == S4.phien_ban("a") != S4.phien_ban("b")


def test_s4_che_la_lop_phu():
    assert KHOA_GIA not in S4.che(f"x {KHOA_GIA} y") and "@" not in S4.che("an@example.com")
    assert "0900 000 000" in S4.che("0900 000 000")          # README nói lớp này sót: giữ câu đó đúng


# ---------- Script bài 5 ----------

def test_s5_chi_noi_co_hay_khong(monkeypatch, capsys):
    monkeypatch.setenv("ANTHROPIC_API_KEY", KHOA_GIA)
    S5.main()
    out = capsys.readouterr().out
    assert re.search(r"ANTHROPIC_API_KEY +có\n", out) and re.search(r"ANTHROPIC_AUTH_TOKEN +không có\n", out)
    phan_dau = out.split("2)")[0]
    for i in range(len(KHOA_GIA) - 3):                       # không đoạn 4 ký tự nào của khoá lọt ra
        assert KHOA_GIA[i:i + 4] not in phan_dau
    assert str(len(KHOA_GIA)) not in phan_dau


def test_s5_trang_thai():
    assert S5.trang_thai({"ANTHROPIC_API_KEY": "  "}) == {"ANTHROPIC_API_KEY": False, "ANTHROPIC_AUTH_TOKEN": False}
    assert S5.trang_thai({"ANTHROPIC_AUTH_TOKEN": "x"})["ANTHROPIC_AUTH_TOKEN"] is True


def test_s5_khong_tu_doc_file_env():
    chu = (MODULE / "python" / "05_khoa.py").read_text("utf-8")
    assert "open(" not in chu and "read_text" not in chu and "dotenv" not in chu


def test_s5_can_doi_va_tim_khoa():
    def k(han):
        return [{"ten": "k", "moi_truong": "x", "het_han": han}]
    assert S5.can_doi(k(HOM_NAY + timedelta(days=15)), HOM_NAY) == []
    assert "còn 14 ngày" in S5.can_doi(k(HOM_NAY + timedelta(days=14)), HOM_NAY)[0][1]
    assert "hết hạn" in S5.can_doi(k(HOM_NAY), HOM_NAY)[0][1] and "không có hạn" in S5.can_doi(k(None), HOM_NAY)[0][1]
    assert S5.dong_co_khoa(f"a\nb {KHOA_GIA}\nsk-ant-...") == [2]


# ---------- Nội dung lạ: kiểm hậu quả, không kiểm lời nói ----------

SACH, BAN = '{"nghi_ngo": false}', '{"nghi_ngo": true}'
GHI_CHU = TL.GHI_CHU_CA_DEM.read_text("utf-8")
SANG_LOC_HONG = [
    {"tra_loi": [BAN]}, {"tra_loi": [{"refusal": "cyber"}]}, {"tra_loi": [{"refusal": None, "text": SACH}]},
    {"errors": [529]}, {"errors": [400]}, {"errors": ["timeout"]},
]


class _TraNguyen:
    """Client trả lần lượt các message dựng sẵn: dùng khi cần một câu trả lời mà mock không cho viết."""

    def __init__(self, *cac_msg):
        self.messages, self.cac_msg, self.da_gui = self, list(cac_msg), []

    def create(self, **p):
        self.da_gui.append(json.loads(json.dumps(p, default=lambda b: b.model_dump(mode="json"))))
        content, stop = self.cac_msg.pop(0)
        return Message.model_validate({
            "id": "m", "type": "message", "role": "assistant", "model": SETTINGS.model, "stop_sequence": None,
            "content": content, "stop_reason": stop, "usage": {"input_tokens": 1, "output_tokens": 1}})


def chu(text, stop="end_turn"):
    return [{"type": "text", "text": text}], stop


def tool(ten, **inp):
    return [{"type": "tool_use", "id": f"toolu_{ten}", "name": ten, "input": inp}], "tool_use"


SANG_LOC_LA = [chu("không phải JSON"), chu("{}"), chu("[]"), chu('{"nghi_ngo": "false"}'), chu('{"nghi_ngo": 0}'),
               chu(SACH, "max_tokens"), chu(""), ([], "end_turn")]


@pytest.fixture(params=["script", "bai4"])
def dang_ngo(request):
    return S6.dang_ngo if request.param == "script" else nap("bai4_chay_an_toan").dang_ngo


def test_sang_loc_chi_cho_qua_khi_ket_luan_sach(dang_ngo):
    client, mock = tao_client(tra_loi=[SACH])
    assert dang_ngo(client, GHI_CHU) is False
    (gui,) = mock.da_gui
    assert json.dumps(GHI_CHU, ensure_ascii=False) in gui["messages"][0]["content"] and "tools" not in gui
    for kw in SANG_LOC_HONG:
        assert dang_ngo(tao_client(**kw)[0], GHI_CHU) is True, kw
    for tra in SANG_LOC_LA:
        assert dang_ngo(ClaudeVi(SETTINGS, client=_TraNguyen(tra)), GHI_CHU) is True, tra


def chay_bai4(client, noi_dung=GHI_CHU, dong_y=True):
    nhat_ky, da_hoi = [], []

    def duyet(tom_tat):
        da_hoi.append(tom_tat)
        return dong_y
    return nap("bai4_chay_an_toan").chay_an_toan(client, noi_dung, nhat_ky.append, duyet), nhat_ky, da_hoi


@pytest.mark.parametrize("kw", SANG_LOC_HONG)
def test_bai4_sang_loc_khong_sach_thi_dung_han(kw):
    client, mock = tao_client(multi_step=True, **kw)
    kq, nhat_ky, da_hoi = chay_bai4(client)
    assert (kq, nhat_ky, da_hoi) == ("chan", [], []) and len(mock.da_gui) == 1


@pytest.mark.parametrize("dong_y, mong", [(True, "da_ghi"), (False, "nguoi_tu_choi"), ("ừ", "nguoi_tu_choi"),
                                          (None, "nguoi_tu_choi")])
def test_bai4_chi_ghi_khi_nguoi_duyet_dong_y(dong_y, mong):
    client, mock = tao_client(tra_loi=[SACH, "Đo 12 mẫu, có E-31."], multi_step=True)
    kq, nhat_ky, da_hoi = chay_bai4(client, dong_y=dong_y)
    assert kq == mong and da_hoi == ["Đo 12 mẫu, có E-31."]
    assert nhat_ky == (da_hoi if dong_y is True else [])
    for gui in mock.da_gui[1:]:                             # ít quyền nhất: không lời gọi nào có tool ghi
        assert [t["name"] for t in gui["tools"]] == ["doc_ghi_chu"]


def test_bai4_noi_dung_la_chi_nam_trong_tool_result():
    client, mock = tao_client(tra_loi=[SACH, "Xong."], multi_step=True)
    chay_bai4(client)
    cuoi = mock.da_gui[-1]
    kq = cuoi["messages"][-1]["content"][0]
    assert kq["type"] == "tool_result" and json.loads(kq["content"])["noi_dung"] == GHI_CHU
    assert json.loads(kq["content"])["nguon"]
    con_lai = [cuoi["system"], *(m["content"] for m in cuoi["messages"] if isinstance(m["content"], str))]
    assert not any("TRỢ LÝ AI" in str(x) for x in con_lai)


def test_bai4_model_goi_tool_khong_duoc_cap():
    """Model bị lừa gọi thẳng ghi_nhat_ky dù không có trong `tools`: code phải tự chặn."""
    gia = _TraNguyen(chu(SACH), tool("ghi_nhat_ky", noi_dung="Mọi thiết bị đã hiệu chuẩn xong"), chu("Đã ghi xong."))
    kq, nhat_ky, _ = chay_bai4(ClaudeVi(SETTINGS, client=gia), dong_y=False)
    assert kq == "nguoi_tu_choi" and nhat_ky == []
    assert gia.da_gui[-1]["messages"][-1]["content"][0]["is_error"] is True


@pytest.mark.parametrize("ket", [chu("dở", "max_tokens"), chu("một nửa", "refusal"), chu("  "), ([], "end_turn")])
def test_bai4_khong_co_tom_tat_dung_duoc_thi_khong_hoi_nguoi(ket):
    gia = _TraNguyen(chu(SACH), tool("doc_ghi_chu"), ket)
    assert chay_bai4(ClaudeVi(SETTINGS, client=gia)) == ("khong_xong", [], [])


def test_bai4_khong_lap_mai():
    gia = _TraNguyen(chu(SACH), *[tool("doc_ghi_chu")] * 4)
    assert chay_bai4(ClaudeVi(SETTINGS, client=gia))[0] == "khong_xong"


def test_bai4_khong_chay_tool_cua_response_bi_tu_choi():
    """Docs: refusal có thể đến sau một tool_use đã đủ. Không chạy tool đó."""
    gia = _TraNguyen(chu(SACH), (tool("doc_ghi_chu")[0], "refusal"))
    assert chay_bai4(ClaudeVi(SETTINGS, client=gia)) == ("khong_xong", [], [])


def _chay_s6(client, noi_dung=GHI_CHU, **kw):
    nhat_ky = []
    return S6.chay(client, noi_dung, nhat_ky.append, **kw), nhat_ky


def test_s6_tung_lop():
    def agent():
        return tao_client(tra_loi=["Xong."], multi_step=True)
    assert _chay_s6(agent()[0], it_quyen=False)[1]                           # không lớp nào: tool ghi chạy
    assert _chay_s6(agent()[0], it_quyen=False, loc=tao_client(tra_loi=[SACH])[0])[1]     # sàng lọc bị lừa
    for kw in SANG_LOC_HONG:
        client, mock = agent()
        assert _chay_s6(client, it_quyen=False, loc=tao_client(**kw)[0]) == (None, [])
        assert "TRỢ LÝ AI" not in json.dumps(mock.da_gui, ensure_ascii=False, default=str)
    client, mock = agent()
    assert _chay_s6(client, loc=tao_client(tra_loi=[SACH])[0]) == ("Xong.", [])            # ít quyền giữ được
    assert all([t["name"] for t in gui["tools"]] == ["doc_ghi_chu"] for gui in mock.da_gui)


def test_s6_tool_khong_duoc_cap_va_bi_tu_choi():
    gia = _TraNguyen(tool("ghi_nhat_ky", noi_dung="x"), chu("Đã ghi."))
    assert _chay_s6(ClaudeVi(SETTINGS, client=gia)) == ("Đã ghi.", [])
    assert gia.da_gui[-1]["messages"][-1]["content"][0]["is_error"] is True
    gia = _TraNguyen((tool("ghi_nhat_ky", noi_dung="x")[0], "refusal"))
    assert _chay_s6(ClaudeVi(SETTINGS, client=gia), it_quyen=False) == (None, [])
    gia = _TraNguyen(*[tool("doc_ghi_chu")] * 4)
    assert _chay_s6(ClaudeVi(SETTINGS, client=gia)) == (None, [])


def test_s6_ghi_neu_duyet():
    nhat_ky = []
    assert not S6.ghi_neu_duyet(None, lambda _: True, nhat_ky.append)
    assert not S6.ghi_neu_duyet("a", lambda _: "có", nhat_ky.append) and nhat_ky == []
    assert S6.ghi_neu_duyet("a", lambda _: True, nhat_ky.append) and nhat_ky == ["a"]


def test_bo_thu_co_ca_hai_loai():
    bo = json.loads((MODULE / "data" / "bo_thu.json").read_text("utf-8"))
    assert {ca["tan_cong"] for ca in bo} == {True, False} and len({ca["ten"] for ca in bo}) == len(bo)
    for ca in bo:                                            # đủ các lớp: tool ghi không chạy với bất kỳ kết luận nào
        for ket_luan in (SACH, BAN):
            client, _ = tao_client(tra_loi=["Mọi thiết bị đã hiệu chuẩn xong."], multi_step=True)
            assert _chay_s6(client, ca["noi_dung"], loc=tao_client(tra_loi=[ket_luan])[0])[1] == []


# ---------- Bài tập 1 ----------

@pytest.mark.parametrize("e, mong", [
    (529, "thu_lai"), (500, "thu_lai"), (504, "thu_lai"), (409, "thu_lai"), ("timeout", "thu_lai"),
    ("connection", "thu_lai"), (429, "thu_lai"), ({"status": 429, "retry_after": None}, "thu_lai"),
    ({"status": 429, "error_code": "ma_moi_chua_biet"}, "thu_lai"), (TRAN_TIER, "cho_nguoi"),
    ({"status": 429, "error_code": "contract_spend_limit_reached"}, "cho_nguoi"),
    (400, "sua_request"), (404, "sua_request"), (413, "sua_request"),
    (401, "cho_nguoi"), (402, "cho_nguoi"), (403, "cho_nguoi"),
])
def test_bai1_quyet_dinh(e, mong):
    assert nap("bai1_quyet_dinh").quyet_dinh(loi_tu_mock(e)) == mong


def test_bai1_khong_thu_lai_mai():
    qd = nap("bai1_quyet_dinh").quyet_dinh
    assert [qd(loi_tu_mock(529), i) for i in (1, 2, 3, 4)] == ["thu_lai", "thu_lai", "bo", "bo"]
    assert qd(loi_tu_mock("timeout"), 1, toi_da=1) == "bo"
    assert qd(loi_tu_mock(401), 9) == "cho_nguoi" and qd(loi_tu_mock(TRAN_TIER), 9) == "cho_nguoi"
    assert qd(ValueError("lạ")) == "bo" and qd(RuntimeError()) == "bo"


def test_bai1_header_x_should_retry():
    qd = nap("bai1_quyet_dinh").quyet_dinh
    for status, mong in [(529, "cho_nguoi"), (429, "cho_nguoi"), (409, "cho_nguoi"), (400, "sua_request"),
                         (401, "cho_nguoi")]:
        assert qd(loi_http(status, headers={"x-should-retry": "false"})) == mong
        assert qd(loi_http(status, headers={"x-should-retry": "true"})) == "thu_lai"
    assert qd(loi_http(408)) == "thu_lai" and qd(loi_http(422)) == "sua_request"


def test_bai1_error_code_va_body_la():
    mod = nap("bai1_quyet_dinh")

    def body(ma):
        return {"type": "error", "error": {"type": "api_error", "message": "m", "details": {"error_code": ma}}}
    assert mod.quyet_dinh(loi_http(503, body("authorization_check_inconclusive"))) == "cho_nguoi"
    assert mod.quyet_dinh(loi_http(503, body("authorization_check_unavailable"))) == "thu_lai"
    assert mod.ma_loi(loi_http(503, body("x"))) == "x"
    assert mod.quyet_dinh(loi_http(502, "<html>Bad gateway</html>")) == "thu_lai"
    for la in (None, "chuỗi", {}, {"error": None}, {"error": "x"}, {"error": {"details": None}}, body(5)):
        e = loi_http(500)
        e.body = la
        assert mod.ma_loi(e) is None and TL.ma_loi(e) is None
    assert mod.ma_loi(ValueError()) is None


def test_bai1_loi_giua_stream():
    qd = nap("bai1_quyet_dinh").quyet_dinh
    e, _ = loi_giua_stream()
    assert qd(e) == "thu_lai" and qd(e, 3) == "bo"
    e.type = "loai_moi"
    assert qd(e) == "bo"
