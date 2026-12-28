# Đề cương module 11 · Claude Code

> **Trạng thái (2026-12-28):** Nghiệp đã duyệt, chọn phương án A cho mọi câu hỏi ở cuối trang. Module đã viết: [`modules/11-claude-code/`](../modules/11-claude-code/README.md) (issue #24). Đề cương giữ lại làm hồ sơ; chỗ nào khác thì theo module, vì docs được đọc lại khi viết.

**Loại:** Learn + Build · **Thời lượng dự kiến:** khoảng 2,5 giờ · **Cần:** module 03 và 10; nên học 09 (quyền, hook) · **Chi phí:** $0 cho mọi script, bài tập và test: không có lời gọi Claude nào. Phần tuỳ chọn "thử trong Claude Code" cần tài khoản riêng của học viên, tính theo gói hoặc theo token; giá model ở [`config/models.yaml`](../config/models.yaml).

## Phạm vi

- **Trong module:** cấu hình một dự án cho Claude Code: `CLAUDE.md`, quyền, hook dạng lệnh, nối MCP server của module 10, chạy không tương tác trong script và CI.
- **Ngoài module:** quyền và hook viết bằng hàm Python của Agent SDK (09); viết MCP server (10); `SKILL.md` (12); đo chất lượng (13); khoá API và nội dung không đáng tin khi vận hành ứng dụng (14). Plugin, subagent và ứng dụng desktop chỉ nhắc tên, kèm link.

Khác module 09 ở đâu: 09 nhúng agent vào chương trình của bạn. 11 cấu hình một công cụ có sẵn bằng file trong repo, để cả nhóm dùng chung.

Claude Code cần đăng nhập bằng gói trả phí, tài khoản Console hoặc nhà cung cấp cloud. Vì vậy module dạy phần **chạy được mà không cần nó**: file cấu hình là JSON và Markdown, hook là chương trình đọc stdin, MCP server là code của module 10.

## Mục tiêu

Sau module này bạn:

- Viết được `CLAUDE.md` ngắn, kiểm chứng được, và biết nó là **ngữ cảnh**, không phải hàng rào.
- Đọc và viết được luật `allow`, `ask`, `deny`; đoán đúng luật nào thắng.
- Viết và test được một hook chặn thao tác, không cần mở Claude Code.
- Nối được MCP server của module 10 vào một dự án.
- Gọi `claude -p` từ script an toàn: ít quyền, có trần lượt và chi phí, đọc đúng kết quả lỗi.

## Kịch bản xuyên suốt

Nhóm của **phòng thí nghiệm hư cấu** (module 04, 06, 08, 10) giữ sổ tay và số liệu đo trong một repo nhỏ. Họ muốn Claude Code giúp sửa script, nhưng không được sửa **số liệu gốc**.

- Dự án mẫu tự viết: `du_an_mau/` có `CLAUDE.md`, `.claude/settings.json`, `.claude/hooks/`, `.mcp.json`, `data/goc/` (số liệu bịa) và một script nhỏ.
- Dùng lại `modules/10-mcp/python/may_chu_ptn.py`. Không viết server mới.

## Bài học

| # | Bài | Ý chính | Script dự kiến | Cách học ở $0 |
|---|---|---|---|---|
| 1 | `CLAUDE.md` và bộ nhớ | Ngữ cảnh, không phải luật cứng | `01_claude_md.py` | Script đọc file mẫu |
| 2 | Quyền | `deny` → `ask` → `allow` | `02_quyen.py` | Bộ xét luật rút gọn viết bằng Python |
| 3 | Hook | Code quyết định, không phải model | `03_hook.py` | Đưa JSON mẫu vào stdin của hook |
| 4 | Nối MCP server | File `.mcp.json` dùng chung | `04_noi_mcp.py` | Client của gói `mcp` mở server cục bộ |
| 5 | Chạy không tương tác | Ít quyền, có trần, kiểm lỗi | `05_khong_tuong_tac.py` | Dựng lệnh và đọc JSON kết quả mẫu |

### 1. `CLAUDE.md` và bộ nhớ

- **Vì sao:** mỗi phiên bắt đầu trống. Điều bạn phải nhắc lại nhiều lần nên nằm trong file.
- `CLAUDE.md` do bạn viết; auto memory do Claude tự ghi. Cả hai chỉ là ngữ cảnh. Muốn chặn chắc chắn thì dùng quyền và hook (bài 2, 3).
- Các phạm vi: tổ chức, cá nhân, dự án, cục bộ. File ở thư mục cha được nạp cùng; file ở thư mục con nạp khi Claude đọc tới đó.
- Viết ngắn (docs khuyên dưới 200 dòng), cụ thể, kiểm được. `@duong/dan` để nhúng file, nhưng nhúng không làm ngữ cảnh nhỏ đi. Luật chỉ dành cho một loại file đặt ở `.claude/rules/`.
- Script đếm dòng, tìm link `@` hỏng và chỉ ra câu mơ hồ trong bản mẫu "trước khi sửa".

### 2. Quyền

- **Vì sao:** câu "đừng sửa số liệu gốc" trong `CLAUDE.md` có thể bị bỏ qua. Luật quyền do Claude Code thực thi, không phụ thuộc model.
- Xét theo thứ tự `deny`, `ask`, `allow`; khớp luật đầu tiên là dừng. Luật chi tiết hơn **không** thắng luật `deny` rộng hơn.
- Danh sách quyền ở các cấp settings được **gộp**, không ghi đè nhau.
- Luật Bash khớp theo mẫu chữ, nên không phải ranh giới bảo mật. Cùng một việc có thể viết bằng lệnh khác. Cần ranh giới thật thì dùng sandbox.
- Các chế độ quyền: nói khi nào dùng `plan`, `acceptEdits`, `dontAsk`; chế độ bỏ qua kiểm quyền chỉ dành cho môi trường cô lập.
- Bộ xét luật trong script là **mô hình rút gọn để học**, ghi rõ chỗ nó đơn giản hơn Claude Code.

### 3. Hook

- **Vì sao:** có việc phải xảy ra mọi lần, không để model tự nhớ.
- Hook dạng lệnh nhận JSON qua stdin (`tool_name`, `tool_input`, `cwd`...). Mã thoát 2 là chặn và gửi stderr cho Claude; 0 là không phản đối. **Mã 1 không chặn.**
- Trả JSON để quyết định tinh hơn: `permissionDecision` và lý do. Hook trả `allow` vẫn không vượt được luật `deny`.
- Hook hỏng thì mặc định thao tác vẫn đi tiếp. Script phải tự bắt lỗi đọc input và thoát 2; `onFailure: "block"` là lớp thứ hai, cần bản Claude Code đủ mới.
- Hook chặn `Edit` và `Write` không chặn được lệnh shell ghi cùng file đó: bài cho thấy lỗ hổng này bằng một test.

### 4. Nối MCP server của module 10

- **Vì sao:** cấu hình nằm trong repo thì cả nhóm có cùng công cụ.
- `.mcp.json` là phạm vi dự án; phạm vi cục bộ và cá nhân không vào git. Phiên tương tác hỏi duyệt server của dự án.
- Tool có tên `mcp__<server>__<tool>`, dùng được trong luật quyền: cho phép `tra_lich`, hỏi trước khi `ghi_nhat_ky`.
- Script đọc `.mcp.json` mẫu, mở đúng lệnh đó bằng client của gói `mcp`, liệt kê tool và đối chiếu với luật quyền.

### 5. Chạy không tương tác trong script và CI

- **Vì sao:** không có người bấm duyệt, nên mọi giới hạn phải đặt trước.
- `claude -p` với `--allowedTools`, `--permission-mode dontAsk`, `--max-turns`, `--max-budget-usd`, `--output-format json`.
- Đọc `is_error`, không chỉ `subtype`; kiểm `structured_output` có mặt trước khi dùng; ghi `total_cost_usd`.
- `claude -p` không hiện hộp thoại tin cậy: nó chạy hook và nạp `.mcp.json` của thư mục hiện tại. Không chạy trong repo lạ. `--bare` bỏ qua các phần này nhưng cần API key.
- GitHub Actions: chỉ đọc một workflow mẫu trong README, khoá để trong secret. Repo khoá học không thêm workflow này.

## Bài tập

Chấm: `CHAM=exercises uv run pytest modules/11-claude-code -q`.

| Bài | Nội dung | Test kiểm |
|---|---|---|
| 1 | Hook chặn ghi vào `data/goc/` | Chạy hook như process con với JSON mẫu: đường dẫn cấm (kể cả có `..`) thoát 2 và có lý do ở stderr; đường dẫn khác thoát 0; JSON hỏng thoát 2 |
| 2 | `xet_quyen(luat, tool, tham_so)` | `deny` thắng `allow` chi tiết hơn; `ask` trước `allow`; không khớp thì hỏi; tên `mcp__...` khớp đúng |
| 3 | `doc_ket_qua(json_text)` cho `claude -p` | `is_error` thắng `subtype`; thiếu `structured_output` thì báo lỗi; trả đúng chi phí |

Kèm `solutions/`, `tests/test_module11.py`, `quiz.md` (10 câu) và `references.md`.

## Kế hoạch mock mode

**Đã có:** MCP server và client của module 10 chạy cục bộ. Hook, settings và JSON kết quả đều test được bằng pytest.

**Phần mock còn thiếu:** không có phần nào trong `claude_vi`. Cần **dữ liệu mẫu** mới: JSON stdin của hook và JSON kết quả của `claude -p`, viết tay theo docs, ghi ngày kiểm.

**CI:** script trong `python/` chạy không cần tham số và không gọi lệnh `claude`. Hook nằm ngoài `python/` vì nó chờ stdin.

## Bẫy thường gặp

- Coi `CLAUDE.md` là hàng rào bảo mật.
- Hook thoát mã 1 và tưởng đã chặn.
- Chỉ chặn `Edit`, `Write` mà quên lệnh shell.
- Tin rằng luật `allow` hẹp mở được ngoại lệ cho luật `deny` rộng.
- Dán khoá vào `CLAUDE.md`, `.mcp.json` hoặc settings rồi commit.
- Chạy `claude -p` trong một repo chưa đọc.

## Nguồn

Đọc ngày **28/12/2026**. Khi viết module phải đọc lại, vì Claude Code đổi nhanh. Khoá học không chính thức, không thuộc Anthropic.

| Dùng cho | Nguồn |
|---|---|
| Bài 1: phạm vi, độ dài, nhúng file, auto memory | [Memory](https://code.claude.com/docs/en/memory) |
| Bài 2: thứ tự luật, mẫu Bash, giới hạn của luật | [Permissions](https://code.claude.com/docs/en/permissions), [Permission modes](https://code.claude.com/docs/en/permission-modes) |
| Bài 2: cấp settings, gộp danh sách | [Settings](https://code.claude.com/docs/en/settings) |
| Bài 3: stdin, mã thoát, `permissionDecision`, `onFailure` | [Hooks reference](https://code.claude.com/docs/en/hooks), [Hooks guide](https://code.claude.com/docs/en/hooks-guide) |
| Bài 4: phạm vi, `.mcp.json`, tên tool | [MCP trong Claude Code](https://code.claude.com/docs/en/mcp) |
| Bài 5: `-p`, định dạng kết quả, `--bare` | [Headless](https://code.claude.com/docs/en/headless), [CLI reference](https://code.claude.com/docs/en/cli-reference) |
| Bài 5: workflow mẫu và secret | [GitHub Actions](https://code.claude.com/docs/en/github-actions) |
| Điều kiện tài khoản | [Authentication](https://code.claude.com/docs/en/authentication) |

## Câu hỏi mở cho người duyệt

1. **Dự án mẫu để ở đâu?**
   - **A (đề xuất):** `modules/11-claude-code/du_an_mau/` với tên file thật (`.claude/`, `CLAUDE.md`). Học viên mở thư mục này là dùng được ngay.
   - B: tên giả (`claude-mau/`) rồi script chép ra thư mục tạm. Không ảnh hưởng người mở Claude Code ở gốc repo, nhưng thêm một bước.
2. **Hook viết bằng gì?**
   - **A (đề xuất):** Python, chỉ dùng thư viện chuẩn. Cùng ngôn ngữ khoá học, test dễ.
   - B: Bash với `jq`, giống nhiều ví dụ trong docs nhưng cần cài thêm.
3. **Có phần "thử trong Claude Code thật" không?**
   - **A (đề xuất):** có, tuỳ chọn, cuối mỗi bài, ghi rõ cần tài khoản và không ảnh hưởng điểm.
   - B: không, chỉ link docs.

## Sau khi duyệt

- Một issue nội dung: viết module 11 và dữ liệu mẫu theo đề cương này.
- README lộ trình và `docs/pages/videos.yaml`: thêm hàng 11 cùng PR với module.
