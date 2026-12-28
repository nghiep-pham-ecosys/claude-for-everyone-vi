# Nguồn · Module 13

Kiểm ngày **28/12/2026**, với SDK Python `anthropic` 1.17.0. Nội dung bài viết bằng lời của repo; ví dụ, câu hỏi và số liệu đều tự viết.

| Chủ đề | Nguồn | Kiểm ngày | Dùng cho |
|---|---|---|---|
| Tiêu chí tốt: cụ thể, đo được, đạt được, liên quan; thường cần nhiều tiêu chí; bộ câu giữ riêng; ưu tiên số lượng câu chấm tự động; so khớp sau khi chuẩn hoá khoảng trắng và chữ hoa | [Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) | 28/12/2026 | Mục 1, 2 |
| Chọn cách chấm nhanh nhất, đáng tin nhất, dễ mở rộng nhất; code đứng đầu; chấm bằng LLM thì thử độ tin cậy trước rồi mới mở rộng; thang rõ; để thinking bật cho người chấm | [Develop tests, Grade your evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests#grade-your-evaluations) | 28/12/2026 | Mục 2, 3 |
| 20–50 câu đơn giản lấy từ lỗi thật là khởi đầu tốt; hai chuyên gia ra cùng kết luận; đáp án mẫu qua được mọi hàm chấm; bộ câu cân bằng; chấm kết quả thay vì đường đi; 0% thường là đề hỏng; người chấm có lối thoát "Unknown", mỗi chiều một người chấm riêng, đối chiếu với người; đạt ít nhất một lần (pass@k) và đạt mọi lần (pass^k); mỗi lượt chạy tách biệt; đọc bản ghi | [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) (bài kỹ thuật ngày 09/01/2026) | 28/12/2026 | Mục 1–5 |
| Cho phép model nói "không biết"; các kỹ thuật này giảm chứ không loại hết bịa | [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) | 28/12/2026 | Mục 3, prompt B |
| Nội dung không đáng tin: mã hoá JSON, nói rõ trong system rằng đó là dữ liệu; nội dung của bên thứ ba chỉ đưa qua `tool_result` | [Mitigate jailbreaks and prompt injections](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) | 28/12/2026 | Mục 3 |
| Mọi giá trị `stop_reason`; `refusal` là HTTP 200; `schema_enforcement_failed` chỉ có ở model sau 5.5 | [Handling stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) | 28/12/2026 | Mục 3, bài 2 |
| Kiểm stop reason trước khi parse; format gửi kèm một system prompt phụ nên input tăng nhẹ; API không ép độ dài chuỗi | [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) | 28/12/2026 | Mục 3, 6 |
| `enum` khớp chính xác; `minLength` và `maxLength` được nhận nhưng không ép | [Structured outputs schema rules](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules) | 28/12/2026 | Mục 3, bảng "Điều gì đã thay đổi" |
| Model 5.5 trở về trước: giá trị `enum` có thể khác chữ hoa | [Structured outputs on Claude 5.5 and earlier](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/earlier-models#enum-value-casing) | 28/12/2026 | Mục 3, bài 2 |
| Trường đòi model viết ra suy nghĩ có thể bị từ chối (`reasoning_extraction`), nên xin lời giải thích ngắn; response bị từ chối có thể lệch schema | [Troubleshooting structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting#claude-refuses-the-request) | 28/12/2026 | Mục 3 |
| `count_tokens` miễn phí, có giới hạn request mỗi phút riêng, là ước tính; đếm bằng đúng model sẽ dùng | [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) | 28/12/2026 | Mục 6, script 06 |
| Batch: 50% giá chuẩn, kết quả không theo thứ tự nên ghép bằng `custom_id`, dùng được với structured outputs | [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing) | 28/12/2026 | Mục 6, script 06 |
| Giá token (đọc từ `config/models.yaml`, giá Haiku 5.5 đối chiếu lại) | [Pricing](https://platform.claude.com/docs/en/about-claude/pricing) | 28/12/2026 | Mục 6, script 06 |
| Haiku 5.5: bỏ `temperature`, `top_p`, `top_k` | [Haiku 5.5 migration guide](https://platform.claude.com/docs/en/models/haiku-5-5/migration-guide#remove-sampling-parameters) | 28/12/2026 | Bảng "Điều gì đã thay đổi" |
| Prefill lượt assistant trả 400 từ model 4.6 trở đi | [Errors](https://platform.claude.com/docs/en/api/errors) | 28/12/2026 | Bảng "Điều gì đã thay đổi" |

## Những gì là của khoá học, không phải của Anthropic

- Luật "mọi số cùng chiều đo phải đúng", quy tắc "dưới 20 câu hoặc chênh dưới 5 câu thì chưa rõ", và cách tính trợ lý bị cắt hay từ chối là không đạt.
- Mọi câu hỏi, câu trả lời, nhãn "của người" và điểm "của máy" trong `data/`. Khoá học viết tay; không có câu nào do Claude trả lời.

## Chỗ nguồn chưa khớp

- Module 05 (kiểm trước đây) ghi `minLength`, `maxLength` không được hỗ trợ. Trang schema rules ngày 28/12/2026 ghi API nhận nhưng không ép. Module này theo trang mới; schema chấm không dùng hai từ khoá đó.
- `schema_enforcement_failed` có trong docs nhưng SDK 1.17.0 chưa khai báo trong kiểu của `stop_reason`. `doc_diem` coi mọi giá trị khác `end_turn` là lỗi, nên không phụ thuộc danh sách của SDK.

## Chi phí ước tính

Script 01, 02, 04 không gọi Claude. Script 06 chỉ gọi `count_tokens`: $0. Với `claude-haiku-5-5` và `MAX_TOKENS=1024`:

- Script 05: 96 lời gọi. Output tối đa 96 × 1.024 × $0,50/MTok ≈ $0,049. Input theo mock khoảng $0,005; token tiếng Việt thật có thể nhiều hơn vài lần, tính dư $0,015.
- Script 03: 5 lời gọi khi chạy thật (phần lỗi hạ tầng chỉ có ở mock mode), dưới $0,004.

Tổng dưới $0,08. Đây là ước tính, chưa đo bằng API thật.
