# Nguồn · Module 11

Kiểm ngày **28/12/2026**. Claude Code đổi nhanh: số phiên bản trong bài lấy từ các trang này vào ngày đó. Nội dung bài viết bằng lời của repo; dữ liệu mẫu tự viết. Khoá học không chính thức, không thuộc Anthropic.

| Chủ đề | Nguồn | Kiểm ngày | Dùng cho |
|---|---|---|---|
| Ngữ cảnh chứ không phải cấu hình bắt buộc; phạm vi, thứ tự nạp, dưới 200 dòng, nhúng `@` tối đa 4 bước, `.claude/rules/` với `paths`, auto memory, `AGENTS.md` (2.1.277), `/doctor prompt-audit` | [Memory](https://code.claude.com/docs/en/memory) | 28/12/2026 | Bài 1, script 01 |
| `deny`, `ask`, `allow`; gộp danh sách; mẫu Bash, lệnh ghép; `Edit(...)` áp cho mọi tool sửa file, `Write(...)` có đường dẫn không khớp; mẫu đường dẫn; tên MCP; luật áp cho chuyển hướng; workspace trust; nơi lưu "không hỏi lại" | [Permissions](https://code.claude.com/docs/en/permissions) | 28/12/2026 | Bài 2, `bo_xet_luat.py`, bài tập 2 |
| Các chế độ quyền; `auto` là mặc định từ 2.1.283; `-p` mở ở Manual từ 2.1.302; đường dẫn được bảo vệ; VS Code không đọc `defaultMode` của dự án | [Permission modes](https://code.claude.com/docs/en/permission-modes) | 28/12/2026 | Bài 2, 5, bảng thay đổi |
| Thứ tự các cấp settings, danh sách được gộp, settings dự án chỉ đọc từ thư mục mở phiên | [Settings](https://code.claude.com/docs/en/settings), [Settings reference](https://code.claude.com/docs/en/settings-reference) | 28/12/2026 | Mở Claude Code ở đâu, bài 2 |
| Stdin, mã thoát, `permissionDecision`, matcher, `args`, `${CLAUDE_PROJECT_DIR}`, `timeout`, `onFailure` (2.1.295) | [Hooks reference](https://code.claude.com/docs/en/hooks), [Hooks guide](https://code.claude.com/docs/en/hooks-guide) | 28/12/2026 | Bài 3, script 03, hook mẫu, bài tập 1 |
| Sandbox cho Bash: giới hạn mức hệ điều hành, không bật sẵn, **không** phải ranh giới bảo mật; luật `Edit` thành đường dẫn cấm ghi | [Sandboxing](https://code.claude.com/docs/en/sandboxing), [Sandbox setup](https://code.claude.com/docs/en/sandbox-setup), [Sandbox reference](https://code.claude.com/docs/en/sandbox-reference) | 28/12/2026 | Bài 2, 3 |
| Phạm vi local, project, user; `.mcp.json`; mở biến `${...}`; duyệt server; tên tool | [MCP trong Claude Code](https://code.claude.com/docs/en/mcp) | 28/12/2026 | Bài 4, script 04 |
| Đường dẫn tương đối trong `.mcp.json` tính từ thư mục mở phiên | [Debug your configuration](https://code.claude.com/docs/en/debug-your-config) | 28/12/2026 | Bài 4 |
| `claude -p`, định dạng kết quả, không có hộp thoại tin cậy, `--bare` | [Headless](https://code.claude.com/docs/en/headless) | 28/12/2026 | Bài 5 |
| Các cờ `--allowedTools`, `--tools`, `--max-turns`, `--max-budget-usd`, `--json-schema` | [CLI reference](https://code.claude.com/docs/en/cli-reference) | 28/12/2026 | Bài 5, script 05 |
| Các trường của message kết quả; `is_error` khi `subtype` là `success`; `structured_output` có thể vắng; `total_cost_usd` là ước tính | [Agent SDK TypeScript](https://code.claude.com/docs/en/agent-sdk/typescript), [Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop), [Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs), [Cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking) | 28/12/2026 | Bài 5, `data/ket_qua/`, bài tập 3 |
| `claude-code-action@v1`, `claude_args`, `id-token: write`, secret, timeout, concurrency | [GitHub Actions](https://code.claude.com/docs/en/github-actions) | 28/12/2026 | Bài 5, workflow mẫu |
| Loại tài khoản dùng được | [Authentication](https://code.claude.com/docs/en/authentication) | 28/12/2026 | Mở Claude Code ở đâu |

## Phần của khoá học, không phải của docs

- Danh sách câu mơ hồ và cách bỏ dấu câu ở cuối link `@` trong script 01.
- Danh sách luật "quá rộng khi không có người duyệt" trong script 05.
- Hook không phân biệt hoa thường: lựa chọn thận trọng cho máy có hệ thống file kiểu đó.

## Điều chưa kiểm bằng Claude Code thật

Module được viết và test mà không chạy lệnh `claude`. Các mục sau chỉ dựa vào docs:

- `du_an_mau/` nạp đúng `CLAUDE.md`, rules, luật quyền, hook và `.mcp.json` khi mở phiên trong thư mục đó.
- Tác dụng của `onFailure`, sandbox, và việc luật `Edit(...)` bắt lệnh chuyển hướng.
- Workflow mẫu trong bài 5.

## Chi phí ước tính

Mọi script, bài tập và test: $0, không có lời gọi Claude nào. Phần tuỳ chọn "Thử trong Claude Code thật" tính theo gói hoặc theo token của bạn. Lệnh `claude -p` ở bài 5 đặt trần ước tính $0,10. Chưa đo bằng lần chạy thật.
