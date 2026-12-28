# Đề cương module 12 · Agent Skills

> **Trạng thái (2026-12-28):** Nghiệp đã duyệt, chọn phương án A cho mọi câu hỏi ở cuối trang. Issue #13. Nội dung đã có ở [`modules/12-agent-skills/`](../modules/12-agent-skills/README.md), issue #25.

**Loại:** Learn + Build · **Thời lượng dự kiến:** khoảng 2,5 giờ · **Cần:** module 02, 03; nên học 09 và 11 · **Chi phí:** $0 ở mock mode; bộ kiểm `SKILL.md` không gọi Claude. Chi phí chạy thật tính khi viết module, bằng giá trong [`config/models.yaml`](../config/models.yaml), ghi ngày kiểm trong `references.md`.

## Phạm vi

- **Trong module:** skill là gì; cấu trúc thư mục và frontmatter của `SKILL.md`; nạp dần; script đi kèm; mang một skill qua Claude Code, Agent SDK và API; đọc một skill lạ trước khi dùng.
- **Ngoài module:** viết tool (03), viết MCP server (10), `CLAUDE.md`, quyền và hook (11), phương pháp đo chất lượng (13; ở đây chỉ chuẩn bị câu thử). Không dạy đóng gói plugin. Skill dựng sẵn cho Word, Excel, PowerPoint, PDF chỉ nhắc tên, kèm link.

**Ví dụ tự viết hoàn toàn.** `NOTICE.md` (kiểm 28/12/2026) ghi rằng các skill tài liệu trong `anthropics/skills` dùng Apache 2.0, theo README và `LICENSE.txt` của repo đó. Dù giấy phép là gì, module này không chép skill của người khác.

## Mục tiêu

Sau module này bạn:

- Chọn đúng giữa skill, tool, MCP server, `CLAUDE.md` và hook cho một nhu cầu.
- Viết được `SKILL.md` đúng chuẩn mở, có `description` nói rõ làm gì và **khi nào** dùng.
- Tách nội dung thành ba tầng để không tốn ngữ cảnh.
- Kèm một script chạy được, có lỗi rõ ràng.
- Biết cùng một skill khác nhau ra sao ở từng nơi chạy, và rà được một skill lạ.

## Kịch bản xuyên suốt

Trợ lý của **phòng thí nghiệm hư cấu** cần làm một việc lặp lại: **viết phiếu lấy mẫu nước** theo sổ tay.

- Skill mẫu tự viết: `phieu-lay-mau/` gồm `SKILL.md`, `references/quy_tac_nhan.md` và `scripts/kiem_nhan.py`.
- Nguồn quy tắc: `modules/04-rag/data/so_tay/03_lay_mau_nuoc.md` (nhãn dạng điểm-ngày-số thứ tự).
- Vài skill **cố ý sai** để bộ kiểm bắt lỗi, và một skill có chỉ dẫn đáng ngờ để tập rà.

## Bài học

| # | Bài | Ý chính | Script dự kiến | Cách học ở $0 |
|---|---|---|---|---|
| 1 | Skill hay thứ khác? | Skill dạy cách làm; tool cho khả năng làm | `01_chon_dung.py` | Bảng tình huống, chỉ chạy code |
| 2 | Cấu trúc và frontmatter | Chuẩn mở, và phần riêng của Claude Code | `02_kiem_skill.py` | Bộ kiểm offline |
| 3 | Nạp dần | Ba tầng, tự viết lại bằng tool | `03_nap_dan.py` | `CLAUDE_MOCK=1`, tool thường |
| 4 | Script đi kèm | Kết quả vào ngữ cảnh, mã nguồn thì không | `04_script_kem.py` | Chạy script cục bộ |
| 5 | Chạy ở đâu, tin tới đâu | Khác biệt giữa các nơi; rà skill lạ | `05_ra_soat.py` | Quét file, không gọi Claude |

### 1. Skill hay thứ khác?

