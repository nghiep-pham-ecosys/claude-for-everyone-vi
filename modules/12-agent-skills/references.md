# Nguồn · Module 12

Đọc và kiểm ngày **28/12/2026**. Nội dung, skill mẫu và ví dụ do repo tự viết; không chép skill hay đoạn văn nào từ các nguồn dưới đây.

| Chủ đề | Nguồn | Kiểm ngày | Dùng cho |
|---|---|---|---|
| Chuẩn mở: cấu trúc thư mục, sáu trường, `name` 1–64 ký tự (không `-` ở đầu, cuối, không `--`, trùng tên thư mục), `description` 1–1.024 ký tự, `compatibility` 1–500 ký tự, `metadata` chuỗi → chuỗi, `allowed-tools` là chuỗi cách nhau bằng khoảng trắng (thử nghiệm); ba tầng và cỡ khuyến nghị; dưới 500 dòng; link tương đối, sâu một cấp; `skills-ref validate` | [Agent Skills specification](https://agentskills.io/specification) | 28/12/2026 | Mục 2, 3, bài 1, 2 |
| Ba tầng nạp; metadata nằm trong system prompt; chạy script thì chỉ output vào ngữ cảnh; Claude API cấm thẻ XML và từ `anthropic`, `claude`; skill không đồng bộ giữa các nơi; phạm vi chia sẻ; mạng ở từng nơi; khuyến nghị bảo mật; dùng được trên mọi model | [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) | 28/12/2026 | Mục 2, 3, 4, 5, bảng "Điều gì đã thay đổi" |
| Cách viết mô tả (làm gì, khi nào, không dùng ngôi "tôi", "bạn"); link sâu một cấp; script tự xử lý lỗi, nói rõ chạy hay đọc; đường dẫn dấu `/`; ít nhất ba câu thử, viết trước; thử với mọi model định dùng | [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) | 28/12/2026 | Mục 2, 3, 4, 5 |
| `container.skills` (`type`, `skill_id`, `version`), cần tool chạy code; tối đa 20 skill mỗi request; tải lên dưới 30 MB; cả workspace dùng được; ghim phiên bản; không có mạng, không cài gói lúc chạy; hết beta, khác biệt so với header `skills-2025-10-02` | [Using Agent Skills with the API](https://platform.claude.com/docs/en/build-with-claude/skills-guide) | 28/12/2026 | Mục 5, bảng "Điều gì đã thay đổi" |
| Container có Python 3.11 và danh sách thư viện cài sẵn; tên `code_execution_20250825`; Haiku 5.5 dùng được | [Code execution tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool) | 28/12/2026 | Mục 4, 5 |
| Claude Code: vị trí skill; không trường nào bắt buộc; `---` phải ở dòng đầu; YAML hỏng thì skill nạp với metadata rỗng; trường lạ bị bỏ qua; bảng trường riêng; mức cắt 1.536 ký tự; nơi khác chỉ nhận sáu trường; `allowed-tools` là duyệt trước, có hiệu lực cả khi chạy `-p` ở thư mục chưa tin cậy; lệnh chèn động chạy trước; `${CLAUDE_SKILL_DIR}`; `claude plugin validate`; so sánh có và không có skill ở phiên mới; `.claude/commands/` gộp vào skill | [Extend Claude with skills](https://code.claude.com/docs/en/skills) | 28/12/2026 | Mục 2, 4, 5, bài 2, script 05 |
| Agent SDK: skill từ filesystem qua `setting_sources`; tuỳ chọn `skills`; `tools` khai riêng thì phải có `"Skill"`; `setting_sources=[]` thì không nạp skill user và project | [Agent Skills in the SDK](https://code.claude.com/docs/en/agent-sdk/skills), [Use Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features) | 28/12/2026 | Mục 5 |
| So sánh skill, `CLAUDE.md`, MCP, hook; `CLAUDE.md` dưới 200 dòng; luật bắt buộc đặt trong hook; skill cá nhân thắng skill dự án cùng tên | [Features overview](https://code.claude.com/docs/en/features-overview) | 28/12/2026 | Mục 1, 5, script 01 |
| Ý tưởng nạp dần; bài đăng 16/10/2025; chuẩn mở công bố 18/12/2025 | [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) | 28/12/2026 | Mục 3, bảng "Điều gì đã thay đổi" |
| Giấy phép của `anthropics/skills` (repo này không dùng skill nào từ đó) | [anthropics/skills](https://github.com/anthropics/skills), [NOTICE.md](../../NOTICE.md) | 28/12/2026 | — |
| Dạng nhãn `SX03-20261012-01`, thao tác lấy mẫu, bảo quản, hiệu chuẩn pH | Sổ tay hư cấu của [module 04](../04-rag/data/so_tay/03_lay_mau_nuoc.md) | 28/12/2026 | Skill mẫu, bài 3 |

## Chỗ nguồn chưa khớp hoặc chưa nói

- **`name` khác tên thư mục.** Chuẩn mở bắt buộc trùng. Claude Code cho phép khác. Bộ kiểm theo chuẩn mở: báo lỗi.
- **`allowed-tools` viết thành danh sách.** Claude Code nhận danh sách YAML và chuỗi có dấu phẩy. Chuẩn mở chỉ nói chuỗi cách nhau bằng khoảng trắng. Bộ kiểm cảnh báo khi giá trị không phải chuỗi; nó không bắt dấu phẩy.
- **BOM ở đầu file và thiếu `---` đóng.** Các trang trên không nói nơi chạy xử lý ra sao. Bộ kiểm chọn: BOM là cảnh báo, thiếu `---` đóng là lỗi.
- **Trường không có trong chuẩn.** Trang chuẩn mở không nói rõ là cấm. Docs Claude Code nói nơi khác từ chối khi tải lên. Bộ kiểm cảnh báo.
- **Giọng của `description`.** Best practices của Claude khuyên viết ngôi thứ ba. Trang [Optimizing skill descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) của chuẩn mở khuyên viết như lời dặn, "dùng skill này khi…". Skill mẫu làm cả hai: câu đầu nói việc, câu sau bắt đầu bằng "Dùng khi".

## Luật nhãn: phần nào của sổ tay, phần nào của module

Sổ tay của module 04 chỉ ghi dạng điểm-ngày-số thứ tự và một ví dụ. Module này tự chốt thêm: điểm có hai chữ in hoa rồi hai chữ số, ngày viết năm-tháng-ngày, số thứ tự từ 01 tới 99. Cả hai đều hư cấu.

## Chi phí ước tính

Script 01, 02, 04, 05 và bộ kiểm không gọi Claude: $0. Script 03 có một lần hỏi, tối đa 5 lượt gọi Claude (mock dùng 3 lượt) với `claude-haiku-5-5` và `MAX_TOKENS=1024`. Trường hợp xấu nhất: 5 × 1.024 × $0,50/MTok ≈ $0,0026 output; input vài nghìn token mỗi lượt × $0,10/MTok ≈ $0,001. Dưới $0,01. Giá lấy từ [`config/models.yaml`](../../config/models.yaml), kiểm 28/12/2026. Đây là ước tính, chưa đo bằng API thật.
