# 12 · Agent Skills

**Loại:** Learn + Build · **Thời lượng:** khoảng 2,5 giờ · **Cần:** module 02 và 03; nên học 09 và 11 trước · **Chi phí:** $0. Bộ kiểm và bộ rà không gọi Claude. Chỉ script 03 gọi Claude: $0 ở mock mode, dưới $0,01 nếu chạy thật với `claude-haiku-5-5` (xem [references.md](references.md))

## Mục tiêu

Sau module này bạn:

- Chọn đúng giữa skill, tool, MCP server, `CLAUDE.md` và hook cho một nhu cầu.
- Viết được `SKILL.md` đúng chuẩn mở, có `description` nói rõ làm gì và **khi nào** dùng.
- Tách nội dung thành ba tầng để không tốn ngữ cảnh.
- Kèm một script chạy được, có lời nhắn lỗi chỉ được cách sửa.
- Biết cùng một skill khác nhau ra sao ở Claude Code, Agent SDK và API.
- Rà được một skill lạ trước khi dùng.

| Learn | Build |
|---|---|
| Đọc mục 1–5, chạy 5 script trong `python/` | Làm 3 bài trong `exercises/`, chấm bằng test |

## Vì sao học cái này

Phòng thí nghiệm hư cấu của các module trước có một việc lặp lại: viết phiếu lấy mẫu nước theo sổ tay. Mỗi tuần bạn lại dán cùng một quy trình vào hội thoại. Cho quy trình đó vào system prompt thì mọi hội thoại đều phải trả token cho nó, kể cả khi chỉ hỏi giờ mở cửa.

**Skill** giải quyết việc này. Skill là một thư mục có file `SKILL.md` chứa chỉ dẫn, có thể kèm tài liệu và script. Claude chỉ thấy tên và mô tả của skill. Khi yêu cầu khớp mô tả, Claude mới đọc phần còn lại.

Đổi lại, có hai chỗ dễ hỏng. Mô tả mơ hồ thì phần thân viết hay cũng không được đọc. Và skill của người khác là chỉ dẫn cộng với code: dùng nó giống như cài phần mềm lạ.

## Tối thiểu chạy được

```bash
uv run python modules/12-agent-skills/python/02_kiem_skill.py
```

| File | Ý chính |
|---|---|
| [`01_chon_dung.py`](python/01_chon_dung.py) | Bảng tình huống của phòng thí nghiệm: skill, tool, MCP server, `CLAUDE.md` hay hook |
| [`02_kiem_skill.py`](python/02_kiem_skill.py) | Bộ kiểm `SKILL.md`, chạy trên skill mẫu và skill cố ý sai |
| [`03_nap_dan.py`](python/03_nap_dan.py) | Ba tầng nạp dần, tự viết lại bằng tool thường (`CLAUDE_MOCK=1`) |
| [`04_script_kem.py`](python/04_script_kem.py) | Chạy script của skill, xem phần nào vào ngữ cảnh |
| [`05_ra_soat.py`](python/05_ra_soat.py) | Liệt kê chỗ cần đọc trong một skill lạ |
| [`chung.py`](python/chung.py) | Phần dùng chung: đường dẫn, cách nạp lời giải |

Skill mẫu nằm trong [`data/`](data/README.md). Skill chính là [`phieu-lay-mau`](data/skill_mau/phieu-lay-mau/SKILL.md). Vài skill khác **cố ý sai** hoặc **cố ý đáng ngờ**, và đều vô hại.

**Điều mock không cho thấy.** Không script nào ở đây cho biết Claude có **chọn đúng skill** hay không. Mock luôn lấy giá trị đầu tiên của `enum`; nó không đọc mô tả. Số token của mock là ước tính (1 token ≈ 4 ký tự JSON), chỉ để so các dòng với nhau. Muốn biết skill có được chọn đúng không, bạn cần câu thử chạy với Claude thật (mục 5).

## 1. Skill hay thứ khác?

Skill dạy Claude **cách làm**. Tool cho Claude **khả năng làm**. Nhầm hai thứ này là lỗi thiết kế hay gặp nhất.

| Bạn cần | Dùng | Vì sao |
|---|---|---|
| Quy trình nhiều bước, làm lặp lại, không phải lúc nào cũng cần | **Skill** | Thân chỉ vào ngữ cảnh khi được dùng |
| Đọc hoặc ghi ở nơi Claude chưa với tới, trong một ứng dụng | **Tool** (module 03) | Một hàm trong code của bạn |
| Như trên, cho nhiều ứng dụng | **MCP server** (module 10) | Một kết nối, nhiều nơi dùng lại |
| Điều Claude phải biết ở mọi phiên của dự án | **`CLAUDE.md`** (module 11) | Nạp ở mọi phiên. Docs khuyên giữ dưới 200 dòng |
| Việc phải xảy ra ở mọi lần, không để model quyết định | **Hook** (module 11) | Chạy theo sự kiện, không chờ Claude |

