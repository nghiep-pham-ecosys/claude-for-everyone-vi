"""Kịch bản của mock: tra_loi, errors, web (dùng cho module 13, 14, 15).

Hình dạng response đối chiếu với platform.claude.com/docs ngày 2026-12-28; link ở shared/py/claude_vi/mock.py.
"""
import json

import anthropic
import httpx2
import pytest
from claude_vi import (
    ClaudeVi,
    MockScriptError,
    ModelRuleError,
    Settings,
    check_request,
    estimate_cost_usd,
    load_models,
    text_of,
)
from claude_vi.kich_ban import ERROR_TYPES, hop_mien
from claude_vi.mock import MockAnthropic, request_key

HAIKU = "claude-haiku-5-5"
CAU = [{"role": "user", "content": "Bao lâu thay nắp cảm biến?"}]
WEB = {"type": "web_search_20250305", "name": "web_search", "max_uses": 5}
TOOL = {"name": "tra_kho", "description": "Tra kho", "input_schema": {
    "type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}}
DIEM = {"type": "object", "properties": {"diem": {"type": "string", "enum": ["dat", "khong_dat", "khong_ro"]}},
        "required": ["diem"], "additionalProperties": False}
FORMAT = {"format": {"type": "json_schema", "schema": DIEM}}
KQ1 = {"url": "https://docs.example.org/nap", "title": "Bảo dưỡng", "text": "Thay nắp sau 12 tháng. " * 10,
       "page_age": "April 30, 2025"}
KQ2 = {"url": "https://ban-hang.example.com/nap", "title": "Quảng cáo", "text": "Nắp dùng mãi mãi."}


def client(**kw):
    return ClaudeVi(settings=Settings(model=HAIKU, max_tokens=512, mock=True, record=False), client=MockAnthropic(**kw))


def types(msg):
    return [b.type for b in msg.content]


# ---------- tra_loi ----------

def test_scripted_answers_in_order_then_clear_error():
    c = client(tra_loi=["30 cm", "0,3 m"])
    first = c.ask("a")
    assert types(first) == ["thinking", "text"] and first.stop_reason == "end_turn"
    assert [text_of(first), text_of(c.ask("b"))] == ["30 cm", "0,3 m"]
    with pytest.raises(MockScriptError, match=r"tra_loi=\[...\] đã hết: có 2 phần tử, request thứ 3"):
        c.ask("c")
    with pytest.raises(MockScriptError, match="đã hết"):          # vẫn báo, không quay về câu mặc định
        c.ask("c")


def test_empty_script_is_exhausted_not_absent():
    with pytest.raises(MockScriptError, match="có 0 phần tử"):
        client(tra_loi=[]).ask("a")


def test_script_error_is_not_swallowed_by_api_error_handling():
    assert not issubclass(MockScriptError, (anthropic.AnthropicError, ValueError))
    c = client(tra_loi=["một"])
    b = c.batch_create([{"custom_id": f"c{i}", "params": {"messages": CAU}} for i in range(2)])
    c.batch_retrieve(b.id)
    with pytest.raises(MockScriptError, match="đã hết"):          # không biến thành kết quả "errored"
        c.batch_retrieve(b.id)


def test_request_rules_run_before_the_script():
    mock = MockAnthropic(tra_loi=["còn nguyên"], web=[[KQ1]])
    for sai in ({"temperature": 0}, {"tools": [{**WEB, "allowed_domains": ["a.com"], "blocked_domains": ["b.com"]}]}):
        with pytest.raises(ModelRuleError):
            mock.messages.create(model=HAIKU, max_tokens=100, messages=CAU, **sai)
    assert text_of(mock.messages.create(model=HAIKU, max_tokens=100, messages=CAU)) == "còn nguyên"


def test_script_wins_over_fixture(tmp_path):
    params = {"model": HAIKU, "messages": CAU}
    (tmp_path / f"{request_key(params)}.json").write_text("{}")
    assert text_of(client(record_dir=tmp_path, tra_loi=["kịch bản"]).create(**params)) == "kịch bản"


def test_scripted_json_must_match_the_schema():
    c = client(tra_loi=['{"diem": "khong_ro"}'])
    assert json.loads(text_of(c.create(messages=CAU, output_config=FORMAT))) == {"diem": "khong_ro"}
    for sai, needle in [("đạt", "không phải JSON"), ('{"diem": "tot"}', "enum"), ("{}", "thiếu 'diem'"),
                        ('{"diem": "dat", "x": 1}', "thừa 'x'"), ("[]", "cần kiểu object")]:
        with pytest.raises(MockScriptError, match=needle):
            client(tra_loi=[sai]).create(messages=CAU, output_config=FORMAT)


def test_scripted_json_checks_nested_schema():
    schema = {"type": "object", "additionalProperties": False, "required": ["y"], "properties": {
        "y": {"type": "array", "items": {"$ref": "#/$defs/y"}}}, "$defs": {"y": {
            "type": "object", "additionalProperties": False, "required": ["n"],
            "properties": {"n": {"anyOf": [{"type": "integer"}, {"type": "null"}]}}}}}
    fmt = {"format": {"type": "json_schema", "schema": schema}}
    client(tra_loi=['{"y": [{"n": 1}, {"n": null}]}']).create(messages=CAU, output_config=fmt)
    with pytest.raises(MockScriptError, match=r"\$.y\[0\].n"):
        client(tra_loi=['{"y": [{"n": true}]}']).create(messages=CAU, output_config=fmt)


def test_scripted_answer_costs_tokens_and_respects_max_tokens():
    dai = "chữ " * 100
    c = client(tra_loi=[dai, "ngắn", dai])
    day_du, ngan, cat = c.ask("x"), c.ask("x"), c.ask("x", max_tokens=20)
    assert day_du.usage.output_tokens > ngan.usage.output_tokens
    assert cat.stop_reason == "max_tokens" and cat.usage.output_tokens == 20
    assert dai.startswith(text_of(cat)) and len(text_of(cat)) < len(dai)


def test_none_keeps_the_default_answer():
    doc = {"type": "document", "source": {"type": "text", "media_type": "text/plain",
                                          "data": "Đo ngày 1 được 7,5 mg."}, "citations": {"enabled": True}}
    c = client(tra_loi=[None, "Tổng hợp."])
    trich = c.create(messages=[{"role": "user", "content": [doc, {"type": "text", "text": "Tóm tắt"}]}])
    assert any(b.type == "text" and b.citations for b in trich.content)
    assert text_of(c.ask("Tổng hợp giúp")) == "Tổng hợp."


def test_tool_turns_do_not_consume_answers():
    c = client(tra_loi=["Xong."], multi_step=True)
    first = c.create(messages=CAU, tools=[TOOL])
    assert first.stop_reason == "tool_use"
    msgs = [*CAU, {"role": "assistant", "content": first.content}, {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": first.content[-1].id, "content": "không tìm thấy"}]}]
    assert text_of(c.create(messages=msgs, tools=[TOOL])) == "Xong."


# ---------- refusal ----------

def test_refusal_before_output():
    msg = client(tra_loi=[{"refusal": "cyber"}]).ask("x")
    assert (msg.stop_reason, msg.content, msg.usage.output_tokens) == ("refusal", [], 0)
    assert msg.stop_details.type == "refusal" and msg.stop_details.category == "cyber"
    assert msg.stop_details.explanation.startswith("[MOCK]") and msg.usage.input_tokens > 0


def test_refusal_partway_null_category_and_schema():
    c = client(tra_loi=[{"refusal": None, "text": '{"di'}, {"refusal": "bio", "explanation": None}, "tiếp"])
    msg = c.create(messages=CAU, output_config=FORMAT)            # từ chối thì output có thể lệch schema
    assert text_of(msg) == '{"di' and msg.stop_reason == "refusal" and msg.usage.output_tokens > 0
    assert msg.stop_details.category is None and msg.stop_details.explanation is None
    assert c.create(messages=CAU, tools=[TOOL]).stop_details.explanation is None   # cả ở lượt sẽ gọi tool
    assert c.ask("x").stop_details is None                        # docs: null với mọi stop_reason khác


def test_refusal_in_stream_and_batch():
    c = client(tra_loi=[{"refusal": "bio", "text": "Một phần"}, {"refusal": "bio"}])
    with c.stream(messages=CAU) as s:
        events = list(s)
    assert events[0].message.stop_details is None
    delta = next(e for e in events if e.type == "message_delta").delta
    assert delta.stop_reason == "refusal" and delta.stop_details.category == "bio"
    b = c.batch_create([{"custom_id": "a", "params": {"messages": CAU}}])
    c.batch_retrieve(b.id), c.batch_retrieve(b.id)
    result = next(iter(c.batch_results(b.id))).result
    assert result.type == "succeeded" and result.message.stop_reason == "refusal"


@pytest.mark.parametrize("kw,needle", [
    ({"tra_loi": "một chuỗi"}, "phải là danh sách"),
    ({"tra_loi": [{"diem": "dat"}]}, "json.dumps"),
    ({"tra_loi": [{"refusal": "la"}]}, "nhóm refusal"),
    ({"tra_loi": [{"refusal": None, "explanation": "x"}]}, "không gửi explanation"),
    ({"errors": [418]}, "không có lỗi 418"),
    ({"errors": ["time out"]}, "không có lỗi"),
    ({"errors": [{"status": 429, "code": "x"}]}, "không hiểu khoá code"),
    ({"errors": [{"status": 429, "error_code": "enforced_spend_limit_reached", "retry_after": 5}]}, "không có retry-after"),
    ({"web": ["khong_co_ma_nay"]}, "mã lỗi tìm web"),
    ({"web": [[{"url": "https://example.org"}]]}, '"title"'),
    ({"web": [{"tim": [], "tam_dung": True}]}, "ít nhất một lần tìm"),
    ({"web": [{"tim": [[]], "tam_dung": "sau"}]}, "tam_dung"),
])
def test_bad_scripts_fail_when_the_client_is_created(kw, needle):
    with pytest.raises(MockScriptError, match=needle):
        MockAnthropic(**kw)


# ---------- errors ----------

def _loi(e):
    with pytest.raises(anthropic.APIError) as info:
        client(errors=[e]).ask("x")
    return info.value


@pytest.mark.parametrize("status", ERROR_TYPES)
def test_error_equals_the_one_the_sdk_raises(status):
    """SDK thật, transport giả (không ra mạng), nhận đúng body và header của mock: cùng lớp exception, cùng trường."""
    gia = _loi(status)

    def tra(_request):
        return httpx2.Response(status, json=gia.body, headers=dict(gia.response.headers))

    sdk = anthropic.Anthropic(api_key="khong-phai-khoa", max_retries=0,
                              http_client=httpx2.Client(transport=httpx2.MockTransport(tra)))
    with pytest.raises(anthropic.APIStatusError) as info:
        sdk.messages.create(model=HAIKU, max_tokens=10, messages=CAU)
    that = info.value
    assert type(gia) is type(that) and str(gia) == str(that)
    assert (gia.status_code, gia.type, gia.request_id) == (that.status_code, that.type, that.request_id)
    assert gia.type == ERROR_TYPES[status]


def test_error_dict_code_and_retry_after():
    tran = _loi({"status": 429, "error_code": "enforced_spend_limit_reached"})
    assert isinstance(tran, anthropic.RateLimitError) and "retry-after" not in tran.response.headers
    assert tran.body["error"]["details"] == {"error_code": "enforced_spend_limit_reached"}
    assert _loi(429).response.headers["retry-after"] == "1" and "details" not in _loi(429).body["error"]
    assert _loi({"status": 429, "retry_after": 30}).response.headers["retry-after"] == "30"
    assert "retry-after" not in _loi({"status": 429, "retry_after": None}).response.headers
    assert _loi({"status": 529, "retry_after": 2, "message": "bận"}).body["error"]["message"] == "bận"


def test_errors_without_a_response():
    het_gio, mat_mang = _loi("timeout"), _loi("connection")
    assert isinstance(het_gio, anthropic.APITimeoutError)
    assert isinstance(mat_mang, anthropic.APIConnectionError) and not isinstance(mat_mang, anthropic.APITimeoutError)
    assert not hasattr(mat_mang, "status_code")


def test_error_does_not_consume_the_answer():
    c = client(errors=[529], tra_loi=["sau khi thử lại"])
    with pytest.raises(anthropic.OverloadedError):
        c.ask("x")
    assert text_of(c.ask("x")) == "sau khi thử lại"


# ---------- web ----------

def test_web_search_response_has_the_documented_shape():
    msg = client(web=[{"tim": [{"query": "chu kỳ thay nắp", "ket_qua": [KQ1, KQ2]}]}]).create(messages=CAU, tools=[WEB])
    assert types(msg) == ["thinking", "server_tool_use", "web_search_tool_result", "text", "text", "text"]
    _, goi, kq, _, trich, _ = [b.model_dump(exclude_none=True) for b in msg.content]
    # Tên trường chép từ ví dụ JSON trong docs Web search tool, mục "Response" (kiểm 2026-12-28)
    assert set(goi) == {"type", "id", "name", "input"} and goi["input"] == {"query": "chu kỳ thay nắp"}
    assert goi["id"].startswith("srvtoolu_") and kq["tool_use_id"] == goi["id"]
    assert set(kq["content"][0]) == {"type", "url", "title", "encrypted_content", "page_age"}
    assert set(trich["citations"][0]) == {"type", "url", "title", "encrypted_index", "cited_text"}
    assert trich["citations"][0]["type"] == "web_search_result_location"
    assert len(trich["citations"][0]["cited_text"]) == 150 and "text" not in kq["content"][0]
    assert msg.usage.server_tool_use.web_search_requests == 1 and msg.stop_reason == "end_turn"


def test_web_error_and_empty_result_differ():
    c = client(web=["unavailable", []])
    loi, rong = c.create(messages=CAU, tools=[WEB]), c.create(messages=CAU, tools=[WEB])
    assert loi.content[2].content.type == "web_search_tool_result_error"
    assert loi.content[2].content.error_code == "unavailable" and "unavailable" in text_of(loi)
    assert rong.content[2].content == [] and "không có kết quả" in text_of(rong)
    assert loi.usage.server_tool_use is None and rong.usage.server_tool_use.web_search_requests == 1


def test_web_script_runs_out_loudly_and_is_ignored_without_the_tool():
    c = client(web=[[KQ1]])
    assert types(c.ask("không có tool")) == ["thinking", "text"]
    c.create(messages=CAU, tools=[WEB])
    with pytest.raises(MockScriptError, match=r"web=\[...\] đã hết"):
        c.create(messages=CAU, tools=[WEB])


def test_web_uses_the_scripted_answer_and_format():
    c = client(web=[[KQ1], [KQ1], {"tim": []}], tra_loi=["Thay sau 12 tháng.", '{"diem": "dat"}', "Không cần tìm."])
    a = c.create(messages=CAU, tools=[WEB])
    assert text_of(a).startswith("Thay sau 12 tháng.") and a.content[-1].citations
    b = c.create(messages=CAU, tools=[WEB], output_config=FORMAT)     # docs: chạy được, JSON không có trích dẫn
    assert json.loads(text_of(b)) == {"diem": "dat"} and b.content[-1].citations is None
    assert types(c.create(messages=CAU, tools=[WEB])) == ["thinking", "text"]


def test_max_uses_counts_failed_searches_and_paused_requests():
    c = client(web=[{"tim": ["unavailable", [KQ1]], "tam_dung": True}, [KQ2]])
    tools = [{**WEB, "max_uses": 2}]
    dung = c.create(messages=CAU, tools=tools)
    msg = c.create(messages=[*CAU, {"role": "assistant", "content": dung.content}], tools=tools)
    assert next(b for b in msg.content if b.type == "web_search_tool_result").content.error_code == "max_uses_exceeded"


def test_domain_filters():
    for loc, con in [({"allowed_domains": ["example.org"]}, [KQ1["url"]]),
                     ({"blocked_domains": ["example.org"]}, [KQ2["url"]])]:
        msg = client(web=[[KQ1, KQ2]]).create(messages=CAU, tools=[{**WEB, **loc}])
        assert [r.url for r in msg.content[2].content] == con
    assert hop_mien("https://docs.example.com/a", "example.com")
    assert not hop_mien("https://example.com", "docs.example.com")
    assert not hop_mien("https://example.com.gia.net/", "example.com")
    assert not hop_mien("https://giaexample.com", "example.com")
    assert hop_mien("https://example.com/blog/post-1", "example.com/blog")
    assert hop_mien("https://example.com/x/articles", "example.com/*/articles")
    assert not hop_mien("https://example.com/tin", "example.com/blog")


@pytest.mark.parametrize("tool,needle", [
    ({"allowed_domains": ["a.com"], "blocked_domains": ["b.com"]}, "HOẶC"),
    ({"allowed_domains": ["https://a.com"]}, "tên miền"),
    ({"blocked_domains": ["*.a.com"]}, "tên miền"),
    ({"name": "tim"}, "name"),
    ({"user_location": {"type": "approximate"}}, "user_location"),
])
def test_web_tool_rules(tool, needle):
    with pytest.raises(ModelRuleError, match=needle):
        check_request({"model": HAIKU, "messages": CAU, "tools": [{**WEB, **tool}]})
    check_request({"model": HAIKU, "messages": CAU, "tools": [{**WEB, "allowed_domains": ["a.com/*"]}]})


def test_dynamic_filtering_is_not_faked():
    moi = {"type": "web_search_20260318", "name": "web_search"}
    with pytest.raises(NotImplementedError, match="lọc động"):
        client(web=[[KQ1]]).create(messages=CAU, tools=[moi])
    assert client(web=[[KQ1]]).create(messages=CAU, tools=[{**moi, "allowed_callers": ["direct"]}]).content


def test_encrypted_content_must_come_back_unchanged():
    c = client(web=[[KQ1, KQ2], {"tim": []}], tra_loi=["Xong.", "Tiếp."])
    first = c.create(messages=CAU, tools=[WEB])
    content = [b.model_dump(exclude_none=True) for b in first.content]

    def gui(blocks):
        return c.create(tools=[WEB], messages=[*CAU, {"role": "assistant", "content": blocks},
                                               {"role": "user", "content": "Rồi sao?"}])

    for sua in (lambda r: r[0].update(encrypted_content="khác"), lambda r: r.pop()):
        hong = json.loads(json.dumps(content))
        sua(hong[2]["content"])
        with pytest.raises(anthropic.BadRequestError, match="encrypted_content"):
            gui(hong)
    thieu = json.loads(json.dumps(content))
    del thieu[2]["content"][0]["encrypted_content"]
    with pytest.raises(ModelRuleError, match="thiếu encrypted_content"):
        gui(thieu)
    assert text_of(gui(content)) == "Tiếp."


def test_count_tokens_rejects_server_tools():
    with pytest.raises(anthropic.BadRequestError, match="server tool"):
        client().count_tokens(messages=CAU, tools=[WEB])


def test_web_stream_events():
    with client(web=[[KQ1]]).stream(messages=CAU, tools=[WEB]) as s:
        events = list(s)
    starts = {e.index: e.content_block for e in events if e.type == "content_block_start"}
    assert starts[1].type == "server_tool_use" and starts[1].input == {}
    assert starts[2].type == "web_search_tool_result" and starts[2].content[0].url == KQ1["url"]
    assert [e.delta.type for e in events if e.type == "content_block_delta" and e.index in (1, 2)] == ["input_json_delta"]
    assert any(e.type == "content_block_delta" and e.delta.type == "citations_delta" for e in events)
    assert next(e for e in events if e.type == "message_delta").usage.server_tool_use.web_search_requests == 1


def test_web_after_your_own_tool():
    c = client(web=[[KQ1]], multi_step=True)
    tools = [TOOL, WEB]
    first = c.create(messages=CAU, tools=tools)
    assert first.stop_reason == "tool_use"
    msgs = [*CAU, {"role": "assistant", "content": first.content}, {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": first.content[-1].id, "content": "không tìm thấy"}]}]
    assert "web_search_tool_result" in types(c.create(messages=msgs, tools=tools))


# ---------- pause_turn ----------

def _tam_dung(kieu, **kw):
    c = client(web=[{"tim": [[KQ1]], "tam_dung": kieu}, {"tim": []}, {"tim": []}], **kw)
    msg = c.create(messages=CAU, tools=[WEB])
    assert msg.stop_reason == "pause_turn" and "text" not in types(msg)
    return c, msg, [*CAU, {"role": "assistant", "content": msg.content}]


def test_pause_turn_after_a_search():
    c, msg, msgs = _tam_dung(True, tra_loi=["Thay sau 12 tháng."])       # lượt tạm dừng không lấy tra_loi
    assert types(msg)[-1] == "web_search_tool_result"
    xong = c.create(messages=msgs, tools=[WEB])
    assert xong.stop_reason == "end_turn" and text_of(xong).startswith("Thay sau 12 tháng.")
    assert xong.content[-1].citations[0].url == KQ1["url"] and xong.usage.server_tool_use is None
    c2 = client(web=[{"tim": [[KQ1]], "tam_dung": True}, [KQ1], [KQ2]])  # hỏi lại câu cũ sau khi đã xong: hợp lệ
    m = c2.create(messages=CAU, tools=[WEB])
    c2.create(messages=[*CAU, {"role": "assistant", "content": m.content}], tools=[WEB])
    assert c2.create(messages=CAU, tools=[WEB]).stop_reason == "end_turn"


def test_pause_turn_with_a_waiting_search():
    c, msg, msgs = _tam_dung("cho")
    assert types(msg)[-1] == "server_tool_use" and msg.usage.server_tool_use is None
    xong = c.create(messages=msgs, tools=[WEB])
    assert xong.content[0].type == "web_search_tool_result" and xong.content[0].tool_use_id == msg.content[-1].id
    assert xong.usage.server_tool_use.web_search_requests == 1
    # Cả hai response nằm trong lịch sử thì hội thoại đi tiếp được
    c.create(tools=[WEB], messages=[*msgs, {"role": "assistant", "content": xong.content},
                                    {"role": "user", "content": "Cảm ơn"}])


def test_waiting_search_errors_match_the_docs():
    c, _, msgs = _tam_dung("cho")
    with pytest.raises(ModelRuleError, match="but no `web_search` tool was provided"):
        c.create(messages=msgs)
    with pytest.raises(ModelRuleError, match="without a corresponding `web_search_tool_result` block"):
        c.create(messages=[*msgs, {"role": "user", "content": "tiếp đi"}], tools=[WEB])


def test_paused_response_must_be_sent_back_whole():
    c, msg, msgs = _tam_dung(True)
    with pytest.raises(anthropic.BadRequestError, match="nguyên vẹn"):
        c.create(messages=[*CAU, {"role": "assistant", "content": [b for b in msg.content if b.type != "thinking"]}],
                 tools=[WEB])
    with pytest.raises(anthropic.BadRequestError, match="cùng tools"):
        c.create(messages=msgs, tools=[{**WEB, "max_uses": 9}])
    with pytest.raises(MockScriptError, match="không gửi lại nó"):
        c.create(messages=CAU, tools=[WEB])
    dumped = [b.model_dump() for b in msg.content]                        # dict có trường None vẫn là nguyên vẹn
    assert c.create(messages=[*CAU, {"role": "assistant", "content": dumped}], tools=[WEB]).stop_reason == "end_turn"


def test_every_paused_response_is_kept_in_order():
    dung = {"tim": [[KQ1]], "tam_dung": True}
    c = client(web=[dung, dung, {"tim": []}])
    a = c.create(messages=CAU, tools=[WEB])
    m1 = [*CAU, {"role": "assistant", "content": a.content}]
    b = c.create(messages=m1, tools=[WEB])
    assert b.stop_reason == "pause_turn"
    with pytest.raises(anthropic.BadRequestError, match="đúng thứ tự"):
        c.create(messages=[*CAU, {"role": "assistant", "content": b.content}], tools=[WEB])
    assert c.create(messages=[*m1, {"role": "assistant", "content": b.content}], tools=[WEB]).stop_reason == "end_turn"


def test_text_prefill_is_still_rejected():
    c = client(web=[[KQ1]])
    msg = c.create(messages=CAU, tools=[WEB])                             # response đã xong, kết thúc bằng text
    with pytest.raises(ModelRuleError, match="Prefill"):
        c.create(messages=[*CAU, {"role": "assistant", "content": msg.content}], tools=[WEB])


# ---------- chi phí ----------

def test_cost_includes_web_searches():
    msg = client(web=[{"tim": [[KQ1], [], "unavailable"]}]).create(messages=CAU, tools=[WEB])
    gia = load_models()["models"][HAIKU]["price_per_mtok"]
    token = (msg.usage.input_tokens * gia["input"] + msg.usage.output_tokens * gia["output"]) / 1e6
    assert msg.usage.server_tool_use.web_search_requests == 2              # lượt lỗi không tính tiền
    assert estimate_cost_usd(msg) == pytest.approx(token + 2 * 10 / 1000)
    assert estimate_cost_usd(msg, batch=True) == pytest.approx(token / 2 + 2 * 10 / 1000)   # phí tìm không giảm


def test_search_results_count_as_input_tokens():
    c = client(web=[[KQ1], []])
    co, khong = c.create(messages=CAU, tools=[WEB]), c.create(messages=CAU, tools=[WEB])
    assert co.usage.input_tokens > khong.usage.input_tokens