- **Vì sao:** nhét mọi thứ vào system prompt vừa dài vừa khó tái dùng.
- Skill là thư mục chứa chỉ dẫn, nạp khi cần. Tool và MCP cho Claude một hành động. `CLAUDE.md` luôn có mặt. Hook chạy theo sự kiện, không chờ model quyết định.
- Script in một bảng tình huống của phòng thí nghiệm và lý do chọn từng loại.

### 2. Cấu trúc thư mục và frontmatter

- **Vì sao:** `description` là thứ Claude thấy trước khi chọn skill. Mô tả mơ hồ thì phần thân viết hay cũng không được đọc.
- Chuẩn mở: `name` và `description` bắt buộc; `name` tối đa 64 ký tự, chữ thường không dấu, số, gạch nối, trùng tên thư mục; `description` tối đa 1.024 ký tự.
- Claude API cấm thêm thẻ XML và vài từ dành riêng trong `name`.
- Claude Code dễ hơn: không trường nào bắt buộc, trường lạ bị bỏ qua. Đổi lại, frontmatter hỏng dễ **im lặng**. Trường riêng của Claude Code làm skill bị từ chối khi tải lên API.
- Bộ kiểm có hai mức: **lỗi** theo chuẩn mở, **cảnh báo** cho phần chỉ Claude Code hiểu.

### 3. Nạp dần

- **Vì sao:** có nhiều skill mà nạp hết thì ngữ cảnh đầy trước khi làm việc.
- Ba tầng: metadata luôn có mặt; thân `SKILL.md` nạp khi skill được chọn; file kèm đọc khi cần. Giữ `SKILL.md` dưới 500 dòng, link chỉ sâu một cấp.
- Script **tự viết lại ý tưởng** bằng Messages API: danh sách tên và mô tả ở `system`, tool `doc_skill` có `enum`, rồi trả nội dung qua `tool_result`. Nó đếm token từng tầng.
- Ghi rõ: đây là mô hình để hiểu, không phải cách API nạp skill.

### 4. Script đi kèm

- **Vì sao:** kiểm một mã nhãn bằng code luôn cho cùng kết quả; để model tự đọc thì không.
- Khi chạy script, chỉ output vào ngữ cảnh. Script phải tự xử lý lỗi và in thông báo chỉ được cách sửa.
- Ghi rõ thư viện cần có. Container chạy skill của API không có mạng và không cài thêm gói lúc chạy.
- Viết lệnh với đường dẫn dấu `/`, nói rõ "chạy" hay "đọc" file đó.

### 5. Chạy ở đâu, tin tới đâu

- **Vì sao:** skill là chỉ dẫn cộng code. Dùng skill lạ giống như cài phần mềm lạ.
- Claude Code: thư mục cá nhân hoặc dự án. Agent SDK: đọc từ đĩa qua `setting_sources`; cấu hình `setting_sources=[]` ở module 09 sẽ không thấy skill nào. API: tham số `container` và tool chạy code. Skill không tự đồng bộ giữa các nơi.
- `allowed-tools` trong Claude Code là **duyệt trước**, không phải giới hạn. Skill trong repo lạ có thể tự cấp quyền rộng.
- Script rà: liệt kê mọi file, chỗ có lệnh chèn động, URL, `allowed-tools` rộng. Nó chỉ gợi ý chỗ cần đọc, không kết luận "an toàn".
- Trước khi sửa skill, viết ít nhất ba câu thử: câu nên kích hoạt và câu **không** nên. Cách đo để ở module 13.

## Bài tập

Chấm: `CHAM=exercises uv run pytest modules/12-agent-skills -q`.

