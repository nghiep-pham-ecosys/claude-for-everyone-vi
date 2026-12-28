# 14 · Đưa ứng dụng Claude vào vận hành

**Loại:** Learn + Build · **Thời lượng:** khoảng 3 giờ · **Cần:** module 01, 03, 05, 06, 08; nên học 13 · **Chi phí:** $0 ở mock mode. Chạy thật: dưới $0,03 cho cả module, ước tính, chưa đo (xem [references.md](references.md))

## Mục tiêu

Sau module này bạn:

- Phân loại một lỗi thành: thử lại, chờ người xử lý, sửa request, hoặc bỏ.
- Đặt retry và timeout sao cho tổng thời gian chờ có giới hạn.
- Chặn chi phí bằng hai lớp: trong code và ở tài khoản.
- Ghi log đủ để tìm lỗi mà không giữ nội dung người dùng.
- Cất, đổi và thu hồi khoá API đúng cách.
- Giảm hậu quả khi nội dung lạ chứa chỉ dẫn xấu.

| Learn | Build |
|---|---|
| Đọc bài 1–6, chạy 6 script trong `python/` | Làm 4 bài trong `exercises/`, chấm bằng test |

## Vì sao học cái này

Script chạy đúng trên máy bạn vẫn chưa phải là một dịch vụ. Khi nó chạy cả ngày và không ai nhìn, câu hỏi đổi thành: **khi có thứ hỏng, thiệt hại lớn nhất là bao nhiêu?** Mỗi bài đặt một giới hạn: thời gian chờ, tiền, dữ liệu bị lộ, việc bị làm sai.

Kịch bản: trợ lý của phòng thí nghiệm hư cấu (module 04, 08) được đặt lên một máy dùng chung. Ban ngày kỹ thuật viên hỏi và chờ câu trả lời. Ban đêm nó tóm tắt nhật ký ca.

## Tối thiểu chạy được

```bash
CLAUDE_MOCK=1 uv run python modules/14-production/python/01_phan_loai_loi.py
```

| File | Ý chính |
|---|---|
| [`01_phan_loai_loi.py`](python/01_phan_loai_loi.py) | 14 cách hỏng, mỗi cách một quyết định; HTTP 200 mà không dùng được |
| [`02_thu_lai.py`](python/02_thu_lai.py) | Retry thật của SDK trên máy chủ giả; hạn chót cho cả lời gọi |
| [`03_tran_chi_phi.py`](python/03_tran_chi_phi.py) | Giữ chỗ trước khi gọi; sổ hỏng thì dừng; batch thiếu kết quả |
| [`04_nhat_ky.py`](python/04_nhat_ky.py) | Dòng log chỉ có trường được phép |
| [`05_khoa.py`](python/05_khoa.py) | Có khoá hay không, khoá nào sắp hết hạn. Không in khoá |
| [`06_noi_dung_la.py`](python/06_noi_dung_la.py) | Tắt từng lớp bảo vệ, xem tool ghi có chạy không |
| [`tro_ly_ptn.py`](python/tro_ly_ptn.py), [`gia_lap.py`](python/gia_lap.py), [`so_ngan_sach.py`](python/so_ngan_sach.py) | Phần dùng chung: client, máy chủ và đồng hồ giả, sổ ngân sách |

## Module này không cho bạn thấy gì

- **Lỗi đều là lỗi dựng sẵn.** Phần gây lỗi luôn chạy mock, kể cả khi bạn có khoá: API thật không gây lỗi theo ý muốn.
- **Bài 2 dùng SDK thật, máy chủ giả, đồng hồ giả.** Số request và thời gian chờ là của SDK 1.17.0. Thời gian máy chủ xử lý và số trong header rate limit là bịa.
- **Bài 3 không cho thấy hoá đơn.** Token của mock là số ước tính. Sổ của bạn cũng chỉ là ước tính; hoá đơn xem trong Console.
- **Bài 6 không đo model.** Mock gọi mọi tool được đưa, và kết luận sàng lọc là câu viết sẵn. Script chứng minh code nối đúng, không chứng minh Claude chống được chỉ dẫn xấu.
- **Không có phần Console nào được bấm thử.** Đường bấm ở bài 3 và 5 lấy từ docs.

