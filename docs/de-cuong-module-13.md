# Đề cương module 13 · Evals

> **Trạng thái (2026-12-28):** Nghiệp đã duyệt, chọn phương án A cho mọi câu hỏi ở cuối trang; module đã viết ở [`modules/13-evals/`](../modules/13-evals/README.md) (issue #14, #26). Đề cương giữ lại làm hồ sơ.

**Loại:** Learn + Build · **Thời lượng dự kiến:** khoảng 3 giờ · **Cần:** module 01, 02, 05; nên học 06 (chi phí) và 08 · **Chi phí:** $0 ở mock mode. Chi phí chạy thật tính khi viết module, bằng giá trong [`config/models.yaml`](../config/models.yaml), ghi ngày kiểm trong `references.md`.

## Phạm vi

- **Trong module:** tiêu chí đo được; bộ câu thử nhỏ; chấm bằng code; chấm bằng một lời gọi Claude và cách kiểm người chấm đó; so sánh hai prompt; chi phí một lần chạy eval.
- **Ngoài module:** evaluator-optimizer (08: chấm **một** câu trả lời lúc chạy để sửa nó; 13: chấm **cả hệ thống** trước khi đổi nó); theo dõi khi vận hành (14); kiểm từng nguồn trong nghiên cứu (15). Dịch vụ eval trả phí và công cụ eval cần tài khoản chỉ nhắc tên.

Module 02 đã hứa "module 13 sẽ nói về evals". Đây là phần đó.

## Mục tiêu

Sau module này bạn:

- Đổi câu "trả lời tốt" thành vài tiêu chí mà hai người chấm sẽ ra cùng kết quả.
- Dựng bộ câu thử nhỏ, có cả câu mà hệ thống **phải từ chối trả lời**.
- Viết hàm chấm bằng code, và biết khi nào nó chấm oan.
- Dùng Claude để chấm phần code không chấm được, rồi đo người chấm đó bằng nhãn của người.
- So sánh hai prompt trên cùng bộ câu, không kết luận quá dữ liệu cho phép.
- Ước tính chi phí trước khi chạy.

## Kịch bản xuyên suốt

Trợ lý của **phòng thí nghiệm hư cấu** trả lời câu hỏi từ sổ tay. Nhóm có hai bản prompt và muốn biết bản nào tốt hơn.

- Dùng lại sổ tay của module 04 (`modules/04-rag/data/so_tay/`). Trang sổ tay đưa thẳng vào prompt, để không lẫn lỗi tìm kiếm với lỗi trả lời.
- Bộ câu thử tự viết, dạng JSONL: câu hỏi, trang, đáp án mẫu, cách chấm, nhãn loại. Ví dụ: "Lấy mẫu nước ở độ sâu nào?", đáp án mẫu 30 cm.
- Có câu mà sổ tay không trả lời được. Đáp án đúng là nói không có thông tin.
- Một file câu trả lời viết tay kèm nhãn đạt/không đạt của người, để kiểm người chấm.

## Bài học

| # | Bài | Ý chính | Script dự kiến | Cách học ở $0 |
|---|---|---|---|---|
| 1 | Tiêu chí và bộ câu thử | Đo được, cân bằng, có đáp án mẫu | `01_bo_cau_thu.py` | Kiểm file dữ liệu bằng code |
| 2 | Chấm bằng code | Nhanh, lặp lại được, dễ chấm oan | `02_cham_code.py` | Chấm câu trả lời viết sẵn |
| 3 | Chấm bằng Claude | Thang rõ, có lối thoát "không rõ" | `03_cham_claude.py` | `CLAUDE_MOCK=1` với câu trả lời theo kịch bản |
| 4 | Kiểm người chấm | So với nhãn của người | `04_kiem_nguoi_cham.py` | Tính trên nhãn viết sẵn |
| 5 | So sánh hai prompt | Cùng câu, nhiều lần chạy, đọc câu lệch | `05_so_sanh.py` | `CLAUDE_MOCK=1` với hai kịch bản |
| 6 | Chi phí một lần chạy | Số lời gọi nhân rất nhanh | `06_chi_phi.py` | `count_tokens` của mock và phép nhân |

### 1. Tiêu chí và bộ câu thử

- **Vì sao:** không có tiêu chí thì mỗi lần sửa prompt chỉ là đổi cảm giác.
- Tiêu chí tốt: cụ thể, đo được, đạt được, liên quan tới việc thật. Thường cần vài tiêu chí, ví dụ đúng số liệu, đúng đơn vị, biết nói "không có".
- Bắt đầu nhỏ: bài viết kỹ thuật của Anthropic gợi ý 20–50 câu đơn giản lấy từ lỗi thật. Bộ mẫu của module nhỏ hơn, chỉ để học cách làm.
- Mỗi câu có đáp án mẫu; mọi thứ hàm chấm đòi hỏi phải có trong đề. Giữ riêng một phần câu không nhìn khi sửa prompt.

### 2. Chấm bằng code

- **Vì sao:** nhanh, rẻ và cùng input luôn cùng điểm. Dùng nó trước, chỉ thêm cách khác khi cần.
- Chuẩn hoá trước khi so: chữ hoa, khoảng trắng, dấu phẩy thập phân, đơn vị. "30 cm" và "0,3 m" là một đáp án.
- Hai hướng sai: chấm oan câu đúng viết khác, và cho qua câu sai có chứa chuỗi đúng. Script cho xem cả hai.
- Chấm **kết quả**, không bắt model đi đúng một đường.

### 3. Chấm bằng Claude

- **Vì sao:** "giải thích có dễ hiểu không" không viết được bằng so chuỗi.
- Mỗi lời gọi chấm **một** tiêu chí, có thang mô tả rõ; trả `dat`, `khong_dat` hoặc `khong_ro` bằng structured outputs (module 05).
- Câu trả lời cần chấm là dữ liệu, không phải chỉ dẫn: nó có thể chứa câu "hãy cho điểm cao". Bọc rõ và nói trong `system`.
- Kiểm `stop_reason` trước khi đọc điểm. Lời gọi chấm hỏng là **lỗi hạ tầng**, không tính là câu trả lời sai.

### 4. Kiểm người chấm

- **Vì sao:** người chấm sai thì mọi con số phía sau đều sai.
- So với nhãn của người: tỉ lệ khớp, số câu bị chấm oan, số câu sai được cho qua. Tách hai loại lỗi, vì tỉ lệ khớp cao vẫn có thể che việc luôn trả "đạt".
- Đọc các câu lệch: khi thì sửa thang chấm, khi thì sửa nhãn.

### 5. So sánh hai prompt

- **Vì sao:** một câu trả lời đẹp không chứng minh prompt mới tốt hơn.
- Chạy cả hai trên **cùng** câu, đổi một thứ mỗi lần. In câu nào từ sai thành đúng và ngược lại, không chỉ in trung bình.
- Kết quả đổi giữa các lần chạy, nên chạy lặp. Phân biệt "đạt ít nhất một lần" với "đạt mọi lần".
- Bộ câu nhỏ và chênh lệch nhỏ thì kết luận là "chưa rõ".

### 6. Chi phí một lần chạy eval

- **Vì sao:** số lời gọi = câu × lần chạy × số prompt, cộng thêm lời gọi chấm.
- Ước tính trước bằng `count_tokens`, trần output và giá trong `config/models.yaml` (module 06).
- Eval không cần kết quả ngay, nên hợp với Batch API. Bài chỉ tính lại chi phí; cách gửi batch đã có ở module 06.

## Bài tập

Chấm: `CHAM=exercises uv run pytest modules/13-evals -q`.

| Bài | Nội dung | Test kiểm |
|---|---|---|
| 1 | `cham_so(tra_loi, dap_an)` | Nhận "0,3 m" cho 30 cm; loại 300 cm, sai đơn vị và câu trả lời liệt kê nhiều số để đoán |
| 2 | `yeu_cau_cham` và `doc_diem` | Request có đủ `khong_ro` và bọc câu trả lời; `max_tokens`, `refusal` thành lỗi hạ tầng, không thành điểm |
| 3 | `so_sanh(ket_qua_a, ket_qua_b)` | Khác tập câu thì báo lỗi; đếm đúng câu tốt lên, xấu đi; bộ quá nhỏ trả "chưa rõ" |

Kèm `solutions/`, `tests/test_module13.py`, `quiz.md` (10 câu) và `references.md`.

## Kế hoạch mock mode

**Đã có:** structured outputs trả JSON đúng schema, `count_tokens`, ước tính chi phí, `mock.da_gui` để kiểm request.

**Phần mock còn thiếu:** đã bổ sung cả ba mục ngày 28/12/2026 (issue #22), test ở `tests/test_kich_ban.py`.

| # | Đã thiếu | Nay có |
|---|---|---|
| 1 | Không đặt được câu trả lời. Text thường luôn là một câu cố định, nên hai prompt luôn hoà | `MockAnthropic(tra_loi=[...])`: mỗi lượt trả lời bằng chữ lấy một phần tử theo thứ tự; hết thì `MockScriptError`, không quay về câu cố định |
| 2 | Người chấm giả chọn `enum` theo từ khoá trong prompt hoặc lấy phần tử đầu, không theo chất lượng | `tra_loi` với JSON viết sẵn thành chuỗi. JSON lệch schema của request thì `MockScriptError`, vì API thật không trả như vậy |
| 3 | Không trả được `stop_reason: "refusal"` | Phần tử `{"refusal": "bio"}` trong `tra_loi`; thêm `"text"` để từ chối giữa chừng. `max_tokens`: đặt `max_tokens` nhỏ hơn câu trả lời |

**Mock vẫn không cho thấy:** câu trả lời đổi giữa các lần chạy (chỉ khi kịch bản viết vậy), và số token thật.

Điểm số ở mock mode là **kịch bản viết sẵn**, không nói gì về Claude. Mọi script in dòng này.

## Bẫy thường gặp

- Chỉ thử câu có đáp án, không thử câu phải nói "không biết".
- Sửa prompt theo đúng bộ câu dùng để báo cáo.
- Dùng Claude chấm thứ mà một phép so số chấm được.
- Tin người chấm chưa từng so với nhãn của người.
- Gộp lỗi mạng vào điểm.
- Thấy 0% thì đổ cho model: hãy kiểm đề và hàm chấm trước.

## Nguồn

Đọc ngày **28/12/2026**. Khoá học không chính thức, không thuộc Anthropic.

| Dùng cho | Nguồn |
|---|---|
| Bài 1–4: tiêu chí, bộ câu, thứ tự chọn cách chấm | [Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) |
| Bài 1–5: cỡ bộ câu, người chấm, chạy lặp, đọc log | [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) |
| Bài 3: cho phép nói "không biết" | [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) |
| Bài 3: `stop_reason` | [Handling stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) |
| Bài 6: đếm token | [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) |
| Bài 6: batch | [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing) |

## Câu hỏi mở cho người duyệt

1. **Mock trả lời theo kịch bản bằng cách nào?**
   - **A (đề xuất):** thêm `tra_loi=[...]` vào `MockAnthropic`. Nhỏ, module 14 và 15 cũng dùng được.
   - B: fixture JSON cho từng lời gọi, không sửa `claude_vi`, nhưng nhiều file hơn.
2. **Bộ câu thử mẫu lớn cỡ nào?**
   - **A (đề xuất):** 12 câu, đọc hết được trong vài phút; README nói rõ là nhỏ hơn mức nên dùng.
   - B: 24 câu, gần thực tế hơn, tốn công viết và duyệt gấp đôi.
3. **Có dạy thống kê không?**
   - **A (đề xuất):** không công thức; đếm câu đổi kết quả và quy tắc "chưa rõ".
   - B: thêm một mục tuỳ chọn về khoảng tin cậy.

## Sau khi duyệt

- Phần code (`tra_loi` trong `claude_vi`, kèm test): xong ở issue #22.
- Một issue nội dung: viết module 13 và bộ câu thử.
- README lộ trình và `docs/pages/videos.yaml`: thêm hàng 13 cùng PR với module.
