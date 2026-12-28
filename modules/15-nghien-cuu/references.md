# Nguồn · Module 15

Kiểm ngày **28/12/2026**, với SDK Python `anthropic` 1.17.0. Nội dung bài viết bằng lời của repo; ví dụ, báo cáo, trang web mẫu và số liệu đều tự viết. Khoá học không chính thức, không thuộc Anthropic.

| Chủ đề | Nguồn | Kiểm ngày | Dùng cho |
|---|---|---|---|
| Citations không dùng chung với `output_config.format` (400), tính cả block `document` lẫn `search_result`; phải bật cho mọi document hoặc không cái nào; vị trí ký tự tính từ 0; `cited_text` không tính vào output, và không tính vào input khi gửi lại | [Citations](https://platform.claude.com/docs/en/build-with-claude/citations) | 28/12/2026 | Mục 1 |
| Tìm web dùng cùng `output_config.format` thì request chạy được, nhưng JSON không có trích dẫn (ghi chú này của docs mô tả model sau 5.5; docs không nói rõ về Haiku 5.5) | [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) | 28/12/2026 | Mục 1, "Khác biệt cần biết" |
| Cho phép nói "không biết"; trích câu gốc trước; ý nào không tìm được câu trích thì rút lại; các cách này giảm chứ không loại hết bịa | [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) | 28/12/2026 | Mục 1, 4 |
| Block `search_result`; không trộn với loại block khác trong một `tool_result`; không có kết quả hay tìm bị lỗi thì trả block text mô tả, đừng ném lỗi | [Search results](https://platform.claude.com/docs/en/build-with-claude/search-results) | 28/12/2026 | Mục 2 |
| Kết quả tool bị lỗi: `is_error: true` kèm lời nhắn có ích | [Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) | 28/12/2026 | Mục 2 |
| Các bản của tool; hình dạng response; `cited_text` tối đa 150 ký tự, `cited_text`, `title`, `url` không tính token; `encrypted_content` thiếu hoặc bị sửa thì 400; phải kèm trích dẫn khi hiển thị cho người dùng cuối | [Web search tool, Response](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool#response) | 28/12/2026 | Mục 3 |
| Lỗi nằm trong response 200, `content` là một object; không có kết quả thì `content` là danh sách rỗng; danh sách mã lỗi | [Web search tool, Errors](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool#errors) | 28/12/2026 | Mục 3 |
| `max_uses` tính theo lượt, gồm cả request chạy tiếp sau `pause_turn`; lần tìm bị lỗi cũng bị đếm | [Web search tool, Max uses](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool#max-uses) | 28/12/2026 | Mục 3, 5 |
| `pause_turn`: gửi lại nguyên response, cùng tools, giữ `container` nếu có, giữ mọi response tạm dừng, có trần số lần; lần tìm có thể còn đang chờ | [Server tools, The server-side loop and pause_turn](https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools#the-server-side-loop-and-pause-turn) | 28/12/2026 | Mục 3, 5 |
| Lọc tên miền: gồm tên miền con; đường dẫn chỉ có tác dụng với tìm web; `*` chỉ dùng trong đường dẫn; không dùng cả hai danh sách; cảnh báo chữ Unicode giống hệt | [Server tools, Domain filtering](https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools#domain-filtering) | 28/12/2026 | Mục 3, 4 |
| Cảnh báo lộ dữ liệu; Claude chỉ lấy URL đã có trong hội thoại; `max_uses`, `allowed_domains`, `url_sources` | [Web fetch tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool) | 28/12/2026 | Mục 3 |
| 10 USD cho 1.000 lượt tìm, cộng tiền token; mỗi lượt tính một lần dù có bao nhiêu kết quả; lượt bị lỗi không tính phí; kết quả tìm là token input | [Pricing, Web search tool](https://platform.claude.com/docs/en/about-claude/pricing#web-search-tool) | 28/12/2026 | Mục 3, 5; giá trong `config/models.yaml` |
| `count_tokens` trả lỗi khi request có server tool (trừ advisor tool) | [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) | 28/12/2026 | Mục 5 |
| Nội dung của bên thứ ba chỉ đưa qua kết quả tool; nói rõ trong `system`; mã hoá JSON; quyền tối thiểu; tự thử tấn công | [Mitigate jailbreaks and prompt injections](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) | 28/12/2026 | Mục 5 |
| Đổi `system`, `tools` hay message cũ làm block thinking phía sau mất hiệu lực; có thành 400 hay không tuỳ model | [Prefix checks on thinking blocks](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks) | 28/12/2026 | "Điều gì đã thay đổi" |
| `tool_choice` `none`; model nào từ chối `any` và `tool` | [Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) | 28/12/2026 | Mục 5, "Điều gì đã thay đổi" |
| Truy vấn ngắn và rộng trước, rồi thu hẹp; agent dùng khoảng 4 lần, hệ nhiều agent khoảng 15 lần token của chat; khi nào nhiều agent không hợp | [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system) | 28/12/2026 | Mục 2, 5 |

## Khác biệt cần biết

- **Tool kho bị lỗi.** Trang Search results khuyên trả một block text cho cả "tìm bị lỗi" lẫn "không có gì". Trang Handle tool calls khuyên `is_error: true` khi tool lỗi. Module dùng `is_error` cho lỗi, để Claude không nhầm hai chuyện. Cả hai cách đều không ném exception.
- **Tìm web với `output_config.format`.** Request không lỗi, khác với citations trên tài liệu. Nhưng bạn mất hết trích dẫn, nên module không dùng cách này để lấy bằng chứng.
- **`allowed_domains` có đường dẫn.** Docs ghi `example.com/blog` khớp mọi thứ phía sau đường dẫn đó, và không nói `example.com/blogger` có khớp không. Hàm `mien_duoc_phep` của module từ chối mục có đường dẫn, nên không phải đoán.
- **Số cổng.** Docs không nói URL có cổng được so thế nào. Bỏ qua cổng là lựa chọn của module.
- **Lần tìm bị lỗi trong `usage`.** Docs nói lần đó không tính phí, không nói `web_search_requests` có đếm nó không. Mock không đếm.

## Chi phí ước tính

Script 03, 04, 05 không bao giờ gọi API thật. Với `claude-haiku-5-5` và `MAX_TOKENS=1024`:

- Script 01: 2 lời gọi. Output tối đa 2 × 1.024 × $0,50/MTok ≈ $0,001. Input vài nghìn token, dưới $0,001.
- Script 02: tối đa 4 lời gọi. Output tối đa ≈ $0,002, input dưới $0,001.

Tổng dưới $0,01. Trợ lý ở mục 5 nếu bạn nối với web thật: mỗi lượt tìm $0,01, nên trần mặc định `tran_usd=0.15` cho khoảng 14 lượt tìm. Đây là ước tính, chưa đo bằng API thật.
