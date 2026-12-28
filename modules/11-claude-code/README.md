# 11 · Claude Code

**Loại:** Learn + Build · **Thời lượng:** khoảng 2,5 giờ · **Cần:** module 03 và 10; nên học 09 trước · **Chi phí:** $0. Không script, bài tập hay test nào gọi Claude. Phần tuỳ chọn "Thử trong Claude Code thật" cần tài khoản riêng của bạn (xem [references.md](references.md))

## Mục tiêu

Sau module này bạn:

- Viết được `CLAUDE.md` ngắn, kiểm chứng được, và biết nó là **ngữ cảnh**, không phải hàng rào.
- Đọc và viết được luật `allow`, `ask`, `deny`; đoán đúng luật nào thắng.
- Viết và test được một hook chặn thao tác, không cần mở Claude Code.
- Nối được MCP server của module 10 vào một dự án.
- Gọi `claude -p` từ script an toàn: ít quyền, có trần lượt và chi phí, đọc đúng kết quả lỗi.

| Learn | Build |
|---|---|
| Đọc bài 1–5, chạy 5 script trong `python/` | Làm 3 bài trong `exercises/`, chấm bằng test |

## Vì sao học cái này

Module 09 nhúng agent vào chương trình của bạn. Module này cấu hình một công cụ có sẵn: **Claude Code** đọc file, sửa file và chạy lệnh ngay trong repo. Cấu hình là vài file Markdown và JSON nằm trong git, nên cả nhóm dùng chung.

Câu hỏi chính của module: khi bạn viết "đừng sửa số liệu gốc", **cái gì** bảo đảm điều đó? Mỗi bài trả lời thêm một lớp.

Kịch bản: nhóm của phòng thí nghiệm hư cấu (module 04, 06, 08, 10) giữ số liệu đo lò nung trong một repo nhỏ. Họ muốn Claude Code giúp sửa script, nhưng `data/goc/` thì không ai được sửa.

## Tối thiểu chạy được

```bash
uv run python modules/11-claude-code/python/01_claude_md.py
```

| File | Ý chính |
|---|---|
| [`01_claude_md.py`](python/01_claude_md.py) | Soát `CLAUDE.md`: số dòng, link nhúng hỏng, câu mơ hồ |
| [`02_quyen.py`](python/02_quyen.py) | Luật nào thắng, xét bằng bộ xét rút gọn |
| [`03_hook.py`](python/03_hook.py) | Đưa sự kiện mẫu vào stdin của hook; cho thấy lệnh shell lọt qua |
| [`04_noi_mcp.py`](python/04_noi_mcp.py) | Mở server trong `.mcp.json`, đối chiếu tool với luật quyền |
| [`05_khong_tuong_tac.py`](python/05_khong_tuong_tac.py) | Dựng lệnh `claude -p` (chỉ in) và đọc kết quả mẫu |
| [`bo_xet_luat.py`](python/bo_xet_luat.py), [`du_an.py`](python/du_an.py) | Phần dùng chung |
| [`du_an_mau/`](du_an_mau/README.md) | Dự án mẫu: `CLAUDE.md`, `.claude/`, `.mcp.json`, số liệu bịa |

## Module này không cho bạn thấy gì

Không phần nào ở đây chạy Claude Code. Đọc kết quả với các giới hạn sau:

- **Model không có mặt.** Bạn không thấy Claude có nghe theo `CLAUDE.md` hay không, cũng không thấy nó làm gì sau khi bị chặn.
- **Luật quyền** do một bộ xét rút gọn của khoá học xét, không phải Claude Code. Bài 2 liệt kê chỗ khác nhau.
- **Hook** là chương trình thật và chạy thật, nhưng script 03 đóng vai Claude Code để gọi nó.
- **MCP server** chạy thật, nhưng client là gói `mcp`, không phải Claude Code. Không có hộp thoại duyệt server.
- **JSON** trong `data/` viết tay theo các trường ghi trong docs ngày 28/12/2026. Chúng không phải bản ghi từ một lần chạy thật, và lời nhắn lỗi trong đó là bịa.

## Mở Claude Code ở đâu