`CLAUDE.md` và hook là của Claude Code và Agent SDK. Messages API không có hai thứ này: ở đó bạn dùng `system` và code của mình.

**Chúng ghép được với nhau.** MCP server cho Claude đọc kho mẫu; skill dạy cách viết báo cáo từ kho đó. Skill cũng không thay được hook: câu "đừng sửa file kết quả gốc" trong skill là lời nhờ, còn hook `PreToolUse` mới chặn được.

Script 01 dùng bốn câu hỏi để chọn. Đó là cách rút gọn của module này, không phải luật của docs.

## 2. Cấu trúc thư mục và frontmatter

```text
phieu-lay-mau/
├── SKILL.md                      bắt buộc: frontmatter + chỉ dẫn
├── references/quy_tac_nhan.md    tuỳ chọn: tài liệu, đọc khi cần
└── scripts/kiem_nhan.py          tuỳ chọn: code để chạy
```

`SKILL.md` mở đầu bằng **frontmatter**: các dòng YAML nằm giữa hai dòng `---`. Sau đó là chỉ dẫn viết bằng Markdown.

```yaml
---
name: phieu-lay-mau
description: Lập phiếu lấy mẫu nước mặt theo sổ tay phòng thí nghiệm và kiểm mã nhãn trên chai. Dùng khi người dùng cần viết phiếu lấy mẫu, đặt mã cho chai mẫu nước sông, hồ, kênh, hoặc hỏi một nhãn như SX03-20261012-01 có đúng không.
---
```

### `description` quyết định skill có được dùng không

Đây là thứ Claude dựa vào để chọn skill. Viết đủ hai phần: **làm gì** và **khi nào dùng**, với những từ mà người dùng thật sự nói.

| Dở | Vì sao | Khá hơn |
|---|---|---|
| "Giúp xử lý mẫu." | Mẫu gì? Khi nào? | "Tính hạn phân tích cho mẫu nước. Dùng khi người dùng hỏi mẫu để được bao lâu." |
| "Tôi có thể giúp bạn hiệu chuẩn máy." | Docs khuyên không viết ngôi "tôi" hay "bạn" | "Dẫn từng bước hiệu chuẩn máy đo pH. Dùng khi…" |

### Giới hạn: của ai thì ghi tên người đó

Cùng một file, ba nơi có luật khác nhau. Bảng này kiểm ngày 28/12/2026.

| | Chuẩn mở | Claude API | Claude Code |
|---|---|---|---|
| `name` | Bắt buộc, 1–64 ký tự `a-z`, `0-9`, `-`. Không bắt đầu hay kết thúc bằng `-`, không có `--`. Trùng tên thư mục | Tối đa 64 ký tự, chữ thường, số, `-`. **Cấm thêm** thẻ XML và hai từ `anthropic`, `claude` | Không bắt buộc. Bỏ trống thì lấy tên thư mục |
| `description` | Bắt buộc, 1–1.024 ký tự | Không rỗng, tối đa 1.024 ký tự, cấm thẻ XML | Nên có. Trong danh sách skill, `description` cộng `when_to_use` bị cắt ở 1.536 ký tự |
| Trường khác | `license`, `compatibility` (tối đa 500 ký tự), `metadata` (chuỗi → chuỗi), `allowed-tools` (thử nghiệm) | Chỉ sáu trường của chuẩn mở. Có trường khác thì tải lên **bị từ chối** | Thêm nhiều trường riêng: `argument-hint`, `disable-model-invocation`, `context`, `hooks`… |

Claude Code dễ tính hơn, và vì vậy lỗi dễ **im lặng**:

- `---` không ở dòng đầu tiên: cả file, kể cả hai dòng `---`, bị coi là nội dung. Skill mất mọi trường đã khai.
- YAML hỏng: skill vẫn nạp nhưng không có trường nào. Gõ `/tên-skill` vẫn chạy, nhưng Claude không khớp được theo `description` của bạn.
- Tên trường gõ sai: bị bỏ qua, không báo.

Một lỗi YAML rất dễ gặp: `description: Dùng khi: người dùng hỏi…`. Dấu hai chấm thứ hai làm hỏng YAML. Đặt cả giá trị trong dấu ngoặc kép, hoặc bỏ dấu hai chấm đó.

