# Quiz · Module 12

**1.** Phòng thí nghiệm muốn chặn **mọi** lần sửa file kết quả đo gốc trong Claude Code. Dùng gì?

- A. Một skill có câu "không bao giờ sửa file kết quả gốc"
- B. Một hook chặn lời gọi sửa file
- C. Một dòng trong `description`

<details><summary>Đáp án</summary>

**B.** Hook chạy theo sự kiện, không chờ Claude quyết định. Chỉ dẫn trong skill hay `CLAUDE.md` là lời nhờ, không phải bảo đảm.
</details>

**2.** Lúc mới bắt đầu, khi chưa dùng skill nào, Claude thấy gì của các skill?

- A. Tên và mô tả của từng skill
- B. Toàn bộ `SKILL.md`, chưa có file kèm
- C. Không thấy gì cho tới khi người dùng gõ tên skill

<details><summary>Đáp án</summary>

**A.** Đó là tầng 1. Thân `SKILL.md` là tầng 2, file kèm là tầng 3. Trong Claude Code, skill đặt `disable-model-invocation: true` thì cả mô tả cũng không vào ngữ cảnh.
</details>

**3.** Mô tả nào giúp Claude chọn đúng skill nhất?

- A. "Tôi giúp bạn làm việc với mẫu."
- B. "Công cụ mạnh mẽ cho phòng thí nghiệm."
- C. "Lập phiếu lấy mẫu nước mặt và kiểm mã nhãn chai. Dùng khi người dùng cần viết phiếu lấy mẫu hoặc hỏi một nhãn có đúng không."

<details><summary>Đáp án</summary>

**C.** Có việc làm được, có lúc nên dùng, có từ mà người dùng sẽ nói.
</details>

**4.** Bạn để một dòng trống trước `---` đầu tiên của `SKILL.md`. Claude Code làm gì?

- A. Báo lỗi và không nạp skill
- B. Coi cả file là nội dung, nên các trường đã khai không có tác dụng
- C. Tự bỏ dòng trống

<details><summary>Đáp án</summary>

**B.** Claude Code chỉ đọc frontmatter khi `---` là dòng đầu tiên. Không có thông báo lỗi nào ngay trong hội thoại, nên bạn dễ tưởng mô tả vẫn đang dùng được.
</details>

**5.** Skill chạy tốt trong Claude Code, có `argument-hint`. Bạn tải nó lên Claude API. Chuyện gì xảy ra?

- A. API bỏ qua trường lạ
- B. API từ chối: chỉ sáu trường của chuẩn mở được nhận
- C. API đổi trường đó thành `metadata`

<details><summary>Đáp án</summary>

**B.** Sáu trường là `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Bộ kiểm ở bài 2 cảnh báo trước trường hợp này.
</details>

**6.** Một skill trong Claude Code khai `allowed-tools: Read`. Khi skill đang chạy, Claude gọi `Bash` được không?

- A. Không, chỉ `Read` được phép
- B. Có, theo quyền sẵn có của bạn: `allowed-tools` chỉ là duyệt trước
- C. Có, và không cần hỏi

<details><summary>Đáp án</summary>

**B.** Tool không có trong danh sách vẫn đi qua luật quyền như thường. Muốn chặn thì dùng `disallowed-tools` hoặc luật deny.
</details>

**7.** Khi Claude **chạy** `scripts/kiem_nhan.py`, phần nào vào ngữ cảnh?

- A. Mã nguồn và output
- B. Chỉ output
- C. Không phần nào

<details><summary>Đáp án</summary>

**B.** Vì vậy output phải nói được sai gì và sửa thế nào. Nếu `SKILL.md` bảo Claude **đọc** script thì mã nguồn mới vào ngữ cảnh.
</details>

**8.** Script của skill cần tải một gói Python lúc chạy. Skill đó dùng trên Claude API được không?

- A. Được, container tự tải
- B. Không: container không có mạng và không cài thêm gói lúc chạy; chỉ có các gói cài sẵn
- C. Được nếu khai `compatibility: internet`

<details><summary>Đáp án</summary>

**B.** `compatibility` chỉ là lời ghi chú, không cấp thêm khả năng. Viết script bằng thư viện chuẩn, hoặc bằng gói có trong danh sách cài sẵn của docs.
</details>

**9.** Agent của module 09 đặt `setting_sources=[]` và `tools=[]`. Bạn thêm skill vào `.claude/skills/` của dự án. Agent có dùng skill đó không?

- A. Có, skill luôn được nạp
- B. Không: SDK tìm skill dự án qua nguồn `"project"`, và danh sách `tools` phải có `"Skill"`
- C. Có, nếu mô tả đủ rõ

<details><summary>Đáp án</summary>

**B.** Đặt `setting_sources=["project"]` và thêm `"Skill"` cùng các tool skill cần vào `tools`.
</details>

**10.** Bạn chạy `05_ra_soat.py` trên một skill lạ. Mục "Chỗ nên đọc trước" trống. Kết luận nào đúng?

- A. Skill dùng được ngay
- B. Chưa kết luận được gì: script chỉ dò mẫu chữ, bạn vẫn phải đọc mọi file
- C. Skill không có script

<details><summary>Đáp án</summary>

**B.** Một chỉ dẫn xấu viết bằng câu văn bình thường thì không mẫu chữ nào bắt được.
</details>
