# Nhật ký thay đổi

Mọi thay đổi đáng kể của repo ghi ở đây. Định dạng theo [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), số phiên bản theo [Semantic Versioning](https://semver.org/lang/vi/). Phiên bản trùng với `version` trong `pyproject.toml`.

## [Chưa phát hành]

### Thêm

- Module 12 Agent Skills: 5 bài, skill mẫu `phieu-lay-mau`, bộ kiểm `SKILL.md`, script rà skill lạ, 3 bài tập và quiz.
- Module 11 (Claude Code): 5 bài, 3 bài tập, quiz 10 câu và dự án mẫu `du_an_mau/` có `CLAUDE.md`, luật quyền, hook, `.mcp.json`. Không script nào gọi Claude.
- Module 13 · Evals: bộ 12 câu thử, chấm bằng code và bằng Claude, kiểm người chấm, so sánh hai prompt, chi phí một lần chạy.
- Module 14 (Production): 6 bài, 4 bài tập, quiz 10 câu. Phân loại lỗi, retry của SDK trên máy chủ giả, sổ ngân sách theo ngày, log không chứa nội dung, khoá API, nội dung không đáng tin.
- Module 15 · Claude cho nghiên cứu: bảng bằng chứng có trích dẫn, tra kho riêng, tìm web, kiểm nguồn bằng code, trợ lý có trần lượt và trần chi phí.
- `claude-opus-5-6` và `claude-sonnet-5-6` (ra mắt 21/12/2026) trong `config/models.yaml`, kèm giới hạn schema strict riêng: 256 tool strict, từ khoá ngoài JSON Schema trả 400.
- `check_models.py` báo lỗi khi `default_model` không active.
- Mock có kịch bản, chuẩn bị cho module 13–15: `MockAnthropic(tra_loi=[...])` (câu trả lời viết sẵn, refusal), `web=[...]` (tìm web, trích dẫn URL, `pause_turn`). Hết kịch bản thì `MockScriptError`.
- `MockAnthropic(errors=[...])` nhận thêm mã 401, 402, 403, 409, 413, 504, `"timeout"`, `"connection"` và dict có `error_code`, `retry_after`.
- `check_request` kiểm khai báo tool tìm web và lời gọi server tool đang chờ. Lượt assistant cuối là phản hồi `pause_turn` gửi lại thì không còn bị coi là prefill.
- `claude_vi` chặn thêm `maxItems`, `uniqueItems`, `oneOf`, `not` và schema đệ quy qua `$defs` (API trả 400).
- `estimate_cost_usd` cộng phí tìm web (`web_search_price_per_1000` trong `config/models.yaml`).

### Thay đổi

- Module 01, 02, 03, 05, 08 (cả bản tiếng Anh) và 13 khớp lại với docs ngày 28/12/2026: `minLength`/`maxLength` được API nhận nhưng không ép; `error_code` của 429 và `x-should-retry`; `schema_enforcement_failed`; tìm web kèm `output_config.format` không có trích dẫn.
- `claude_vi` không còn chặn `minLength`/`maxLength` mà phát cảnh báo `SchemaWarning`. JSON của mock theo thứ tự `properties` của schema.
- `chay_that.py`: hạn của một script tăng từ 600 lên 1.800 giây.
- `count_tokens` của mock trả 400 khi request có server tool, như docs Token counting.
- Đề cương module 11–15 đã được duyệt (28/12/2026).
- Sonnet 4.5 ghi `retired` (30/11/2026). Model `deprecated` tới ngày `retire_on` thì `claude_vi` và `check_models.py` coi là retired. Mock Agent SDK cũng từ chối model đã retired.
- Mock Agent SDK: alias `opus` và `sonnet` trỏ tới Opus 5.6 và Sonnet 5.6.
- `NOTICE.md`: ghi lại giấy phép `anthropics/skills` theo từng phần và giấy phép Apache 2.0 của SDK từ bản 2.0.0.
- Bài đọc module 01–08 (cả bản tiếng Anh) nhắc luật của Opus 5.6 và Sonnet 5.6. Model mặc định vẫn là Haiku 5.5.

## [0.1.0] - 2026-11-25

Bản đầu tiên công khai. Mọi script, bài tập và test chạy ở **mock mode** (`CLAUDE_MOCK=1`). Chưa có gì được chạy với API thật.

### Nội dung khoá học

- 11 module, từ cơ bản tới nâng cao: 00 Cài đặt, 01 Messages API, 02 Prompt engineering, 03 Tool use, 04 RAG, 05 Structured outputs, PDF và Citations, 06 Chi phí, 07 Thinking, 08 Agents và workflows, 09 Agent SDK, 10 MCP.
- Mỗi module có bài đọc, script chạy được ở mock mode, bài tập kèm lời giải và test chấm tự động, quiz, và `references.md` ghi link docs chính thức cùng ngày kiểm.
- Capstone c2: trích xuất dữ liệu thí nghiệm từ PDF ra JSON có schema, kèm trích dẫn trang gốc. PDF mẫu do repo tự sinh, số liệu bịa.
- Trang khoá học trên GitHub Pages, mỗi module một trang, dựng từ README của module. Video của từng module đang được sản xuất.

### Công cụ

- Wrapper `claude_vi`: chặn trước các request sẽ lỗi 400 trên model 5.x; mock mode trả response đã validate bằng kiểu dữ liệu của SDK `anthropic`, có streaming, giả lập lỗi 429/529/500/400, tool use, thinking, citations, structured outputs và Agent SDK.
- `config/models.yaml` là nơi duy nhất khai báo model ID và luật từng model.
- Checker cho CI: `check_models.py` (model ID hợp lệ) và `check_legacy_params.py` (chặn pattern đã hỏng trên model 5.x).
- `model_sync.py` đối chiếu `config/models.yaml` với Models API; `chay_that.py` chạy các script với API thật khi có key. Cả hai chưa chạy thật.
- 441 test xanh ở mock mode (`CLAUDE_MOCK=1 uv run pytest -q`, 25/11/2026).

### Cộng đồng và CI

- Repo công khai từ 25/11/2026.
- `CONTRIBUTING.md` có quy trình review: fork hoặc nhánh, tên PR, 4 lệnh chạy trên máy, chỉ mock mode, ai review và merge, giấy phép của phần đóng góp.
- Form issue (báo lỗi, đề xuất nội dung, việc) và template PR bằng tiếng Việt. Hỏi đáp ở Discussions.
- Module 11-15 (Claude Code, Agent Skills, Evals, Production, Research) mở cho cộng đồng; mỗi module có một issue `good first issue` cho bước đề cương.
- CI: job `test` (mock mode, mọi script bài học, capstone), `gitleaks` quét toàn bộ lịch sử, `ci-result` và `pr-title` là hai check bắt buộc trước khi merge. Action được ghim theo commit SHA. Hook pre-push chạy gitleaks.

### Giới hạn đã biết

- Mock có thể lệch API thật. Hai giả định về Haiku 5.5 (`forced_tool_choice_allowed`, `thinking_disabled_allowed`) chờ một request thật để xác nhận.
- Sonnet 4.5 retire sau 30/11/2026; `config/models.yaml` sẽ đổi trạng thái của model này ở bản sau.

[Chưa phát hành]: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/releases/tag/v0.1.0