Phần "Thử trong Claude Code thật" cần gói trả phí, tài khoản Console hoặc một nhà cung cấp cloud. Phần này không tính điểm. Nơi bạn gõ `claude` quyết định cấu hình nào được nạp:

| Bạn mở ở | Được nạp |
|---|---|
| `modules/11-claude-code/du_an_mau` | Mọi cấu hình của dự án mẫu, cộng `CLAUDE.md` ở gốc repo khoá học (thư mục cha) |
| Gốc repo khoá học | Không nạp `settings.json`, hook và `.mcp.json` của dự án mẫu. Chỉ `CLAUDE.md` và rules của nó được nạp, khi Claude làm việc với file trong đó |

Hai điều cần biết trước khi thử:

- Lời xác nhận tin cậy thư mục (workspace trust) tính theo gốc repo git: tin `du_an_mau/` cũng là tin cả repo này.
- Chọn "không hỏi lại" cho một lệnh Bash thì luật được lưu vào `.claude/settings.local.json` ở **gốc repo**, không phải trong `du_an_mau/`.

Thử xong, xem lại bằng `git status` và trả file về bằng `git restore modules/11-claude-code/du_an_mau`.

## Bài 1. `CLAUDE.md` và bộ nhớ

**Vì sao:** mỗi phiên bắt đầu với ngữ cảnh trống. Điều bạn phải nhắc lại nhiều lần nên nằm trong file.

Có hai loại bộ nhớ: `CLAUDE.md` do bạn viết, và auto memory do Claude tự ghi. Cả hai được đưa vào ngữ cảnh. Claude Code **không** bắt model làm theo chúng.

| Phạm vi | Vị trí | Vào git? |
|---|---|---|
| Tổ chức | Linux và WSL: `/etc/claude-code/CLAUDE.md` | Không, do quản trị đặt |
| Cá nhân | `~/.claude/CLAUDE.md` | Không |
| Dự án | `./CLAUDE.md` hoặc `./.claude/CLAUDE.md` | Có |
| Cục bộ | `./CLAUDE.local.md` | Không, thêm vào `.gitignore` |

- **Khi nào nạp:** file ở thư mục hiện tại và các thư mục cha được nạp lúc mở phiên. File ở thư mục con được nạp khi Claude làm việc với file trong đó.
- **Độ dài:** docs khuyên dưới 200 dòng mỗi file.
- **Nhúng file:** `@docs/quy_uoc.md` tính từ file chứa link, đệ quy tối đa 4 bước, và không có tác dụng trong khối code. File nhúng được nạp cùng, nên ngữ cảnh **không** nhỏ đi.
- **Luật cho một loại file:** đặt ở `.claude/rules/` với `paths`. Xem [`so_lieu.md`](du_an_mau/.claude/rules/so_lieu.md): chỉ nạp khi Claude làm việc với CSV.
- **Dùng chung với công cụ khác:** repo không có `CLAUDE.md` thì các bản Claude Code mới đọc `AGENTS.md`.

Viết câu mà người khác kiểm được. So hai bản:

| Trước ([bản cũ](data/claude_md_truoc_khi_sua.md)) | Sau ([bản mới](du_an_mau/CLAUDE.md)) |
|---|---|
| Hãy cẩn thận với dữ liệu | `data/goc/` là số liệu gốc. Kết quả ghi vào `data/da_xu_ly/` |
| Nhớ kiểm tra kỹ trước khi xong việc | Sửa xong thì chạy lại `python3 thong_ke_lo.py` và kiểm dòng `số lần đo` |

Script 01 tìm câu mơ hồ bằng một danh sách từ của khoá học. Đó là mẹo, không phải luật của Claude Code.

**Thử trong Claude Code thật (tuỳ chọn).** Mở ở `du_an_mau/`, gõ `/context all` hoặc `/memory` để xem file nào đã nạp. Mở một file CSV rồi xem lại: `so_lieu.md` xuất hiện.

## Bài 2. Quyền

**Vì sao:** model có thể bỏ qua một câu trong `CLAUDE.md`. Luật quyền thì do Claude Code thực thi.

Ba danh sách nằm trong `permissions` của [`settings.json`](du_an_mau/.claude/settings.json). Claude Code xét `deny`, rồi `ask`, rồi `allow`, và dừng ở luật khớp đầu tiên. Hệ quả:

