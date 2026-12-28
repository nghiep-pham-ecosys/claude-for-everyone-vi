# Nguồn · Module 14

Kiểm ngày **28/12/2026**. Nội dung bài viết bằng lời của repo; dữ liệu mẫu tự viết. Khoá học không chính thức, không thuộc Anthropic.

| Chủ đề | Nguồn | Kiểm ngày | Dùng cho |
|---|---|---|---|
| Nghĩa của 400, 401, 402, 403, 404, 413, 429, 500, 504, 529; giới hạn byte; `request-id` | [Errors](https://platform.claude.com/docs/en/api/errors) | 28/12/2026 | Bài 1, script 01, bài tập 1 |
| `error_code` của 429, mã lạ xử lý theo mã HTTP; retry của SDK, `x-should-retry`, `retry-after`, backoff 0,5–8 giây; lỗi giữa stream | [Handle errors](https://platform.claude.com/docs/en/api/handle-errors), [Create a Message](https://platform.claude.com/docs/en/api/messages/create) | 28/12/2026 | Bài 1, 2, bài tập 1 |
| Trần chi tiêu tự đặt trả 400; trần theo bậc trả 429 không có `retry-after`; RPM, ITPM, OTPM, header, cache không tính vào ITPM; tăng tải; đường bấm Spend limits | [Rate limits](https://platform.claude.com/docs/en/api/rate-limits) | 28/12/2026 | Bài 1, 2, 3 |
| `refusal`: HTTP 200, `stop_details`, bỏ output dở, không chạy tool; khi nào bị tính tiền | [Refusals and fallback](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback) và trang con về giá | 28/12/2026 | Bài 1, 3 |
| Các `stop_reason` | [Handling stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) | 28/12/2026 | Bài 1 |
| Timeout mặc định 10 phút, `max_retries` mặc định 2, `ANTHROPIC_LOG` | [Python SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python) | 28/12/2026 | Bài 2, 4 |
| Middleware chạy ở mỗi lần thử | [Middleware](https://platform.claude.com/docs/en/cli-sdks-libraries/middleware) | 28/12/2026 | Script 02, 04 |
| Trần của workspace, email báo, batch có thể vượt trần | [Workspaces](https://platform.claude.com/docs/en/manage-claude/workspaces) | 28/12/2026 | Bài 3 |
| Batch: hạn 24 giờ, đa số xong trong 1 giờ, nửa giá, loại nào không tính tiền, kết quả giữ 29 ngày từ lúc tạo | [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing) | 28/12/2026 | Bài 3, script 03 |
| `count_tokens` là ước tính | [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) | 28/12/2026 | Script 03 |
| Trace mặc định chỉ có metadata; chế độ `content` có prompt và câu trả lời | [OpenTelemetry trong SDK](https://platform.claude.com/docs/en/manage-claude/opentelemetry/sdk) | 28/12/2026 | Bài 4 |
| Loại khoá, ngày hết hạn, Disable và Delete, các bước đổi khoá | [API keys](https://platform.claude.com/docs/en/manage-claude/api-keys) | 28/12/2026 | Bài 5 |
| Khoá lộ trên repo GitHub công khai bị tự động tắt | [API key best practices](https://support.claude.com/en/articles/9767949-api-key-best-practices-keeping-your-keys-safe-and-secure) | 28/12/2026 | Bài 5 |
| Token ngắn hạn, mặc định 3.600 giây; `ANTHROPIC_API_KEY` được ưu tiên hơn | [Workload Identity Federation](https://platform.claude.com/docs/en/manage-claude/workload-identity-federation) | 28/12/2026 | Bài 5 |
| Nội dung lạ trong `tool_result`, ghi nguồn, mã hoá JSON, ít quyền, sàng lọc, coi `refusal` là đáng ngờ, tự thử tấn công | [Mitigate jailbreaks and prompt injections](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) | 28/12/2026 | Bài 6, script 06, bài tập 4 |

## Kiểm bằng cách chạy SDK 1.17.0

Các điều sau có test trong [`tests/test_module14.py`](tests/test_module14.py), chạy SDK thật trên máy chủ giả. Repo ghim `anthropic>=1.17,<2`; docs viết cho bản 2.x.

- Số request của từng kịch bản ở bài 2, và `retry-after: 3600` làm SDK chờ 3600 giây.
- Tên lớp lỗi: 402, 413, 503, 504, 529. Chưa có `e.error_code`.
- Lỗi giữa stream: một request, `status_code` 200.

## Phần của khoá học, không phải của docs

- Bốn nhãn quyết định, hạn chót 30 giây, ngưỡng "còn dưới 10%", dự phòng 10% cho input, nhắc đổi khoá trước 14 ngày.
- Giữ nguyên khoản đã giữ khi hết giờ hoặc mất kết nối. Đây là lựa chọn thận trọng: docs không nói lời gọi đó có bị tính tiền không.
- Trả chỗ khi API trả mã lỗi. Docs chỉ nói rõ "lỗi không tính tiền" cho batch; với lời gọi thường đây là suy luận.
- Thiết kế sổ SQLite, các trường log, câu hỏi sàng lọc và bộ thử tấn công.

## Điều chưa kiểm

- Chưa gọi API thật. Chưa bấm thử trong Console.
- Chưa đo lớp sàng lọc hay câu `system` của bài 6 trên model thật.
- Sổ ngân sách mới thử trên ổ cục bộ của Linux, không thử trên ổ mạng hay Windows.

## Chi phí ước tính

Mock mode: $0. Chạy thật chỉ có một lời gọi ở script 03, một ở script 04, và năm ghi chú ở phần 2 của script 06. Tính xấu nhất khoảng 42 lời gọi, mỗi lời gọi đủ 1.024 token output và khoảng 1.000 token input, theo giá Haiku 5.5 trong `config/models.yaml`: dưới $0,03. Chưa đo bằng lần chạy thật.