### Bộ kiểm

Script 02 chạy bộ kiểm của bài 2. Nó có hai mức: **lỗi** theo chuẩn mở, và **cảnh báo** cho phần chỉ một nơi hiểu hay một nơi cấm. Mỗi dòng ghi rõ luật đó của ai.

```bash
uv run python modules/12-agent-skills/python/02_kiem_skill.py duong/dan/toi/skill
```

Bộ kiểm chỉ xem định dạng. Skill `mo-ta-mo-ho` có mô tả "Giúp xử lý mẫu." vẫn qua. Công cụ có sẵn: [`skills-ref validate`](https://github.com/agentskills/agentskills/tree/main/skills-ref) của chuẩn mở, và `claude plugin validate <thư mục>` của Claude Code để tìm frontmatter không đọc được.

## 3. Nạp dần

**Progressive disclosure** (nạp dần) nghĩa là chỉ đưa vào ngữ cảnh phần đang cần.

| Tầng | Nội dung | Vào ngữ cảnh khi nào | Cỡ theo docs |
|---|---|---|---|
| 1 | `name`, `description` | Luôn luôn, trong system prompt | Khoảng 100 token mỗi skill |
| 2 | Thân `SKILL.md` | Khi skill được chọn | Dưới 5.000 token |
| 3 | File trong `references/`, `assets/`; output của script | Khi việc cần tới | 0 cho tới khi đọc |

Từ đó có vài luật viết:

- Giữ `SKILL.md` dưới 500 dòng. Dài hơn thì tách sang `references/`.
- Mọi file kèm được link **thẳng** từ `SKILL.md`. Đừng để file A dẫn tới file B rồi tới file C: Claude có thể chỉ xem lướt phần đầu của file nằm sâu.
- Ghi rõ khi nào đọc file nào. "Khi cần quy tắc chi tiết, đọc quy tắc nhãn" tốt hơn một danh sách link trơ.
- Bỏ những gì Claude đã biết. Giữ những gì chỉ phòng bạn có.

### Mô hình tự viết

Script 03 viết lại ý tưởng này bằng Messages API và hai tool thường:

1. `system` có tên và mô tả của ba skill.
2. Tool `doc_skill` có `enum` là tên các skill, trả về thân qua `tool_result`.
3. Tool `doc_file` trả về một file kèm. Code tra trong danh sách đã nạp, không mở đường dẫn do model đưa.

> **Đây là mô hình để hiểu, không phải cách API hay Claude Code nạp skill.** Claude Code đưa `SKILL.md` từ đĩa vào hội thoại; trên API, Claude đọc file đó bằng bash trong container.

Kết quả ở mock mode có một điều đáng chú ý: với ba skill nhỏ, nạp dần **tốn token hơn** nạp hết, vì định nghĩa tool và các lượt gọi cũng là token. Lợi ích chỉ rõ khi kho lớn lên. Script in cả hai trường hợp. Các con số là ước tính của mock.

## 4. Script đi kèm

Mã nhãn `SX03-20260231-01` có đúng không? Nhìn thì đẹp, nhưng tháng 2 không có ngày 31. Code trả lời câu này giống hệt nhau ở mọi lần chạy. Model đọc bằng mắt thì không chắc như vậy.

Khi Claude **chạy** một script, chỉ output vào ngữ cảnh; mã nguồn ở lại trên đĩa. Script 04 cho thấy điều đó với [`kiem_nhan.py`](data/skill_mau/phieu-lay-mau/scripts/kiem_nhan.py).

Script cho skill cần viết khác script cho người:

- **Tự xử lý lỗi, và nói cách sửa.** Claude chỉ có dòng output để sửa. "Lỗi nhãn" thì vô ích. "Sửa `sx03` thành `SX03`" thì sửa được ngay.
- **Có mã thoát rõ.** 0 là đúng, khác 0 là sai.
- **Ghi rõ thư viện cần có**, trong `SKILL.md` hoặc trường `compatibility`. Container chạy skill của Claude API **không có mạng và không cài thêm gói lúc chạy**; Python ở đó là 3.11, danh sách gói có sẵn ở docs [Code execution](https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool). `kiem_nhan.py` chỉ dùng thư viện chuẩn.
- **Viết đường dẫn bằng `/`**, kể cả trên Windows.
- **Nói rõ "chạy" hay "đọc".** "Chạy `scripts/kiem_nhan.py`" khác với "Xem thuật toán trong `scripts/kiem_nhan.py`".

Đường dẫn trong `SKILL.md` tính từ thư mục skill. Ở Claude Code, lệnh chạy từ thư mục làm việc của phiên, nên docs có biến `${CLAUDE_SKILL_DIR}` trỏ tới thư mục skill. Biến này là phần riêng của Claude Code, vì vậy skill mẫu không dùng nó.

## 5. Chạy ở đâu, tin tới đâu

### Cùng một skill, ba nơi

| | Claude Code | Agent SDK (module 09) | Claude API |
|---|---|---|---|
| Skill đến từ | `~/.claude/skills/<tên>/` (cá nhân), `.claude/skills/<tên>/` (dự án) | Cùng các thư mục đó, qua `setting_sources` | Tải lên bằng Skills API, rồi khai trong `container` |
| Ai dùng được | Bạn, hoặc mọi người mở repo | Như bên trái | **Cả workspace** |
| Mạng | Như mọi chương trình khác trên máy bạn | Như bên trái: SDK chạy Claude Code như một process con | Không có |
| Lưu ý | Skill cá nhân thắng skill dự án cùng tên | `setting_sources=[]` thì không nạp skill cá nhân và dự án. Có truyền `tools` thì phải có `"Skill"` | Tối đa 20 skill mỗi request, mỗi lần tải lên dưới 30 MB |

Skill **không tự đồng bộ** giữa các nơi. Sửa trong Claude Code thì bản trên API vẫn cũ.

`options_co_ban()` ở module 09 đặt cả `tools=[]` lẫn `setting_sources=[]`, nên agent đó không dùng được skill nào của bạn. Muốn có skill dự án: `setting_sources=["project"]`, và thêm `"Skill"` cùng các tool skill cần vào `tools`. Mock Agent SDK của repo không biết skill, nên phần này chỉ có mô tả.

Với API, request cần hai thứ: danh sách skill trong `container` và tool chạy code.

```python
yeu_cau = {
    "model": "claude-haiku-5-5",
    "max_tokens": 1024,
    "container": {"skills": [{"type": "custom", "skill_id": "skill_...", "version": "skver_..."}]},
    "tools": [{"type": "code_execution_20250825", "name": "code_execution"}],
    "messages": [{"role": "user", "content": "Lập phiếu lấy mẫu cho điểm SX03."}],
}
```

Khi chạy thật cho người dùng, ghi một `version` cụ thể. Để `"latest"` thì ai trong workspace tải bản mới lên cũng đổi ngay hành vi ứng dụng của bạn. Repo chưa chạy đoạn này: `claude_vi` không kiểm `container`, và mock không nạp skill. Cách tải lên và phần còn lại: [docs Skills với API](https://platform.claude.com/docs/en/build-with-claude/skills-guide). Ở đó cũng có bốn skill dựng sẵn cho PowerPoint, Excel, Word và PDF.

### `allowed-tools` là duyệt trước, không phải giới hạn

Trong Claude Code, `allowed-tools: Read` nghĩa là "dùng `Read` không cần hỏi". Các tool khác **vẫn gọi được**, theo quyền sẵn có của bạn. Giống hệt `allowed_tools` ở module 09. Muốn chặn thì dùng `disallowed-tools` (riêng của Claude Code) hoặc luật deny.

Hệ quả: skill trong một repo lạ có thể **tự cấp quyền rộng cho mình**. Docs ghi rằng Claude Code áp dụng `allowed-tools` của skill dự án cả khi chạy `claude -p` trong thư mục bạn chưa từng đánh dấu tin cậy. Đọc trường này trước khi chạy Claude Code trong repo của người khác.

### Rà một skill lạ

Docs khuyên chỉ dùng skill từ nguồn tin được: tự viết, hoặc lấy từ Anthropic. Buộc phải dùng skill khác thì đọc **mọi** file trong đó.

```bash
uv run python modules/12-agent-skills/python/05_ra_soat.py duong/dan/toi/skill
```

Script 05 liệt kê mọi file, kể cả file ẩn, rồi chỉ những chỗ nên đọc trước:

| Dấu hiệu | Vì sao đáng đọc |
|---|---|
| `allowed-tools` rộng, như `Bash` trần | Mọi lệnh shell chạy không cần hỏi |
| Lệnh chèn động: dấu `!` đứng ngay trước một lệnh trong dấu nháy ngược | Claude Code chạy lệnh **trước khi** Claude đọc skill |
| Địa chỉ mạng | Nội dung ở đó đổi được sau khi bạn đã rà |
| Gọi mạng hoặc chạy lệnh trong script | Có khớp với việc skill nói nó làm không? |
| Chú thích HTML, ký tự ẩn | Bạn không thấy, Claude đọc được |

Script 05 **không bao giờ kết luận rằng một skill dùng được**. Nó dò mẫu chữ, nên bỏ sót được. Danh sách trống không chứng minh điều gì.

### Câu thử: viết trước khi sửa skill

Trước khi sửa một skill, viết ít nhất ba câu thử, gồm cả câu **không** nên kích hoạt:

| Câu | Skill `phieu-lay-mau` nên được chọn? |
|---|---|
| "Mai mình đi lấy 4 chai ở điểm SX03, làm phiếu giúp mình." | Có |
| "Chai này ghi SX03-20260231-01, đúng chưa?" | Có |
| "Mẫu độ đục lấy sáng qua còn đo được không?" | Không: việc của `bao-quan-mau` |
| "Viết giúp mình phiếu đề nghị mua hoá chất." | Không: cũng là phiếu, nhưng việc khác |

Chạy từng câu ở một phiên mới, một lần có skill và một lần không, rồi so sánh. Phiên cũ còn giữ những gì bạn vừa nói, nên che mất chỗ thiếu của skill. Cách đo có hệ thống ở module 13.

## Bẫy thường gặp

- **`description` chỉ nói "giúp xử lý mẫu"**, không nói khi nào dùng. Claude không có gì để khớp.
- **Dòng trống hoặc chú thích trước `---`.** Claude Code bỏ qua cả frontmatter mà không báo.
- **Dấu hai chấm trong `description`** không đặt trong ngoặc kép. YAML hỏng.
- **Tưởng `allowed-tools` khoá các tool còn lại.** Nó chỉ duyệt trước.
- **Dùng trường riêng của Claude Code rồi tải skill lên API.** Bị từ chối ngay.
- **Để cả sổ tay trong `SKILL.md`.** Mỗi lần dùng skill là trả token cho cả sổ tay.
- **Viết luật bắt buộc trong skill.** Skill là chỉ dẫn. Luật phải đúng ở mọi lần thì đặt trong hook.
- **Script chỉ in "Lỗi".** Claude không biết sửa gì.
- **Link ra ngoài thư mục skill.** Chép sang máy khác hay tải lên API là link hỏng.
- **Cài skill chưa đọc script bên trong.**

## Điều gì đã thay đổi ở model 5.x

Skill không gắn với một model. Docs ghi mọi model đều dùng được. Những thay đổi liên quan tới module này:

| Trước đây | Bây giờ |
|---|---|
| Skill là định dạng của riêng Claude (10/2025) | Chuẩn mở, công bố 18/12/2025 tại agentskills.io |
| Claude Code: lệnh riêng trong `.claude/commands/` | Đã gộp vào skill. File cũ vẫn chạy; skill thêm được file kèm |
| Skills API cần header beta `skills-2025-10-02` | Hết beta, không cần header. Gửi header cũ vẫn chạy và nhận response dạng cũ |
| `DELETE` một skill trên API trả 400 khi còn phiên bản | Không có header beta: xoá luôn mọi phiên bản |

Docs khuyên thử skill với mọi model bạn định dùng: chỉ dẫn vừa đủ cho Opus có thể còn thiếu với Haiku.

## Bài tập

| Bài | Việc | Chấm |
|---|---|---|
| [`bai1_doc_frontmatter.py`](exercises/bai1_doc_frontmatter.py) | Tách YAML và thân của `SKILL.md` | `---` không ở dòng đầu, thiếu `---` đóng, YAML hỏng, YAML là danh sách, xuống dòng kiểu Windows, BOM |
| [`bai2_kiem_skill.py`](exercises/bai2_kiem_skill.py) | Bộ kiểm một thư mục skill, hai mức lỗi và cảnh báo. Làm sau bài 1 | tên sai, tên khác thư mục, mô tả rỗng hay quá dài, link hỏng, link ra ngoài; skill mẫu không có lỗi |
| [`bai3_kiem_nhan.py`](exercises/bai3_kiem_nhan.py) | Script của skill: kiểm mã nhãn chai mẫu | nhãn đúng thoát 0; 31/02 và 29/02 năm thường thoát khác 0, kèm cách sửa |

```bash
CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/12-agent-skills -q   # chấm bài của bạn
CLAUDE_MOCK=1 uv run pytest modules/12-agent-skills -q                  # chấm lời giải
```

Lời giải trong [`solutions/`](solutions/). Câu hỏi ôn tập: [quiz.md](quiz.md).

## Tiếp theo

Module 13 (Evals) trả lời câu hỏi còn bỏ ngỏ ở đây: làm sao đo được skill có giúp ích. Nguồn của module này: [references.md](references.md).
