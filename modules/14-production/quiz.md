# Quiz · Module 14

**1.** Ứng dụng nhận 429 với `error_code` là `enforced_spend_limit_reached`. Làm gì?

- A. Chờ theo `retry-after` rồi thử lại
- B. Dừng và báo người phụ trách
- C. Thử lại với backoff dài hơn

<details><summary>Đáp án</summary>

**B.** Đây là trần chi tiêu tháng, không phải tốc độ. Mã này không bao giờ có `retry-after`, và request sẽ thất bại tới đầu tháng sau (giờ UTC) hoặc khi trần được nâng.
</details>

**2.** Bạn tự đặt trần chi tiêu cho workspace trong Console. Khi chạm trần, Messages API trả mã nào?

- A. 402
- B. 429
- C. 400

<details><summary>Đáp án</summary>

**C.** Trần do bạn đặt trả 400 `invalid_request_error`. 402 là vấn đề ở thông tin thanh toán. Vì vậy 400 tăng đột ngột không phải lúc nào cũng là lỗi code.
</details>

**3.** Hàng đợi của bạn thử lại 3 lần, bên trong là SDK với cấu hình mặc định. Máy chủ quá tải liên tục. Mỗi việc gửi tối đa bao nhiêu request?

- A. 3
- B. 5
- C. 9

<details><summary>Đáp án</summary>

**C.** SDK mặc định gửi tối đa 3 request mỗi lời gọi (`max_retries=2`), nhân 3 lần của hàng đợi. Chỉ để một tầng thử lại: đặt `max_retries=0`, hoặc bỏ retry ở hàng đợi.
</details>

**4.** Bạn đặt `timeout=20`, `max_retries=2`. Điều gì vẫn có thể làm SDK 1.17.0 chờ một giờ?

- A. Máy chủ trả 429 kèm `retry-after: 3600`
- B. Ba lần hết giờ liên tiếp
- C. Không gì cả, tối đa là khoảng 61 giây

<details><summary>Đáp án</summary>

**A.** SDK chờ đúng số giây máy chủ đưa. `timeout` chỉ áp cho từng lần thử, không áp cho thời gian ngủ giữa hai lần. Cần một hạn chót cho cả lời gọi.
</details>

**5.** Stream đã hiện nửa câu trả lời thì gặp `overloaded_error`. SDK làm gì?

- A. Tự gửi lại và nối tiếp
- B. Ném `APIStatusError` có `status_code` 200, không thử lại
- C. Kết thúc như bình thường

<details><summary>Đáp án</summary>

**B.** Stream đã mở với HTTP 200, nên code xét `status_code >= 500` sẽ bỏ sót. Đọc `e.type`. Muốn thử lại thì xoá phần chữ đã hiện.
</details>

**6.** Vì sao phải giữ chỗ chi phí **trước** khi gọi, thay vì cộng `usage` sau khi gọi?

- A. Để biết chính xác chi phí
- B. Vì nhiều process có thể cùng thấy "còn tiền" rồi cùng gọi
- C. Vì API yêu cầu

<details><summary>Đáp án</summary>

**B.** Cộng sau khi gọi thì trong lúc chờ, không ai biết khoản đó. Giữ mức tối đa trước, chốt bằng `usage` sau. Việc đọc tổng và ghi khoản mới phải nằm trong một giao dịch.
</details>

**7.** Lúc khởi động, file sổ ngân sách không đọc được. Nên làm gì?

- A. Dừng mọi lời gọi và báo người phụ trách
- B. Tạo sổ mới để dịch vụ chạy tiếp
- C. Bỏ qua sổ trong hôm nay

<details><summary>Đáp án</summary>

**A.** B và C đều đưa số đã tiêu về 0 đúng lúc có sự cố. Lớp bảo vệ hỏng thì phải chặn, không phải mở.
</details>

**8.** Trường nào **không** nên có trong dòng log?

- A. `request_id`
- B. `str(e)` của exception
- C. `stop_reason`

<details><summary>Đáp án</summary>

**B.** Lời nhắn của lỗi có thể chép lại một phần request. Ghi tên lớp, mã HTTP, `error_code` và `request_id` là đủ để tìm lỗi.
</details>

**9.** Bạn lỡ push một khoá API lên GitHub. Việc đầu tiên?

- A. Xoá commit bằng force-push
- B. Đổi repo sang riêng tư
- C. Thu hồi khoá trong Console

<details><summary>Đáp án</summary>

**C.** Khoá đã ra ngoài thì coi như có người đã chép. Thu hồi trước, dọn lịch sử sau.
</details>

**10.** Lớp sàng lọc nội dung trả về `stop_reason: "refusal"`. Xử lý thế nào?

- A. Coi là đáng ngờ, không đưa nội dung vào
- B. Cho qua, vì không có kết luận xấu
- C. Gọi lại tới khi có kết luận

<details><summary>Đáp án</summary>

**A.** Không có kết luận sạch thì không cho qua. Và kể cả khi sàng lọc cho qua, lần chạy đọc nội dung lạ vẫn không nên có tool ghi: sàng lọc cũng bị lừa được.
</details>