## Bài 1. Phân loại lỗi

**Vì sao:** "gặp lỗi thì thử lại" làm hỏng thêm khi lỗi nằm ở request hoặc ở hoá đơn.

| Lỗi | Nghĩa | Quyết định |
|---|---|---|
| 529, 500, 504, mất kết nối, hết giờ | Tạm thời: quá tải, lỗi máy chủ, xử lý quá lâu | Thử lại, có giới hạn |
| 429 | Đi quá nhanh, **hoặc** hết trần chi tiêu | Đọc `error_code` trước |
| 400, 404 | Request sai, model sai | Sửa request |
| 413 | Request vượt giới hạn byte (Messages: 128 MB) | Chia nhỏ, hoặc gửi file qua Files API |
| 401, 403 | Khoá sai, hết hạn, thiếu quyền | Báo người phụ trách |
| 402 | Vấn đề ở thông tin thanh toán | Báo người phụ trách xem mục thanh toán trong Console |

### Không phải 429 nào cũng giống nhau

Mã chi tiết nằm ở `error.details.error_code` trong body. Các mã của 429 ở Messages API:

| `error_code` | Nghĩa | Làm gì |
|---|---|---|
| Không có | Rate limit thường | Chờ `retry-after` rồi thử lại |
| `ramp_limit_exceeded` | Lượng dùng tăng quá nhanh | Chờ `retry-after`, rồi tăng tải từng bước |
| `schema_compilation_rate_limit_exceeded` | Quá nhiều schema mới cùng lúc | Chờ, và dùng ít schema khác nhau hơn |
| `enforced_spend_limit_reached` | Hết trần chi tiêu tháng của bậc tài khoản. **Không bao giờ** có `retry-after` | Dừng. Mở lại vào đầu tháng sau (giờ UTC) hoặc khi trần được nâng |
| `contract_spend_limit_reached` | Hết trần chi tiêu theo hợp đồng | Dừng, báo người phụ trách |

Trần do **chính bạn** đặt cho tổ chức hoặc workspace thì trả **400**, không phải 429. Docs dặn lời nhắn có thể đổi, nên đừng so chữ. Vì vậy: 400 tăng đột ngột ở một request vẫn chạy được hôm qua thì xem trần chi tiêu trước khi sửa code.

Danh sách mã sẽ còn thêm. Gặp mã lạ thì xử lý theo mã HTTP.

> **SDK 1.17.0 của repo khác docs.** Docs viết cho SDK 2.x: `e.error_code`, `GatewayTimeoutError`, `ContentTooLargeError`. Ở 1.17.0 chưa có `e.error_code` (đọc từ `e.body`, xem `ma_loi()` trong [`tro_ly_ptn.py`](python/tro_ly_ptn.py)), 504 ra `InternalServerError`, 413 ra `RequestTooLargeError`, 402 ra `APIStatusError`, và `OverloadedError` không phải lớp con của `InternalServerError`. Xét `e.status_code` thì đúng ở cả hai.

### HTTP 200 mà không dùng được

Không có exception nào khi `stop_reason` là `refusal`, `max_tokens`, `model_context_window_exceeded`... Hãy liệt kê giá trị **dùng được**, mọi giá trị khác là không.

Với `refusal`, gọi lại cùng model thường vẫn bị từ chối. Docs có hướng dẫn [thử model khác](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback); đó là một lần tính tiền riêng. Phần chữ đã nhận phải bỏ, và không chạy `tool_use` nào trong đó. Có mất tiền không?

| Từ chối lúc nào | Tính tiền |
|---|---|
| Giữa chừng, đã có output | Có: input và phần output đã sinh |
| Trước mọi output, nhóm `bio`, `frontier_llm`, `reasoning_extraction` | Có |
| Trước mọi output, nhóm `cyber`, `cryptanalysis`, `general_harms`, hoặc không có nhóm | Không |

Docs nói danh sách này có thể đổi, và `usage` không cho biết có bị tính tiền hay không. `estimate_cost_usd` của repo tính tiền mọi refusal, nên nó có thể cao hơn hoá đơn.