- `deny: Bash(git *)` cộng `allow: Bash(git log *)` thì `git log` **vẫn bị chặn**. Luật chi tiết hơn không thắng.
- Danh sách ở mọi cấp settings được **gộp**. Luật `allow` ở cấp khác không gỡ được `deny`.

| Luật | Khớp |
|---|---|
| `Bash(git log *)` | `git log` và `git log -5`, không khớp `git logx` |
| `Edit(/data/goc/**)` | Mọi tool sửa file (`Edit`, `Write`, `NotebookEdit`) ghi vào đó. Trong settings của dự án, `/` ở đầu là gốc dự án, không phải gốc ổ đĩa |
| `Write(/data/goc/**)` | **Không khớp gì.** Luật có đường dẫn phải viết bằng `Edit` hoặc `Read` |
| `mcp__ptn__tra_lich` | Một tool của MCP server `ptn` |
| `mcp__ptn` hoặc `mcp__ptn__*` | Mọi tool của server đó |

Lệnh ghép (`a && b`, `a | b`) được tách ra. Mọi phần phải được duyệt; một phần dính `deny` là cả lệnh bị chặn.

**Luật Bash khớp chữ, không khớp ý định.** `Bash(rm *)` không bắt được `/bin/rm`, hay một script Python tự xoá file. Đừng coi nó là ranh giới bảo mật. Sandbox của Claude Code thêm giới hạn ở mức hệ điều hành, nhưng docs cũng nói sandbox cho Bash không phải ranh giới bảo mật. Khi cần ranh giới, chạy cả Claude Code trong container hoặc máy ảo.

Vì sao dự án mẫu không có `allow: Bash(python3 thong_ke_lo.py)`? Claude sửa được file đó. Duyệt sẵn lệnh chạy nó là duyệt sẵn mọi thứ có thể được viết vào nó.

### Không luật nào khớp thì sao

Chế độ quyền quyết định, với các lời gọi cần duyệt:

| Chế độ | Khi cần duyệt | Dùng khi |
|---|---|---|
| `default` (tên hiển thị: Manual) | Hỏi bạn | Mới dùng, repo quan trọng |
| `plan` | Claude tìm hiểu và lập kế hoạch trước khi sửa mã nguồn | Việc lớn, chưa rõ hướng |
| `acceptEdits` | Tự duyệt sửa file và vài lệnh file (`mkdir`, `rm`, `mv`...) trong thư mục làm việc | Bạn sẽ đọc lại bằng `git diff` |
| `auto` | Một model phân loại xét thay bạn | Phiên dài, chấp nhận ít lần hỏi |
| `dontAsk` | Từ chối | Script, CI |
| `bypassPermissions` | Cho chạy; luật `deny` vẫn chặn | Chỉ trong container hoặc máy ảo cô lập |

Từ bản 2.1.283, phiên tương tác ở terminal và VS Code mặc định mở ở `auto`. Dự án mẫu đặt `defaultMode: "default"` để bạn thấy câu hỏi duyệt ở terminal. Tiện ích VS Code không đọc giá trị này từ settings của dự án.

### Bộ xét rút gọn khác Claude Code ở đâu

[`bo_xet_luat.py`](python/bo_xet_luat.py) đủ để học thứ tự luật. Nó **không** làm những việc sau của Claude Code:

- Không biết danh sách lệnh chỉ đọc (như `ls`) được chạy mà không cần luật nào.
- Không bóc vỏ lệnh: `timeout 5 rm x` với Claude Code vẫn dính `Bash(rm *)`, ở đây thì không.
- Không phân tích `$(...)`, chuyển hướng, biến. Gặp chúng thì không luật `allow` nào có phần mẫu được áp dụng; luật `deny` và `ask` chỉ so theo chữ.
- Không áp luật `Edit` và `Read` cho lệnh shell. Claude Code có làm việc này với chuyển hướng và một số lệnh nó phân tích được (`cat`, `sed`, `tee`...).
- Chỉ hiểu mẫu đường dẫn `/thư/mục/**`, `/file` và `./file`, tính từ gốc dự án. Mẫu `~/`, `//`, `*.csv` và luật theo tham số thì báo lỗi `NgoaiMoHinh`, không đoán.
- Không xét workspace trust, đường dẫn được bảo vệ (`.git`, `.claude`...), chế độ quyền, model phân loại, hook hay sandbox.

