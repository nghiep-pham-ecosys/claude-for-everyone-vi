# Quiz · Module 11

**1.** `CLAUDE.md` ghi "không sửa `data/goc/`". Điều gì bảo đảm Claude không sửa?

- A. Claude Code chặn mọi thao tác trái với `CLAUDE.md`
- B. Không gì cả: đó là ngữ cảnh, model có thể bỏ qua
- C. Bảo đảm, miễn là viết in hoa

<details><summary>Đáp án</summary>

**B.** Muốn chặn thì dùng luật quyền hoặc hook. `CLAUDE.md` giúp Claude hiểu vì sao và làm đúng ngay từ đầu.
</details>

**2.** Bạn tách `CLAUDE.md` 400 dòng thành 4 file và nhúng lại bằng `@`. Ngữ cảnh thay đổi thế nào?

- A. Nhỏ đi bốn lần
- B. Gần như không đổi: file nhúng được nạp cùng
- C. Bằng 0 cho tới khi Claude cần

<details><summary>Đáp án</summary>

**B.** Muốn chỉ nạp khi cần thì đặt luật ở `.claude/rules/` với `paths`, hoặc `CLAUDE.md` trong thư mục con.
</details>

**3.** Settings có `deny: Bash(git *)` và `allow: Bash(git log *)`. Claude gọi `git log -5`. Kết quả?

- A. Chạy, vì luật `allow` chi tiết hơn
- B. Hỏi bạn, vì hai luật mâu thuẫn
- C. Bị chặn

<details><summary>Đáp án</summary>

**C.** Thứ tự là `deny`, `ask`, `allow`; khớp luật đầu tiên thì dừng. Độ chi tiết không đổi thứ tự.
</details>

**4.** Luật nào chặn cả `Edit` lẫn `Write` vào `data/goc/`?

- A. `Edit(/data/goc/**)`
- B. `Write(/data/goc/**)`
- C. `Bash(* data/goc *)`

<details><summary>Đáp án</summary>

**A.** Luật `Edit(...)` áp cho mọi tool sửa file. `Write(đường/dẫn)` không khớp gì.
</details>

**5.** Hook `PreToolUse` gặp JSON hỏng, ném exception và thoát mã 1. Không đặt `onFailure`. Thao tác thế nào?

- A. Bị chặn, vì hook báo lỗi
- B. Vẫn đi tiếp tới bước xét quyền
- C. Claude Code dừng phiên

<details><summary>Đáp án</summary>

**B.** Chỉ mã 2 chặn. Bắt mọi lỗi rồi thoát 2; thêm `"onFailure": "block"` làm lớp thứ hai.
</details>

**6.** Hook có matcher `Edit|Write|NotebookEdit`. Claude chạy `echo 1 >> data/goc/a.csv` bằng tool `Bash`. Hook làm gì?

- A. Chặn, vì file nằm trong `data/goc/`
- B. Không được gọi
- C. Được gọi và thoát mã 1

<details><summary>Đáp án</summary>

**B.** Matcher so tên tool. Luật `deny: Edit(/data/goc/**)` bắt được chuyển hướng này, nhưng không bắt được script Python tự mở file.
</details>

**7.** `.mcp.json` có `args` là đường dẫn tương đối. Nó tính từ đâu?

- A. Thư mục nơi bạn gõ `claude`
- B. Thư mục chứa server
- C. Thư mục cá nhân `~`

<details><summary>Đáp án</summary>

**A.** Vì vậy README nói rõ phải mở Claude Code trong `du_an_mau/`.
</details>

**8.** Bạn chạy `claude -p ... --allowedTools Read`. Tool khác có bị cấm không?

- A. Có, chỉ còn `Read`
- B. Không: cờ này chỉ duyệt sẵn `Read`. Thêm `--permission-mode dontAsk` để từ chối lời gọi cần hỏi
- C. Không, và mọi tool khác cũng được duyệt

<details><summary>Đáp án</summary>

**B.** Muốn bớt tool có sẵn thì dùng `--tools`.
</details>

**9.** Kết quả JSON có `subtype: "success"` và `is_error: true`. Bạn làm gì?

- A. Dùng `result` như câu trả lời
- B. Coi là lỗi
- C. Bỏ qua `is_error`

<details><summary>Đáp án</summary>

**B.** Khi API lỗi, `subtype` vẫn có thể là `success` và `result` chứa chữ của lỗi.
</details>

**10.** Bạn vừa clone một repo lạ và muốn chạy `claude -p "Tóm tắt repo"` trong đó. Rủi ro chính?

- A. Không có, vì `-p` chỉ đọc
- B. `-p` hỏi tin cậy thư mục nên sẽ bị treo
- C. `-p` không hỏi: hook và server trong `.mcp.json` của repo được chạy trên máy bạn

<details><summary>Đáp án</summary>

**C.** Đọc `.claude/settings.json` và `.mcp.json` trước, hoặc chạy trong container.
</details>