| Bài | Nội dung | Test kiểm |
|---|---|---|
| 1 | `doc_frontmatter(text)` | Tách đúng YAML và thân; `---` không ở dòng đầu thì coi là không có; YAML hỏng báo lỗi rõ |
| 2 | `kiem_skill(thu_muc)` | Bắt tên sai, tên khác thư mục, mô tả rỗng hoặc quá dài, link hỏng; skill mẫu không có lỗi |
| 3 | `kiem_nhan.py`, script của skill | Nhãn đúng thoát 0; ngày không có thật, sai dạng thoát khác 0 kèm cách sửa |

Kèm `solutions/`, `tests/test_module12.py`, `quiz.md` (10 câu) và `references.md`.

## Kế hoạch mock mode

**Đã có:** tool tự định nghĩa, `multi_step=True` và `count_tokens` đủ cho bài 3. Các bài khác chỉ là code.

**Phần mock còn thiếu**

| # | Thiếu | Đề xuất |
|---|---|---|
| 1 | `claude_vi` không kiểm `container.skills`: request sai vẫn qua | Không cần cho module này. Chỉ làm nếu câu hỏi 1 chọn B |
| 2 | Mock Agent SDK không biết skill | Chỉ mô tả trong README, không có script |

Mock không cho biết Claude có chọn đúng skill hay không. README phải nói rõ điều này.

## Bẫy thường gặp

- `description` chỉ nói "giúp xử lý mẫu", không nói khi nào dùng.
- Dòng trống hoặc chú thích trước `---`, làm Claude Code bỏ qua frontmatter.
- Tưởng `allowed-tools` khoá các tool còn lại.
- Dùng trường riêng của Claude Code rồi tải skill lên API.
- Để cả sổ tay trong `SKILL.md`.
- Cài skill chưa đọc script bên trong.

## Nguồn

Đọc ngày **28/12/2026**. Khoá học không chính thức, không thuộc Anthropic.

| Dùng cho | Nguồn |
|---|---|
| Bài 2: chuẩn mở | [Agent Skills specification](https://agentskills.io/specification) |
| Bài 2, 3, 5: ba tầng, giới hạn, bảo mật | [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| Bài 2–5: cách viết mô tả, script, câu thử | [Best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) |
| Bài 4, 5: `container`, môi trường chạy | [Skills với API](https://platform.claude.com/docs/en/build-with-claude/skills-guide) |
| Bài 2, 5: vị trí, trường riêng, `allowed-tools` | [Skills trong Claude Code](https://code.claude.com/docs/en/skills) |
| Bài 5: `setting_sources` | [Skills trong Agent SDK](https://code.claude.com/docs/en/agent-sdk/skills) |
| Bài 1: so sánh skill, `CLAUDE.md`, MCP, hook | [Features overview](https://code.claude.com/docs/en/features-overview) |
| Ý tưởng nạp dần | [Bài viết kỹ thuật về Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) |
| Giấy phép | [anthropics/skills](https://github.com/anthropics/skills) |

## Câu hỏi mở cho người duyệt

1. **Có script gọi skill thật qua API không?**
   - **A (đề xuất):** không. README có một đoạn code ngắn và link docs. Module không cần thêm mock.
   - B: có một script, và thêm luật kiểm `container.skills` cùng phản hồi giả vào `claude_vi`.
2. **Skill mẫu viết bằng ngôn ngữ nào?**
   - **A (đề xuất):** `name` không dấu, `description` và thân tiếng Việt, khớp người học.
   - B: `description` có cả từ khoá tiếng Anh, cho nhóm dùng hai ngôn ngữ.
3. **Bộ kiểm có dùng cho cả repo không?**
   - **A (đề xuất):** chỉ là bài tập trong module.
   - B: đưa vào `scripts/` và chạy trong CI cho mọi `SKILL.md`.

## Sau khi duyệt

- Một issue nội dung: viết module 12, skill mẫu và bộ kiểm.
- Dòng về `anthropics/skills` trong `NOTICE.md`: đã kiểm lại và sửa trong PR #21 (28/12/2026).
- README lộ trình và `docs/pages/videos.yaml`: thêm hàng 12 cùng PR với module.
