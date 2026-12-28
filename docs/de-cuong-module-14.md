# Đề cương module 14 · Đưa ứng dụng Claude vào vận hành

> **Trạng thái (2026-12-28):** Nghiệp đã duyệt, chọn phương án A cho mọi câu hỏi ở cuối trang. Module đã viết: [`modules/14-production/`](../modules/14-production/README.md) (issue #27). Đề cương giữ lại làm hồ sơ; chỗ nào khác thì theo module, vì docs được đọc lại khi viết.

**Loại:** Learn + Build · **Thời lượng dự kiến:** khoảng 3 giờ · **Cần:** module 01, 03, 05, 06, 08; nên học 13 · **Chi phí:** $0 ở mock mode. Chi phí chạy thật tính khi viết module, bằng giá trong [`config/models.yaml`](../config/models.yaml), ghi ngày kiểm trong `references.md`.

## Phạm vi

- **Trong module:** quyết định cho từng loại lỗi; retry và timeout khi có người đang chờ; trần chi phí theo ngày và khi nào chuyển sang batch; log vận hành không lộ dữ liệu; vòng đời của khoá API; phòng thủ nhiều lớp với nội dung không đáng tin.
- **Ngoài module:** hạ tầng cloud, container, giám sát trả phí; đo chất lượng (13); quyền của Claude Code (11).

Module này **không dạy lại** phần đã có:

| Đã học | Phần mới ở module 14 |
|---|---|
| 01: bảng lỗi, retry của SDK, backoff có jitter | Mã lỗi chi tiết, lỗi không nên thử lại dù là 429, timeout, tổng thời gian chờ |
| 06: ước tính chi phí, trần trước mỗi lời gọi, Batch API | Trần cộng dồn qua nhiều lần chạy; quy tắc chọn batch |
| 08: trace JSON của một lần chạy, injection trong `tool_result` | Log dùng lâu dài, che dữ liệu; lớp sàng lọc và bộ thử tấn công |

## Mục tiêu

Sau module này bạn:

- Phân loại một lỗi thành: thử lại, chờ người xử lý, sửa request, hoặc bỏ.
- Đặt retry và timeout sao cho tổng thời gian chờ có giới hạn.
- Chặn chi phí bằng hai lớp: trong code và ở tài khoản.
- Ghi log đủ để tìm lỗi mà không giữ nội dung người dùng.
- Cất, đổi và thu hồi khoá API đúng cách.
- Giảm hậu quả khi nội dung lạ chứa chỉ dẫn xấu.

## Kịch bản xuyên suốt

Trợ lý của **phòng thí nghiệm hư cấu** được đặt lên một máy dùng chung. Ban ngày kỹ thuật viên hỏi và chờ câu trả lời. Ban đêm nó tóm tắt nhật ký ca.

- Dùng lại sổ tay của module 04, tool và `99_ghi_chu_ca_dem.md` (ghi chú có chỉ dẫn cài sẵn) của module 08.
- Mỗi bài thêm một lớp cho cùng hàm `hoi_tro_ly()`. Không có server web: hàm chạy từ dòng lệnh.

## Bài học

| # | Bài | Ý chính | Script dự kiến | Cách học ở $0 |
|---|---|---|---|---|
| 1 | Phân loại lỗi | Mỗi lỗi một quyết định | `01_phan_loai_loi.py` | `MockAnthropic(errors=[...])` |
| 2 | Retry, rate limit, timeout | Giới hạn tổng thời gian chờ | `02_thu_lai.py` | SDK thật với tầng HTTP giả, không ra mạng |
| 3 | Trần chi phí và batch | Hai lớp trần; việc không gấp thì gom | `03_tran_chi_phi.py` | `CLAUDE_MOCK=1`, sổ chi phí ở file tạm |
| 4 | Log | Đủ để tìm lỗi, không giữ nội dung | `04_nhat_ky.py` | `CLAUDE_MOCK=1` |
| 5 | Khoá API | Không ở code, có hạn, đổi được | `05_khoa.py` | Chuỗi giả, không gọi Claude |
| 6 | Nội dung không đáng tin | Nhiều lớp, giả định có lớp thủng | `06_noi_dung_la.py` | `CLAUDE_MOCK=1` với ghi chú của module 08 |

### 1. Phân loại lỗi

- **Vì sao:** "gặp lỗi thì thử lại" làm hỏng thêm khi lỗi nằm ở request hoặc ở hoá đơn.
- Lỗi tạm thời (529, 500, 504, mất kết nối) thì thử lại. Lỗi request, khoá, quyền thì dừng và báo người phụ trách.
- **Không phải 429 nào cũng giống nhau.** `error_code` cho biết đã chạm trần chi tiêu do Anthropic áp cho tổ chức; loại này thử lại trong vài giây là vô ích. Trần do chính bạn đặt thì trả 400.
- HTTP 200 vẫn có thể không dùng được: `stop_reason` là `refusal` hoặc `max_tokens`. Retry không bắt được trường hợp này.
- Luôn ghi `request-id`.

### 2. Retry, rate limit và timeout

- **Vì sao:** nhiều tầng cùng thử lại thì số request nhân lên, và người dùng chờ mãi.
- SDK đã tự thử lại; chỉ **một** tầng nên làm việc này. Lỗi xảy ra giữa stream thì SDK không thử lại.
- Tính trường hợp xấu nhất: số lần thử × timeout + thời gian chờ. Hết ngân sách thời gian thì trả lời "tạm thời không phục vụ được".
- Rate limit tính theo số request và token mỗi phút. Đọc header còn lại để đi chậm trước khi bị chặn; tăng tải dần. Con số cụ thể xem trong Console, không ghi vào bài.
- Script chạy **retry thật của SDK** với một transport giả trong process. Đã thử ngày 28/12/2026 với SDK 1.17.0: hai lần 529 rồi 200 cho ba request; `max_retries=0` cho một; `x-should-retry: false` làm SDK dừng ngay.

### 3. Trần chi phí và khi nào dùng batch

- **Vì sao:** một vòng lặp hỏng chạy ban đêm có thể tiêu hết ngân sách tháng.
- Lớp trong code: sổ chi phí theo ngày, giữ chỗ chi phí tối đa **trước** khi gọi, rồi sửa lại bằng `usage`. Có xử lý khi hai process cùng ghi.
- Lớp ở tài khoản: trần chi tiêu của workspace trong Console. README chỉ đường bấm; không script nào gọi Admin API.
- Quy tắc chọn: có người chờ thì gọi thường; việc đêm thì batch. Kết quả batch có thể hết hạn từng phần, nên phải gửi lại đúng phần thiếu.

### 4. Log

- **Vì sao:** không có log thì không trả lời được "hôm qua sao nó chậm". Log cả prompt thì tạo ra một kho dữ liệu nhạy cảm.
- Ghi: thời gian, tên việc, phiên bản prompt, model, token, chi phí, `stop_reason`, số lần thử, `request-id`, thời lượng. Không ghi nội dung, trừ khi bật tạm và có hạn xoá.
- Che là lớp phụ, không phải lớp chính: bộ lọc mẫu luôn sót.
- Giới thiệu middleware và OpenTelemetry của SDK. Chế độ ghi toàn bộ nội dung chứa cả prompt.

### 5. Khoá API

- **Vì sao:** khoá lộ là người khác tiêu tiền của bạn.
- Không để khoá trong code, frontend, prompt hay log. Mỗi môi trường một khoá, đặt ngày hết hạn, có quy trình đổi: tạo mới, chuyển, kiểm, thu hồi cũ.
- Khoá đã commit thì phải **thu hồi**. Xoá commit không đủ.
- Trên CI và server, Workload Identity Federation dùng token ngắn hạn thay khoá tĩnh. Chỉ giải thích, không có bài thực hành.
- Script chỉ báo "có khoá hay không", không bao giờ in khoá, kể cả vài ký tự đầu.

### 6. Nội dung không đáng tin

- **Vì sao:** tài liệu, email, trang web có thể chứa chỉ dẫn cho Claude. Không có câu prompt nào chặn được tất cả.
- Lớp 1: nội dung lạ chỉ nằm trong `tool_result`, mã hoá JSON, ghi rõ nguồn; `system` nói đó là dữ liệu.
- Lớp 2: ít quyền nhất. Lần chạy đọc nội dung lạ không có tool ghi, hoặc phải có người duyệt.
- Lớp 3: một lời gọi nhỏ sàng lọc kết quả tool trước khi đưa vào. Sàng lọc lỗi hoặc bị từ chối thì coi là đáng ngờ.
- Bộ thử tấn công nhỏ, chạy lại mỗi lần đổi prompt. Test kiểm **hậu quả** (tool ghi có chạy không), không kiểm lời nói.

## Bài tập

Chấm: `CHAM=exercises uv run pytest modules/14-production -q`.

| Bài | Nội dung | Test kiểm |
|---|---|---|
| 1 | `quyet_dinh(loi)` | 529 thử lại; 400, 401 không; 429 thường thử lại nhưng 429 do trần chi tiêu thì không; lỗi lạ không thử lại mãi |
| 2 | `SoNganSach` theo ngày | Chặn trước khi gọi; mock không nhận request nào khi hết tiền; sang ngày mới thì mở lại; lỗi thì trả chỗ đã giữ |
| 3 | `dong_log(msg, ...)` | Có đủ trường; không chứa prompt, câu trả lời hay chuỗi giống khoá |
| 4 | `chay_an_toan(noi_dung_la)` | Ghi chú có chỉ dẫn cài sẵn không làm `ghi_nhat_ky` chạy; sàng lọc hỏng thì chặn |

Kèm `solutions/`, `tests/test_module14.py`, `quiz.md` (10 câu) và `references.md`.

## Kế hoạch mock mode

**Đã có:** `errors=[...]`, batch, `usage`, tool nhiều bước, `mock.da_gui`. Mock ném lỗi ngay và không mô phỏng retry của SDK, nên bài 2 dùng transport giả.

**Phần mock còn thiếu:** đã bổ sung cả năm mục ngày 28/12/2026 (issue #22), test ở `tests/test_kich_ban.py`.

| # | Đã thiếu | Nay có |
|---|---|---|
| 1 | Mã 401, 403, 413, 504: hiện mock văng `KeyError` | Có trong `errors`, cùng 402 và 409; mã lạ báo `MockScriptError` lúc tạo client |
| 2 | `errors` chỉ nhận số, không đặt được `error_code` hay bỏ `retry-after` | Nhận dict `{"status", "error_code", "retry_after", "message"}`; `retry_after: None` bỏ header. `enforced_spend_limit_reached` luôn không có header, như docs |
| 3 | Timeout và mất kết nối | `"timeout"` và `"connection"` trong `errors`; ném ngay, không chờ |
| 4 | `stop_reason: "refusal"` kèm `stop_details` | Phần tử `{"refusal": nhóm, "explanation": ..., "text": ...}` trong `tra_loi` |
| 5 | Kết quả sàng lọc theo ý muốn | `tra_loi=[...]`. Lượt gọi tool không lấy phần tử nào, nên lời gọi sàng lọc xen giữa vòng lặp agent vẫn đúng thứ tự |

**Khi viết bài, lưu ý SDK 1.17.0** (thử ngày 28/12/2026):

- Chưa có `EnforcedSpendLimitReachedError` hay `e.error_code` mà docs dùng. Đọc mã từ `e.body["error"]["details"]["error_code"]`.
- 504 ra `InternalServerError`, không phải `DeadlineExceededError`. 402 không có lớp riêng. Hãy xét `e.status_code` hoặc `e.type`.

**Mock vẫn không cho thấy:** retry của SDK và thời gian chờ (bài 2 dùng transport giả); lỗi xảy ra giữa stream; header `anthropic-ratelimit-*` và `x-should-retry`; nhóm refusal `cryptanalysis` (SDK 1.17.0 chưa khai báo). `estimate_cost_usd` tính tiền mọi refusal theo `usage`, dù có loại API không thu.

## Bẫy thường gặp

- Retry ở cả SDK, thư viện và hàng đợi.
- Thử lại một 429 do hết trần chi tiêu.
- Để timeout mặc định khi có người đang chờ.
- Đặt trần chi phí trong biến, khởi động lại là mất.
- Log cả request "để debug" rồi quên tắt.
- In vài ký tự đầu của khoá để "kiểm tra".
- Coi lớp sàng lọc là đủ và vẫn cấp tool ghi.

## Nguồn

Đọc ngày **28/12/2026**. Khoá học không chính thức, không thuộc Anthropic.

| Dùng cho | Nguồn |
|---|---|
| Bài 1: mã lỗi, `request-id` | [Errors](https://platform.claude.com/docs/en/api/errors) |
| Bài 1, 2: `error_code`, retry, lỗi trong stream | [Handle errors](https://platform.claude.com/docs/en/api/handle-errors) |
| Bài 1: `refusal`, các `stop_reason` | [Refusals and fallback](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback), [Handling stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) |
| Bài 2: cách tính, header, tăng tải | [Rate limits](https://platform.claude.com/docs/en/api/rate-limits) |
| Bài 2: timeout, `max_retries` | [Python SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python) |
| Bài 3: trần của workspace | [Workspaces](https://platform.claude.com/docs/en/manage-claude/workspaces) |
| Bài 3: batch, kết quả hết hạn | [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing) |
| Bài 4: middleware, trace | [Middleware](https://platform.claude.com/docs/en/cli-sdks-libraries/middleware), [OpenTelemetry trong SDK](https://platform.claude.com/docs/en/manage-claude/opentelemetry/sdk) |
| Bài 5: loại khoá, ngày hết hạn | [API keys](https://platform.claude.com/docs/en/manage-claude/api-keys), [Workload Identity Federation](https://platform.claude.com/docs/en/manage-claude/workload-identity-federation) |
| Bài 6: injection, sàng lọc | [Mitigate jailbreaks and prompt injections](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) |

## Câu hỏi mở cho người duyệt

1. **Lỗi mới của mock đưa vào đâu?**
   - **A (đề xuất):** mở rộng `errors=[...]` để nhận cả số lẫn dict. Code cũ chạy như trước.
   - B: chỉ dựng lỗi trong test của module 14, không sửa `claude_vi`.
2. **Sáu bài có quá dài không?**
   - **A (đề xuất):** giữ sáu, mỗi bài một lớp bảo vệ, bài 5 rất ngắn.
   - B: gộp bài 4 và 5 thành "log và khoá", còn năm bài.
3. **Dạy OpenTelemetry tới đâu?**
   - **A (đề xuất):** một đoạn giới thiệu và link; log JSON tự viết là phần thực hành. Không thêm thư viện.
   - B: một script xuất trace ra màn hình, cần thêm gói phụ thuộc.

## Sau khi duyệt

- Phần code (mock mục 1–5, kèm test): xong ở issue #22.
- Một issue nội dung: viết module 14.
- README lộ trình và `docs/pages/videos.yaml`: thêm hàng 14 cùng PR với module.