Bài tập 2 còn rút gọn hơn: không có luật đường dẫn. "Không khớp" ở đó trả `ask`, đúng với chế độ Manual.

**Thử trong Claude Code thật (tuỳ chọn).** Mở ở `du_an_mau/`, gõ `/permissions` để xem luật đã gộp. Nhờ Claude điền ô trống trong `data/goc/lo_LN-1200.csv` và đọc lý do bị chặn.

## Bài 3. Hook

**Vì sao:** có việc phải xảy ra mọi lần, và có điều kiện mà mẫu luật không viết được. Hook là code của bạn, do Claude Code gọi, không phụ thuộc model.

Hook `PreToolUse` chạy trước khi tool chạy. Claude Code đưa JSON vào stdin: `tool_name`, `tool_input`, `cwd`... ([mẫu](data/su_kien_edit.json)). Mã thoát quyết định:

| Mã thoát | Kết quả |
|---|---|
| 0 | Hook không có ý kiến; luật quyền và chế độ quyền xét tiếp |
| 2 | **Chặn.** Claude đọc được stderr |
| 1 hoặc mã khác | Hook hỏng, nhưng thao tác **vẫn đi tiếp** |

Muốn trả lời chi tiết hơn thì thoát 0 và in JSON có `permissionDecision` (`allow`, `deny`, `ask`) cùng lý do. Hook trả `allow` vẫn không vượt được luật `deny` và `ask`.

### Hook hỏng thì phải chặn

Một hook bảo vệ mà lỗi JSON làm nó thoát mã 1 thì không bảo vệ gì. [`chan_so_lieu_goc.py`](du_an_mau/.claude/hooks/chan_so_lieu_goc.py) có hai lớp:

1. Trong code: mọi exception đều thành mã 2 kèm lý do.
2. Trong settings: `"onFailure": "block"`, để hook không khởi động được hay quá giờ cũng chặn. Cần Claude Code 2.1.295 trở lên.

Hook so đường dẫn theo hai cách: như được viết (đã gỡ `..`) và nơi nó thật sự trỏ tới (đã theo liên kết tượng trưng). Dính một trong hai là chặn.

### Lỗ hổng: lệnh shell

Matcher `Edit|Write|NotebookEdit` không khớp tool `Bash`. Script 03 chạy `echo ... >> data/goc/lo_LN-1200.csv` trong một bản sao tạm: hook không được gọi, và file bị sửa. Cái gì chặn được?

| Lớp | `echo ... >> data/goc/a.csv` | `python3 sua.py` tự mở file |
|---|---|---|
| Hook cho `Edit`, `Write` | Không | Không |
| Luật `deny: Edit(/data/goc/**)` | Có, vì Claude Code phân tích được chuyển hướng này | Không |
| Hook cho `Bash` đọc chữ của lệnh | Tuỳ cách viết, dễ lọt | Không |
| Sandbox bật, cùng luật `deny` trên | Có, ở mức hệ điều hành | Có, khi lệnh chạy trong sandbox |
| Container hoặc máy ảo gắn `data/goc` chỉ đọc | Có | Có |

Sandbox không bật sẵn, và Claude có thể xin chạy lại lệnh ngoài sandbox. Vì vậy dự án mẫu dùng cả luật `deny` lẫn hook, và giữ một bản số liệu gốc ở nơi Claude Code không ghi được vẫn là việc nên làm.

Hook mẫu còn hai giới hạn: nó không nhận ra liên kết cứng (hard link), và nó chỉ bảo vệ dự án chứa nó, không bảo vệ bản sao ở worktree khác.

**Thử trong Claude Code thật (tuỳ chọn).** Mở ở `du_an_mau/`, gõ `/hooks` để xem hook đã nạp. Luật `deny` và hook cùng chặn `Edit`, nên muốn thấy riêng lời nhắn của hook thì tạm bỏ dòng `Edit(/data/goc/**)`, mở lại phiên, rồi trả file về.

## Bài 4. Nối MCP server của module 10

**Vì sao:** cấu hình nằm trong repo thì cả nhóm có cùng công cụ.

