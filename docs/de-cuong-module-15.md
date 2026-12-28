# Đề cương module 15 · Claude cho nghiên cứu

> **Trạng thái (2026-12-28):** Nghiệp đã duyệt, chọn phương án A cho mọi câu hỏi ở cuối trang; module đã viết ở [`modules/15-nghien-cuu/`](../modules/15-nghien-cuu/README.md) (issue #16, #28). Đề cương giữ lại làm hồ sơ.

**Loại:** Learn + Build · **Thời lượng dự kiến:** khoảng 3 giờ · **Cần:** module 03, 04, 05, 08; nên học 06, 13 và 14 · **Chi phí:** $0 ở mock mode. Chi phí chạy thật tính khi viết module, bằng giá trong [`config/models.yaml`](../config/models.yaml), ghi ngày kiểm trong `references.md`. Tìm web có **phí riêng cho mỗi lượt tìm**, ngoài tiền token: `web_search_price_per_1000` trong file giá.

## Phạm vi

- **Trong module:** đọc nhiều tài liệu khoa học có trích dẫn; tra kho tài liệu riêng; tìm web bằng server tool; kiểm nguồn bằng code; một trợ lý nghiên cứu nhiều bước có giới hạn.
- **Ngoài module:** xây chỉ mục tìm kiếm (04), trích bảng số từ **một** PDF (capstone c2), vòng lặp agent cơ bản (08), hệ nhiều agent song song và Agent SDK (09), đo chất lượng (13). Tính năng Research trong ứng dụng Claude chỉ nhắc tên.

Chủ đề ví dụ chỉ gồm **đo lường, môi trường và vật liệu**, với số liệu bịa hoặc công khai. Module không đưa ra lời khuyên y tế, pháp lý hay an toàn.

## Mục tiêu

Sau module này bạn:

- Tóm tắt nhiều tài liệu mà mỗi ý đều dẫn về đúng đoạn gốc.
- Cho Claude tra kho riêng và phân biệt "kho không có" với "không tìm thấy".
- Đọc đúng kết quả tìm web: truy vấn, nguồn, trích dẫn, lỗi, lượt bị tạm dừng.
- Dùng code kiểm nguồn, và biết code **không** kiểm được điều gì.
- Ghép thành một trợ lý có kế hoạch, trần lượt, trần chi phí và danh sách điều chưa chắc.

## Kịch bản xuyên suốt

Phòng thí nghiệm hư cấu cần trả lời: **"Điện cực quang có hợp để đo oxy hoà tan ngoài hiện trường không, và cần bảo dưỡng gì?"**

- Kho riêng: sổ tay của module 04, có trang `05_do_do_quang.md` về đúng loại điện cực này.
- Ba "báo cáo kỹ thuật" ngắn, **tự viết, số liệu bịa**, ghi rõ ngay đầu file. Hai báo cáo cố ý **mâu thuẫn** về chu kỳ thay nắp cảm biến.
- Kết quả tìm web mẫu tự viết, dùng tên miền dành cho ví dụ (`example.org`). Một kết quả là bài quảng cáo, một kết quả chứa chỉ dẫn cài sẵn.
- Không chép bài báo thật. Nếu sau này dùng tài liệu mở, ghi giấy phép vào `NOTICE.md`.

## Bài học

| # | Bài | Ý chính | Script dự kiến | Cách học ở $0 |
|---|---|---|---|---|
| 1 | Đọc nhiều tài liệu có trích dẫn | Bằng chứng trước, tổng hợp sau | `01_doc_tai_lieu.py` | `CLAUDE_MOCK=1`, mock trích từ file thật |
| 2 | Tra kho tài liệu riêng | Kết quả tìm kiếm là nguồn trích được | `02_kho_rieng.py` | `CLAUDE_MOCK=1` với tìm kiếm của module 04 |
| 3 | Tìm web | Server chạy việc tìm; bạn đọc kết quả | `03_tim_web.py` | Phản hồi mẫu, không ra mạng |
| 4 | Kiểm nguồn bằng code | Có trích dẫn chưa phải là đúng | `04_kiem_nguon.py` | Chỉ chạy code trên file mẫu |
| 5 | Trợ lý nghiên cứu nhiều bước | Kế hoạch, giới hạn, điều chưa chắc | `05_tro_ly.py` | `CLAUDE_MOCK=1`, tool cục bộ và mẫu tìm web |

### 1. Đọc nhiều tài liệu có trích dẫn

- **Vì sao:** bản tóm tắt trơn tru che mất ý nào có bằng chứng, ý nào model tự thêm.
- Bật citations cho từng tài liệu, lập **bảng bằng chứng**: ý, nguồn, câu gốc, vị trí. Sau đó mới tổng hợp từ bảng.
- Hai bước vì citations và structured outputs không dùng chung trong một request (module 05).
- Hai nguồn mâu thuẫn thì nêu cả hai, không lấy trung bình. Cho phép trả lời "tài liệu không nói".

### 2. Tra kho tài liệu riêng

- **Vì sao:** kho lớn không đưa hết vào prompt, và tài liệu nội bộ không có trên web.
- Dùng lại tìm kiếm của module 04. Trả kết quả bằng block `search_result` trong `tool_result`, để câu trả lời trích được nguồn.
- Bắt đầu bằng truy vấn rộng rồi thu hẹp. Ghi lại **mọi truy vấn**, kể cả truy vấn không ra gì.
- Không có kết quả là một thông tin. Tool trả "không tìm thấy" kèm truy vấn đã dùng, không trả lỗi.

### 3. Tìm web bằng server tool

- **Vì sao:** thông tin mới không nằm trong model hay trong kho của bạn.
- Đây là **server tool**: Anthropic chạy việc tìm, code của bạn không trả `tool_result`. Phản hồi có block `server_tool_use`, `web_search_tool_result` và text kèm trích dẫn URL.
- Lỗi tìm kiếm vẫn về với HTTP 200, nằm **trong** nội dung. Danh sách rỗng nghĩa là không có kết quả, không phải lỗi.
- `pause_turn`: gửi lại nguyên phản hồi với cùng tool để chạy tiếp, có trần số lần.
- Đặt `max_uses` và danh sách tên miền. Khi hiển thị cho người dùng, phải kèm nguồn.
- Lấy cả trang bằng web fetch chỉ giới thiệu: docs cảnh báo rủi ro lộ dữ liệu khi trộn nội dung lạ với dữ liệu nhạy cảm.

### 4. Kiểm nguồn bằng code

- **Vì sao:** một trích dẫn có thể có thật mà không chứng minh ý bạn viết.
- Code kiểm được: câu trích có trong tài liệu, con số trong ý có trong câu trích, URL thuộc kết quả đã nhận, tên miền được phép, ý nào không có nguồn.
- Code **không** kiểm được: câu trích có đủ ngữ cảnh không, nguồn có đáng tin không, suy luận có đúng không. Phần này vào danh sách cho người đọc.
- Với web, `cited_text` chỉ là đoạn ngắn và nội dung kết quả được mã hoá. Vì vậy mức kiểm thấp hơn tài liệu có trong tay; báo cáo phải ghi rõ mức nào.
- Tách khỏi capstone c2: c2 đối chiếu số trong một PDF; bài này đối chiếu **ý** với nhiều loại nguồn.

### 5. Trợ lý nghiên cứu nhiều bước

- **Vì sao:** câu hỏi mở không biết trước cần mấy lượt tìm.
- Một vòng lặp (module 08): viết kế hoạch câu hỏi con, tra kho riêng trước, tìm web khi thiếu, ghi bằng chứng, dừng, rồi viết báo cáo.
- Dừng khi đủ bằng chứng, hết lượt, hết tiền, hoặc hai lượt liền không có gì mới. Chi phí gồm cả phí tìm web.
- Nội dung web là dữ liệu không đáng tin (module 14): trợ lý chỉ có tool đọc.
- Đầu ra cố định: trả lời ngắn, bảng bằng chứng, chỗ mâu thuẫn, điều chưa chắc, truy vấn đã dùng.
- Nói ngắn về nhiều agent: hợp với câu hỏi rộng chia được thành nhánh độc lập, nhưng tốn token hơn nhiều. Không viết code phần này.

## Bài tập

Chấm: `CHAM=exercises uv run pytest modules/15-nghien-cuu -q`.

| Bài | Nội dung | Test kiểm |
|---|---|---|
| 1 | `doc_ket_qua_web(msg)` | Lấy đúng truy vấn, nguồn, trích dẫn; phân biệt lỗi với danh sách rỗng; đếm lượt tìm từ `usage` |
| 2 | `kiem_y(y, trich_dan, nguon)` | Bắt câu trích bịa, số không có trong câu trích, URL lạ, tên miền giả gần giống, ý không nguồn |
| 3 | `chay_nghien_cuu(...)` | Dừng đúng ở trần lượt và trần chi phí; `pause_turn` gửi lại nguyên phản hồi; báo cáo luôn có mục "chưa chắc" |

Kèm `solutions/`, `tests/test_module15.py`, `quiz.md` (10 câu) và `references.md`.

## Kế hoạch mock mode

**Đã có:** citations cho text và PDF, trích dẫn cho `search_result`, tool nhiều bước, `mock.da_gui`.

**Phần mock còn thiếu:** đã bổ sung cả năm mục ngày 28/12/2026 (issue #22), test ở `tests/test_kich_ban.py`.

| # | Đã thiếu | Nay có |
|---|---|---|
| 1 | Server tool bị bỏ qua: gửi tool tìm web, mock chỉ trả text cố định | `MockAnthropic(web=[...])`, mỗi response lấy một phần tử: phát đủ `server_tool_use`, `web_search_tool_result`, trích dẫn URL và số lượt tìm trong `usage`. Áp dụng `max_uses` và lọc tên miền của tool |
| 2 | Lỗi tìm web trong HTTP 200 và danh sách rỗng | Cùng tuỳ chọn: danh sách kết quả, mã lỗi như `"unavailable"`, hoặc `[]` |
| 3 | `stop_reason: "pause_turn"` | `{"tim": [...], "tam_dung": True}`, hoặc `"cho"` khi lần tìm cuối chưa chạy. Request sau thiếu, sửa phản hồi hoặc đổi tool thì báo lỗi |
| 4 | `estimate_cost_usd` không tính phí tìm web | Có `web_search_price_per_1000` kèm nguồn và ngày; `estimate_cost_usd` cộng phí này |
| 5 | Câu tổng hợp luôn là text cố định | `tra_loi=[...]`; phần tử `None` giữ cách trả lời mặc định, ví dụ cho lượt trích dẫn tài liệu |

**Mock vẫn không cho thấy:**

- Claude có quyết định tìm hay không, và viết truy vấn gì: kịch bản quyết định. Truy vấn mặc định là câu hỏi cuối.
- Lọc động (`web_search_20260209` trở lên), web fetch, và lượt gọi chung tool tìm web với tool của bạn. Tool của bạn luôn được gọi trước, tìm web ở lượt sau.
- Số token thật của kết quả tìm. `encrypted_content` là chuỗi ngắn giả, nên các lượt sau đếm thiếu.
- Mock chặt hơn docs: sửa bất cứ phần nào của phản hồi tạm dừng đều là 400. Docs chỉ nói chắc như vậy cho `encrypted_content` và cho tool đang chờ.

## Bẫy thường gặp

- Thấy có link là tin.
- Để Claude tự gõ URL thay vì lấy từ trích dẫn API trả về.
- Coi lỗi tìm kiếm là "không có bằng chứng".
- Giấu chỗ hai nguồn mâu thuẫn.
- Không đặt `max_uses` rồi ngạc nhiên vì hoá đơn.
- Sửa hoặc bỏ bớt block kết quả khi gửi lại lịch sử: API trả 400.
- Cho trợ lý đọc web cùng lúc giữ dữ liệu nhạy cảm.

## Nguồn

Đọc ngày **28/12/2026**. Khoá học không chính thức, không thuộc Anthropic.

| Dùng cho | Nguồn |
|---|---|
| Bài 1: citations, không dùng chung với structured outputs | [Citations](https://platform.claude.com/docs/en/build-with-claude/citations) |
| Bài 1: trích câu gốc, cho phép nói "không biết" | [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) |
| Bài 2: block `search_result` | [Search results](https://platform.claude.com/docs/en/build-with-claude/search-results) |
| Bài 3, 4: phản hồi, lỗi, trích dẫn, `max_uses` | [Web search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) |
| Bài 3: `pause_turn`, lọc tên miền | [Server tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools) |
| Bài 3: rủi ro khi lấy cả trang | [Web fetch tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool) |
| Bài 3, 5: phí tìm web | [Pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| Bài 5: nội dung web là dữ liệu không đáng tin | [Mitigate jailbreaks and prompt injections](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) |
| Bài 2, 5: tìm rộng trước, khi nào dùng nhiều agent | [Multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system) |

## Câu hỏi mở cho người duyệt

1. **Dạy phiên bản nào của tool tìm web?**
   - **A (đề xuất):** bản cơ bản `web_search_20250305`. Phản hồi đơn giản, không kéo theo tool chạy code.
   - B: bản mới có lọc động. Có thể tiết kiệm token, nhưng phản hồi và mock phức tạp hơn.
2. **Trợ lý ở bài 5 là một hay nhiều agent?**
   - **A (đề xuất):** một vòng lặp, nói ngắn về nhiều agent.
   - B: thêm bản nhiều agent dùng Agent SDK của module 09; dài và tốn hơn.
3. **Tài liệu mẫu lấy từ đâu?**
   - **A (đề xuất):** tự viết, số liệu bịa. Không vướng giấy phép, cài được mâu thuẫn có chủ ý.
   - B: thêm một bài báo giấy phép mở, ghi nguồn trong `NOTICE.md`.
4. **Module 15 có capstone riêng không?**
   - **A (đề xuất):** không. Bài 5 là sản phẩm cuối; capstone agent đã dự kiến sau module 10 giữ nguyên.
   - B: tách bài 5 thành capstone, module còn bốn bài.

## Sau khi duyệt

- Phần code (mock mục 1–5, kèm test, và giá tìm web trong `config/models.yaml`): xong ở issue #22.
- Một issue nội dung: viết module 15 và dữ liệu mẫu.
- README lộ trình và `docs/pages/videos.yaml`: thêm hàng 15 cùng PR với module.