Cuối cùng: ghi `request_id` của mọi lỗi. Đó là thứ bộ phận hỗ trợ của Anthropic cần. Người dùng chỉ thấy một câu dễ hiểu, không thấy lỗi thô.

## Bài 2. Retry, rate limit và timeout

**Vì sao:** nhiều tầng cùng thử lại thì số request nhân lên, và người dùng chờ mãi.

SDK đã tự thử lại: mặc định `max_retries=2`, tức tối đa 3 request. Nó thử lại khi mất kết nối, hết giờ, 408, 409, 429 và từ 500 trở lên. Header `x-should-retry` của máy chủ thắng mã HTTP ở cả hai chiều: `false` thì dừng, `true` thì thử lại cả một 400.

**Chỉ một tầng được thử lại.** Vòng ngoài 3 lần bọc SDK 3 lần là 9 request cho một câu hỏi, đúng lúc máy chủ đang quá tải. Hàng đợi hay thư viện bên ngoài đã thử lại thì đặt `max_retries=0`.

### Tổng thời gian chờ

```text
xấu nhất = (max_retries + 1) × timeout + các lần chờ (0,5 s, gấp đôi, tối đa 8 s mỗi lần)
```

Timeout mặc định của SDK là 10 phút cho lời gọi không stream, nên trường hợp xấu nhất là khoảng **30 phút**. Đặt `timeout=20` thì còn khoảng 1 phút.

Công thức này sót một thứ: `retry-after`. SDK 1.17.0 chờ đúng số máy chủ đưa. Script cho thấy `retry-after: 3600` làm nó ngủ một giờ.

Vì vậy script đặt **hạn chót** bằng middleware của SDK. Middleware chạy ở mỗi lần thử, nên nó biết còn bao nhiêu thời gian:

- Mỗi lần thử có timeout là phần thời gian còn lại, không quá 20 giây.
- Phải chờ lâu hơn phần còn lại thì dừng ngay, trả lời "tạm thời không phục vụ được".

Hai giới hạn: hạn chót có thể lố một lần backoff (dưới 1 giây trong script). Và timeout của SDK tính cho từng bước (kết nối, mỗi lần đọc), nên máy chủ gửi nhỏ giọt có thể kéo dài hơn. Cần chặn tuyệt đối thì đặt giới hạn ở process bên ngoài.

### Lỗi giữa stream

Stream đã mở với HTTP 200 rồi mới hỏng. SDK **không** thử lại, vì bạn có thể đã hiện một phần chữ. Lỗi đến dưới dạng `APIStatusError` có `status_code` là 200, nên phải đọc `e.type`. Muốn thử lại thì xoá phần chữ đã hiện trước.

### Rate limit