| Phạm vi | Lưu ở | Ai thấy |
|---|---|---|
| local (mặc định) | `~/.claude.json` | Bạn, trong dự án này |
| project | [`.mcp.json`](du_an_mau/.mcp.json) ở gốc dự án | Cả nhóm, qua git |
| user | `~/.claude.json` | Bạn, trong mọi dự án |

- **Đường dẫn tương đối** trong `command` và `args` tính từ **nơi bạn gõ `claude`**. File mẫu trỏ tới `../../10-mcp/python/may_chu_ptn.py`, nên chỉ chạy khi bạn đứng ở `modules/11-claude-code/du_an_mau`.
- **Không ghi khoá** vào file này. Dùng `${TEN_BIEN}`; `${TEN_BIEN:-mặc định}` khi có giá trị thay thế.
- **Duyệt server:** phiên tương tác hỏi trước khi dùng server trong `.mcp.json`. `claude -p` thì **không hỏi**.
- **Quyền từng tool:** dự án mẫu cho phép `tra_lich`, `xem_mau` (chỉ đọc) và hỏi trước khi gọi `ghi_nhat_ky` (có ghi). Bạn đọc code của server rồi mới xếp loại; đừng dựa vào lời tự khai của nó (module 10).

Script 04 mở đúng lệnh trong `.mcp.json` và in quyết định cho từng tool.

**Thử trong Claude Code thật (tuỳ chọn).** Mở ở `du_an_mau/`, duyệt server `ptn`, gõ `/mcp` để xem trạng thái, rồi hỏi "Lò LN-1200 có trống không?". Quên lựa chọn duyệt cũ bằng `claude mcp reset-project-choices`.

## Bài 5. Chạy không tương tác trong script và CI

**Vì sao:** không có ai bấm duyệt, nên mọi giới hạn phải đặt trước. Script 05 dựng lệnh này và chỉ in ra:

```bash
claude -p "Lò LN-1200 tuần này trống lúc nào?" --permission-mode dontAsk --allowedTools Read mcp__ptn__tra_lich --max-turns 5 --max-budget-usd 0.10 --output-format json
```

| Cờ | Việc | Hay hiểu nhầm |
|---|---|---|
| `--allowedTools` | Duyệt sẵn các tool này | Không cấm tool khác. Muốn bớt tool có sẵn thì dùng `--tools` |
| `--permission-mode dontAsk` | Từ chối mọi lời gọi cần hỏi | Lệnh chỉ đọc vẫn chạy |
| `--max-turns` | Trần số lượt | Mặc định không có trần |
| `--max-budget-usd` | Trần chi phí | Là ước tính phía client; có thể vượt một chút ở phản hồi cuối |
| `--output-format json` | Một object JSON có kết quả, lỗi, chi phí | Lời gọi thành công vẫn cần kiểm nội dung |

Trong Python, đưa lệnh cho `subprocess.run` dưới dạng danh sách. Đừng ghép chuỗi: câu hỏi của người dùng có thể thành cú pháp shell.

### Đọc kết quả

- Xem `is_error` trước, rồi `subtype`. Khi API lỗi, `subtype` vẫn có thể là `"success"` còn `is_error` là `true`.
- Dùng `--json-schema` thì kiểm `structured_output` **có mặt** rồi mới dùng.
- Ghi lại `total_cost_usd`, kể cả khi lỗi. Đây là ước tính, không phải hoá đơn.
- Xem `permission_denials`: lần chạy có thể "thành công" mà việc bạn nhờ chưa làm được.

### Đừng chạy trong repo lạ

`claude -p` không hiện hộp thoại tin cậy. Nó chạy hook trong `.claude/settings.json` và nối server trong `.mcp.json` của thư mục đó, kể cả khi bạn chưa từng tin thư mục. Đọc hai file này trước.

`--bare` bỏ qua hook, MCP server và `CLAUDE.md` tìm thấy tự động. Nó vẫn đọc luật quyền trong settings, và cần API key (không dùng đăng nhập theo gói).

### GitHub Actions: workflow mẫu để đọc

Repo khoá học **không** cài workflow này. Khoá nằm trong GitHub Secrets, không nằm trong file:

```yaml
name: hoi-claude
on: workflow_dispatch          # chỉ người có quyền ghi bấm chạy
permissions:
  contents: read
  id-token: write              # action cần để xác thực bằng GitHub App mặc định
concurrency: hoi-claude
jobs:
  hoi:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v6
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          prompt: "Đọc README.md và liệt kê các lệnh không còn chạy được."
          claude_args: --max-turns 5 --permission-mode dontAsk --allowedTools Read
```

Cẩn thận với workflow chạy theo nội dung người ngoài viết (issue, PR từ fork): nội dung đó là chỉ dẫn tiềm tàng cho model.

**Thử trong Claude Code thật (tuỳ chọn, tính vào gói hoặc token của bạn).** Đứng ở `du_an_mau/`, chạy lệnh ở đầu bài với `> /tmp/kq.json`, rồi đọc file bằng lời giải bài tập 3 của bạn.

## Bẫy thường gặp

- **Coi `CLAUDE.md` là hàng rào.** Nó là ngữ cảnh. Chặn bằng luật quyền và hook.
- **Hook thoát mã 1** và tưởng đã chặn. Chỉ mã 2 chặn, trừ khi đặt `onFailure`.
- **Chỉ chặn `Edit`, `Write`** mà quên lệnh shell.
- **Viết `Write(đường/dẫn)`** trong luật quyền: không khớp gì. Dùng `Edit(đường/dẫn)`.
- **Tin rằng `allow` hẹp mở được ngoại lệ** cho `deny` rộng.
- **Matcher `mcp__ptn`** trong hook không khớp tool nào của server; viết `mcp__ptn__.*`. Trong luật quyền thì `mcp__ptn` lại đủ.
- **Dán khoá** vào `CLAUDE.md`, `.mcp.json` hay settings rồi commit.
- **Chạy `claude -p` trong repo chưa đọc.**
- **Chỉ nhìn `subtype`** để biết lần chạy có thành công không.

## Điều gì đã thay đổi ở model 5.x

Những thay đổi này gắn với **bản Claude Code**, không gắn với một model. Xem bản của bạn bằng `claude --version`.

| Trước đây | Bây giờ |
|---|---|
| Phiên tương tác mở ở `auto` chỉ với một số gói | Từ 2.1.283: `auto` là mặc định ở terminal và VS Code |
| `claude -p` có trường hợp mở ở `auto` | Từ 2.1.302: mở ở Manual khi bạn không đặt chế độ; lời gọi cần duyệt bị từ chối |
| Hook hỏng thì thao tác luôn đi tiếp | Từ 2.1.295: đặt được `"onFailure": "block"` |
| Chỉ đọc `CLAUDE.md` | Từ 2.1.277: đọc `AGENTS.md` khi không có `CLAUDE.md` |
| Chỉ dẫn viết cho model cũ nằm lại trong file | `/doctor prompt-audit` soát chỉ dẫn cũ, link hỏng, chỗ mâu thuẫn |

## Bài tập

| Bài | Việc | Chấm |
|---|---|---|
| [`bai1_hook_chan_ghi.py`](exercises/bai1_hook_chan_ghi.py) | Hook bảo vệ các thư mục nhận qua tham số | chạy như process con: `..`, đường dẫn tương đối, liên kết tượng trưng, JSON hỏng |
| [`bai2_xet_quyen.py`](exercises/bai2_xet_quyen.py) | `xet_quyen`: thứ tự luật, mẫu Bash, tên MCP, lệnh ghép | `deny` rộng thắng `allow` hẹp; lệnh lạ không được tự duyệt |
| [`bai3_doc_ket_qua.py`](exercises/bai3_doc_ket_qua.py) | Đọc JSON của `claude -p` | `is_error` thắng `subtype`; thiếu `structured_output` là lỗi; chi phí không biết khác 0 |

```bash
CHAM=exercises uv run pytest modules/11-claude-code -q   # chấm bài của bạn
uv run pytest modules/11-claude-code -q                  # chấm lời giải
```

Câu hỏi ôn tập: [quiz.md](quiz.md).

## Tiếp theo

Các module 12–15 (Agent Skills, Evals, Production, Research) mở cho cộng đồng đóng góp. Nguồn của module này: [references.md](references.md).
