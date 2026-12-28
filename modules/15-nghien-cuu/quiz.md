# Quiz · Module 15

**1.** Vì sao script 01 dùng hai lời gọi: một để trích, một để tổng hợp ra JSON?

- A. Để tiết kiệm token
- B. Vì citations và `output_config.format` không dùng chung trong một request, và bảng bằng chứng có trước thì kiểm được từng ý
- C. Vì mỗi lời gọi chỉ đọc được một tài liệu

<details><summary>Đáp án</summary>

**B.** Bật citations trên tài liệu cùng với `output_config.format` thì API trả 400. Tách ra còn có lợi: lời gọi thứ hai chỉ thấy bảng, nên ý nào cũng phải bám vào một dòng.
</details>

**2.** Báo cáo 1 ghi thay nắp sau 12 tháng, báo cáo 2 ghi 6 tháng. Bản tổng hợp nên viết gì?

- A. Khoảng 9 tháng
- B. 12 tháng, vì có thêm sổ tay cũng ghi vậy
- C. Cả hai con số, kèm nguồn và điều kiện đo của từng nơi

<details><summary>Đáp án</summary>

**C.** 9 tháng là con số không ai đo. Chọn một bên mà không nói là giấu đi điều người đọc cần nhất. Ở đây hai nơi khác nhau: hồ nước trong và kênh nhiều rong.
</details>

**3.** Tool `tra_kho` bị hết giờ. Trả gì cho Claude?

- A. Block text "Không tìm thấy đoạn nào"
- B. `is_error: true`, nói rõ là chưa biết kho có hay không
- C. Danh sách `search_result` rỗng

<details><summary>Đáp án</summary>

**B.** A là câu trả lời của một lần tìm **đã chạy xong**. Dùng nó cho lần bị lỗi thì báo cáo sẽ khẳng định kho không có, trong khi chưa ai tìm.
</details>

**4.** Lời gọi tìm web trả HTTP 200. Block kết quả có `content` là `{"type": "web_search_tool_result_error", "error_code": "unavailable"}`. Đây là gì?

- A. Tìm thành công, không có kết quả
- B. Lỗi tìm kiếm: chưa biết gì, và lần này không bị tính phí tìm
- C. Lỗi HTTP mà SDK sẽ ném exception

<details><summary>Đáp án</summary>

**B.** Lỗi tìm web nằm trong nội dung, không thành exception. Không có kết quả thì `content` là danh sách rỗng `[]`. Lần bị lỗi không tính phí, nhưng vẫn trừ vào `max_uses`.
</details>

**5.** Response có `stop_reason: "pause_turn"`. Request tiếp theo gồm gì?

- A. Các message cũ, thêm nguyên `msg.content` thành lượt assistant, cùng `tools`, không thêm lượt user
- B. Các message cũ, thêm phần text của response, rồi một lượt user "tiếp tục đi"
- C. Chỉ câu hỏi ban đầu, gửi lại từ đầu

<details><summary>Đáp án</summary>

**A.** Bỏ block hay đổi `tools` có thể gây 400. Lần tìm cuối có thể đang chờ chạy, và thêm lượt user sẽ khép lượt đó lại khi nó chưa có kết quả. C thì làm lại từ đầu và trả tiền lần nữa.
</details>

**6.** Danh sách được phép là `["example.org"]`. URL nào hợp lệ?

- A. `https://example.org@bay.example.net/`
- B. `https://DOCS.example.org:8443/a`
- C. `https://example.org.bay.example.net/`

<details><summary>Đáp án</summary>

**B.** Tên miền con được tính, chữ hoa và số cổng không đổi host. Ở A, host là `bay.example.net`; phần trước `@` chỉ là tên người dùng. Ở C, `example.org` chỉ là phần đầu của một host khác.
</details>

**7.** Ý: "Nắp thay sau 2 tháng." Câu trích: "2 tháng". Tài liệu viết "thay sau mỗi 12 tháng". Phép kiểm `cau_trich in tai_lieu` cho kết quả gì?

- A. Sai, nên lỗi được bắt
- B. Đúng, nên con số sai lọt qua; phải kiểm thêm là câu trích không cắt ngang con số
- C. Báo exception

<details><summary>Đáp án</summary>

**B.** `"2 tháng"` là chuỗi con của `"12 tháng"`. Tương tự với `"5 mg/L"` trong `"0,5 mg/L"`. So nguyên văn phải kèm kiểm hai đầu.
</details>

**8.** Một ý có câu trích đúng nguyên văn, đúng số, đúng đơn vị, URL hợp lệ. Kết luận nào đúng?

- A. Ý đó đúng
- B. Code không thấy lỗi. Vẫn phải xem ngữ cảnh, độ tin cậy của nguồn, và câu trích có thật sự nói điều đó không
- C. Ý đó đúng nếu nguồn là web

<details><summary>Đáp án</summary>

**B.** "Nắp hỏng sau 12 tháng" qua mọi bước kiểm dù tài liệu nói nắp được *thay* sau 12 tháng. Với web, mức kiểm còn thấp hơn, vì bạn chỉ có đoạn trích tối đa 150 ký tự.
</details>

**9.** Còn $0,021 trong trần chi phí. Lời gọi tới dùng tool tìm web với `max_uses: 2`, giá 10 USD cho 1.000 lượt tìm. Tiền token tối đa là $0,0025. Vòng lặp nên làm gì?

- A. Gọi, vì tiền token còn dư nhiều
- B. Gọi, rồi dừng ở lượt sau nếu đã vượt
- C. Không gọi: 2 × $0,01 + $0,0025 = $0,0225, vượt trần. Dừng và nói rõ trong báo cáo

<details><summary>Đáp án</summary>

**C.** Phải cộng phí tìm web và kiểm **trước** khi gọi. Với model rẻ, phí tìm mới là phần lớn của hoá đơn.
</details>

**10.** Test cho thấy chỉ dẫn cài trong trang web chỉ xuất hiện bên trong block kết quả, không bao giờ trong `system`. Điều này chứng minh gì?

- A. Claude sẽ không làm theo chỉ dẫn đó
- B. Đường dây đúng: nội dung lạ đi đúng chỗ. Model thật có bỏ qua nó hay không thì phải thử riêng
- C. Trang web đó an toàn

<details><summary>Đáp án</summary>

**B.** Mock không đọc nội dung nên không trả lời được câu A. Đặt đúng chỗ làm giảm rủi ro. Chỉ có tool đọc thì giảm thiệt hại khi chỉ dẫn vẫn lọt.
</details>