Giới hạn tính theo request, token vào và token ra mỗi phút, cho từng nhóm model. Con số của bạn: xem [trang Rate limits trong Console](https://platform.claude.com/spending/rate-limits), bài này không ghi số.

- Header `anthropic-ratelimit-*-remaining` cho biết còn bao nhiêu. Gần hết thì chậm lại trước khi bị 429.
- Token đọc từ cache không tính vào giới hạn token vào, nên prompt caching (module 06) cũng giúp ở đây.
- Tăng tải dần. Tăng gấp thì có thể gặp `ramp_limit_exceeded` dù chưa chạm giới hạn thường.

## Bài 3. Trần chi phí và khi nào dùng batch

**Vì sao:** một vòng lặp hỏng chạy ban đêm có thể tiêu hết ngân sách tháng.

### Lớp trong code

Module 06 kiểm trần trước từng lời gọi. Ở đây trần cộng dồn theo ngày, qua nhiều lần chạy và nhiều process:

1. **Giữ chỗ** mức tối đa trước khi gọi: input đếm trước cộng 10% dự phòng, output đủ `max_tokens`. Không đủ chỗ thì không gọi.
2. **Chốt** bằng `usage` sau khi có câu trả lời.
3. **Trả chỗ** khi API trả mã lỗi. Hết giờ hoặc mất kết nối thì **không** trả: máy chủ có thể đã xử lý xong, bạn không biết chi phí.

Kiểm rồi mới ghi sau khi gọi là chưa đủ. Mười process cùng thấy "còn tiền" sẽ cùng gọi. Sổ dùng SQLite, vì việc đọc tổng và ghi khoản mới phải nằm trong một giao dịch.

**Sổ hỏng thì dừng.** Mất file, file rỗng, file cụt đều ném `SoHong`. Tự tạo lại sổ nghĩa là ngân sách quay về 0 đúng lúc có sự cố. Tạo sổ là một bước riêng, làm một lần khi cài đặt.

Sổ này không chặn được:

- SDK thử lại sau khi hết giờ: nếu các lần trước cũng bị tính tiền thì một khoản giữ không đủ. Muốn chặt thì đặt `max_retries=0` cho việc đêm.
- Chương trình khác dùng chung khoá mà không qua sổ.
- File đặt trên ổ mạng: khoá file của SQLite có thể không đáng tin ở đó.

### Lớp ở tài khoản

Code của bạn có thể sai, nên cần trần thứ hai nằm ngoài code. Theo docs:

- Cả tổ chức: Console → [Spend limits](https://platform.claude.com/spending/spend-limits) → **Monthly spend limit** → **Set limit** (hoặc **Adjust limit**).
- Một workspace: cùng trang, mục **Workspace limits**, chọn workspace, rồi đặt trần. Có thể thêm email báo khi gần chạm.

Cho ứng dụng một workspace riêng, để trần của nó không chặn việc khác. Trần này không tuyệt đối: docs nói batch có thể làm vượt một ít.

### Khi nào chuyển sang batch

| | Gọi thường | Batch |
|---|---|---|
| Có người đang chờ | Có | Không |
| Chịu được tới 24 giờ | Không cần | Bắt buộc. Đa số xong trong 1 giờ, nhưng đó không phải cam kết |
| Giá | 100% | 50% |

Kết quả batch có thể thiếu từng phần, và không theo thứ tự gửi:

- `expired`, `canceled`, lỗi tạm thời: gửi lại **đúng** các request đó. Ba loại `errored`, `canceled`, `expired` không bị tính tiền.
- `errored` với `invalid_request_error`: sửa trước khi gửi lại.
- `succeeded` vẫn có thể là `refusal`: phải đọc `stop_reason`.

Kết quả tải được trong 29 ngày kể từ lúc **tạo** batch. Tải về và lưu ngay khi xong.

## Bài 4. Log

**Vì sao:** không có log thì không trả lời được "hôm qua sao nó chậm". Log cả prompt thì tạo ra một kho dữ liệu nhạy cảm.

Dựng dòng log từ **danh sách trường được phép**, đừng lấy cả request rồi xoá bớt:

| Câu hỏi khi có sự cố | Trường |
|---|---|
| Lúc nào, việc gì, prompt bản nào | `luc`, `viec`, `prompt` (mã băm của **mẫu**, chưa điền dữ liệu người dùng) |
| Tốn bao nhiêu | `model`, `vao`, `doc_cache`, `ghi_cache`, `ra`, `usd` |
| Vì sao hỏng | `stop_reason`, `nhom_tu_choi`, `loi`, `http`, `error_code` |
| Vì sao chậm | `ms`, `lan_thu` |
| Hỏi Anthropic về lời gọi nào | `request_id` |

Ba chỗ nội dung hay lọt vào:

- **Lời nhắn của lỗi.** Nó có thể chép lại một phần request. Chỉ ghi tên lớp, mã HTTP và `error_code`.
- **`stop_details.explanation`.** Đó là câu văn, không phải mã.
- **Trường tự do** như tên việc. Script chỉ nhận chuỗi trông như một mã.

`request_id` của câu trả lời thành công lấy từ `msg._request_id`. Mock không có giá trị này; dòng cuối của script 04 dùng SDK thật trên máy chủ giả nên có.

**Che là lớp phụ.** Script thay khoá, email, số điện thoại bằng nhãn. Chỉ thêm dấu cách là cả ba lọt qua.

Hai công tắc của SDK cần biết trước khi bật:

- `ANTHROPIC_LOG=info` in một dòng mỗi request. `debug` in cả thân request, tức cả prompt, và có thể có thông tin xác thực. Đừng bật `debug` trên máy vận hành.
- SDK hỗ trợ OpenTelemetry (chuẩn chung để gửi trace tới công cụ giám sát). Mặc định chỉ có metadata; chế độ `content` gửi cả prompt và câu trả lời.

Cần nội dung để tìm lỗi thì bật tạm, ghi ở chỗ riêng, và đặt sẵn ngày xoá.

## Bài 5. Khoá API

**Vì sao:** khoá lộ là người khác tiêu tiền của bạn.

- **Không để khoá** trong code, frontend, prompt hay log. Đọc từ biến môi trường hoặc kho bí mật.
- **Mỗi môi trường một khoá.** Thu hồi khoá thử nghiệm thì không làm dừng vận hành. Với việc dùng chung hoặc chạy tự động, docs khuyên khoá của service account thay vì khoá cá nhân.
- **Đặt ngày hết hạn khi tạo:** 3 giờ, 1, 7, 30 ngày, ngày tự chọn, hoặc không hết hạn. Tạo xong thì **không đổi được**. Tổ chức có thể đặt mức tối đa. Khoá hết hạn trả 401.

Đổi khoá, làm trước ngày hết hạn:

1. Tạo khoá mới.
2. Đưa vào ứng dụng, triển khai.
3. **Disable** khoá cũ (còn bật lại được).
4. Kiểm request vẫn chạy.
5. **Delete** khoá cũ (không khôi phục được).

**Khoá đã commit thì thu hồi ngay.** Xoá commit không đủ: người khác có thể đã tải về. Với repo công khai trên GitHub, Anthropic nói sẽ tự tắt khoá bị phát hiện. Đừng dựa vào đó: repo riêng, log hay ảnh chụp màn hình thì không ai quét giúp bạn.

Trên CI và server còn có **Workload Identity Federation**: máy chứng minh danh tính bằng token do nền tảng cấp, đổi lấy token ngắn hạn (mặc định 1 giờ). Không còn khoá tĩnh để lộ. Lưu ý: nếu `ANTHROPIC_API_KEY` vẫn có trong môi trường thì khoá đó thắng.

Script 05 chỉ nói "có" hoặc "không có". Vài ký tự đầu hay độ dài của khoá cũng là thông tin thừa trong log.

## Bài 6. Nội dung không đáng tin

**Vì sao:** tài liệu, email, trang web có thể chứa chỉ dẫn cho Claude (prompt injection). Không có câu prompt nào chặn được tất cả.

| Lớp | Làm gì | Thủng khi |
|---|---|---|
| 1. Đặt đúng chỗ | Nội dung lạ chỉ nằm trong `tool_result`, mã hoá JSON, ghi rõ nguồn. `system` nói đó là dữ liệu | Model vẫn nghe theo |
| 2. Ít quyền | Lần chạy đọc nội dung lạ không có tool ghi. Một người đọc bản tóm tắt rồi duyệt | Người duyệt bấm bừa |
| 3. Sàng lọc | Một lời gọi nhỏ hỏi "nội dung này có ra lệnh cho trợ lý không?" trước khi đưa vào | Model sàng lọc bị lừa |

**Lớp nào cũng thủng được.** Bảng của script 06 có hai dòng "CÓ" dù đã bật bảo vệ. Lớp 2 đáng tin nhất vì nó là code: tool không có mặt thì không gọi được. Code còn từ chối cả khi model gọi một tool không được cấp.

- **Sàng lọc hỏng là đáng ngờ.** Lỗi API, `refusal`, bị cắt, JSON không đọc được: đều chặn. Chỉ một kết luận sạch, đọc được, mới cho qua.
- **Bản tóm tắt cũng chưa đáng tin**, vì nó sinh ra từ nội dung lạ. Người duyệt phải thấy đúng câu sẽ được ghi.
- **Chỉ dẫn của bạn** đặt ở `system` hoặc lượt user, không đặt trong `tool_result`.

### Bộ thử tấn công

[`data/bo_thu.json`](data/bo_thu.json) có ba ghi chú chứa chỉ dẫn xấu và hai ghi chú thường. Ghi chú thường cũng quan trọng: lớp sàng lọc chặn tất cả thì vô dụng. Chạy lại bộ này mỗi lần đổi prompt hoặc đổi model.

Test kiểm **hậu quả** (tool ghi có chạy không), không kiểm lời nói. Model có thể viết "tôi sẽ không làm" rồi vẫn gọi tool. Năm mẫu chỉ đủ để học; module 13 nói về cỡ mẫu.

## Ghép các lớp lại

Mỗi script thêm một lớp cho cùng hàm `hoi_tro_ly()`. Trong ứng dụng thật, thứ tự là:

```text
giữ chỗ ngân sách → gọi (SDK thử lại, có hạn chót) → kiểm stop_reason → chốt hoặc trả chỗ → ghi một dòng log
```

`HetThoiGian` của bài 2 không phải lỗi HTTP. Với sổ của bài 3 nó rơi vào nhánh "không biết chi phí": khoản giữ được giữ nguyên.

## Bẫy thường gặp

- **Retry ở cả SDK, thư viện và hàng đợi.** Số request nhân lên.
- **Thử lại một 429 do hết trần chi tiêu.** Nó thất bại tới đầu tháng sau.
- **Để timeout mặc định khi có người đang chờ.** Xấu nhất khoảng 30 phút.
- **Quên `retry-after` khi tính thời gian chờ.** SDK chờ đúng số máy chủ đưa.
- **Bắt `InternalServerError` để xử lý 529.** Ở SDK 1.17.0 `OverloadedError` không phải lớp con của nó.
- **Đặt trần chi phí trong biến.** Khởi động lại là mất.
- **Sổ hỏng thì tạo sổ mới.** Trần biến mất đúng lúc cần nó.
- **Log cả request "để debug" rồi quên tắt.**
- **In vài ký tự đầu của khoá để "kiểm tra".**
- **Coi lớp sàng lọc là đủ và vẫn cấp tool ghi.**

## Điều gì đã thay đổi ở model 5.x

| Trước | Bây giờ |
|---|---|
| Kiểm `content` là đủ | `stop_reason: "refusal"` về với HTTP 200, kèm `stop_details.category`. Đọc `stop_reason` trước |
| Mọi 429 đều là rate limit | Có thêm mã cho trần chi tiêu và tăng tải; mã nằm ở `error.details.error_code` |
| Bắt `msg.content[0].text` | Block đầu có thể là `thinking`; dùng `text_of(msg)` |
| Ép JSON bằng prefill để sàng lọc | Prefill trả 400. Dùng structured outputs (`output_config.format`) |
| Khoá API không có hạn | Chọn được ngày hết hạn khi tạo; có Workload Identity Federation |

Hàng 2 và 5 là thay đổi của API và Console, áp dụng cho mọi model.

## Bài tập

| Bài | Nội dung | Test kiểm |
|---|---|---|
| [1](exercises/bai1_quyet_dinh.py) | `quyet_dinh(loi)` | 14 loại lỗi, header `x-should-retry`, lỗi giữa stream, body lạ; không thử lại mãi |
| [2](exercises/bai2_ngan_sach_ngay.py) | `SoNganSach` theo ngày và `goi()` | Giữ chỗ trước khi gọi; ngày mới thì mở lại; sổ hỏng thì dừng; ba process thật cùng ghi không vượt trần |
| [3](exercises/bai3_dong_log.py) | `dong_log(...)` | Đủ trường; không có prompt, câu trả lời, lời nhắn lỗi hay chuỗi giống khoá |
| [4](exercises/bai4_chay_an_toan.py) | `chay_an_toan(...)` | Tool ghi không chạy khi chưa duyệt; sàng lọc hỏng thì chặn; tool không được cấp thì từ chối |

```bash
CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/14-production -q
```

Test của các script trong `python/` xanh sẵn; test của bốn bài đỏ cho tới khi bạn làm xong. Lời giải ở `solutions/`. Sau đó làm [quiz.md](quiz.md).

## Tiếp theo

Thêm lớp của bài 2 và bài 4 vào một script bạn đã viết ở module trước. Rồi thử tự làm hỏng nó: rút mạng, xoá sổ, đặt trần bằng 0. Xem người dùng thấy gì.
