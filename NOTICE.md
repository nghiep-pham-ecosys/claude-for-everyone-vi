# NOTICE — nguồn tham khảo và giấy phép

Repo này **liên kết** tới tài nguyên dưới đây; không sao chép trừ khi ghi rõ. Giấy phép kiểm ngày **28/12/2026** ở link trong bảng.

| Nguồn | Giấy phép | Cách dùng trong repo |
|---|---|---|
| anthropics/claude-cookbooks | MIT ([LICENSE](https://github.com/anthropics/claude-cookbooks/blob/main/LICENSE)) | Có thể chuyển thể; giữ thông báo bản quyền tại file được chuyển thể |
| anthropics/claude-quickstarts | MIT ([LICENSE](https://github.com/anthropics/claude-quickstarts/blob/main/LICENSE)) | Như trên |
| anthropics/anthropic-sdk-python | Bản 1.17.0 repo đang cài: MIT ([PyPI](https://pypi.org/project/anthropic/1.17.0/)). Từ bản 2.0.0 (21/10/2026): Apache 2.0 ([LICENSE](https://github.com/anthropics/anthropic-sdk-python/blob/main/LICENSE)) | Dependency |
| anthropics/anthropic-sdk-typescript | Apache 2.0 trên `main` ([LICENSE](https://github.com/anthropics/anthropic-sdk-typescript/blob/main/LICENSE)) | Chưa dùng |
| anthropics/skills | Khác nhau theo từng phần, xem bảng dưới | Chỉ dùng phần Apache 2.0, giữ `LICENSE.txt` và thông báo bản quyền |
| anthropics/courses | **CC BY-NC 4.0** ([LICENSE](https://github.com/anthropics/courses/blob/master/LICENSE)), archived 15/9/2026 | Chỉ liên kết |
| anthropics/prompt-eng-interactive-tutorial | **Không khai báo giấy phép ở gốc** ([repo](https://github.com/anthropics/prompt-eng-interactive-tutorial)) | Chỉ liên kết |
| anthropics/claude-code | Độc quyền ([LICENSE.md](https://github.com/anthropics/claude-code/blob/main/LICENSE.md)) | Chỉ liên kết |

### anthropics/skills theo từng phần

Repo này không có file LICENSE ở gốc. Mỗi skill có giấy phép riêng. Kiểm ngày 28/12/2026 tại commit [`719bc4d`](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070).

| Phần | Giấy phép | Nguồn |
|---|---|---|
| Skill tài liệu: `skills/docx`, `skills/pdf`, `skills/pptx`, `skills/xlsx` | Apache 2.0, đổi từ 06/11/2026 | [README](https://github.com/anthropics/skills/blob/main/README.md), [`docx/LICENSE.txt`](https://github.com/anthropics/skills/blob/main/skills/docx/LICENSE.txt), [`pdf/LICENSE.txt`](https://github.com/anthropics/skills/blob/main/skills/pdf/LICENSE.txt), [`pptx/LICENSE.txt`](https://github.com/anthropics/skills/blob/main/skills/pptx/LICENSE.txt), [`xlsx/LICENSE.txt`](https://github.com/anthropics/skills/blob/main/skills/xlsx/LICENSE.txt), [commit đổi giấy phép](https://github.com/anthropics/skills/commit/2c5958ecac7cee2b583967a2c4981d0f4a75c579) |
| 14 skill khác có `LICENSE.txt` riêng (ví dụ `skill-creator`, `mcp-builder`, `claude-api`) | Apache 2.0 | `LICENSE.txt` trong [từng thư mục](https://github.com/anthropics/skills/tree/main/skills) |
| Font trong `skills/canvas-design/canvas-fonts` | SIL Open Font License 1.1 | File `*-OFL.txt` trong [thư mục font](https://github.com/anthropics/skills/tree/main/skills/canvas-design/canvas-fonts) |
| Thành phần bên thứ ba (imageio, FFmpeg, Pillow, font) | Theo từng thành phần: BSD, GPL v3, HPND, OFL | [THIRD_PARTY_NOTICES.md](https://github.com/anthropics/skills/blob/main/THIRD_PARTY_NOTICES.md) |
| `skills/doc-coauthoring`, `template/`, `spec/` | **Không thấy file giấy phép**; README chỉ nói "nhiều skill" là Apache 2.0 | [`doc-coauthoring`](https://github.com/anthropics/skills/tree/main/skills/doc-coauthoring). Chỉ liên kết |

## Dữ liệu mẫu tự tạo

| File | Nguồn | Giấy phép |
|---|---|---|
| `capstones/c2-trich-xuat-pdf/data/bao_cao_thi_nghiem.pdf` | Repo tự sinh bằng `data/tao_pdf_mau.py` (24/10/2026). Số liệu bịa, không lấy từ tài liệu nào | Nội dung CC BY 4.0, script MIT |
| `modules/04-rag/data/so_tay/*.md` | Repo tự viết (09/11/2026): sổ tay hư cấu của một phòng thí nghiệm môi trường. Tên máy (MD-300), mã lỗi, mã thiết bị và mọi con số đều bịa; không dùng làm quy trình thật | CC BY 4.0 |
| `modules/08-agents-workflows/data/99_ghi_chu_ca_dem.md` | Repo tự viết (18/11/2026): trang sổ tay hư cấu có một câu chỉ dẫn chèn vào, để minh hoạ nội dung tool không đáng tin. Mọi con số đều bịa | CC BY 4.0 |
| `modules/11-claude-code/du_an_mau/`, `modules/11-claude-code/data/` | Repo tự viết (28/12/2026): dự án và số liệu lò nung hư cấu; JSON sự kiện hook và kết quả `claude -p` viết tay theo tên trường trong docs Claude Code. Mọi con số đều bịa | Nội dung CC BY 4.0, code MIT |
| `modules/12-agent-skills/data/**` | Repo tự viết (28/12/2026): skill mẫu, skill cố ý sai và một skill cố ý đáng ngờ nhưng vô hại. Phòng thí nghiệm hư cấu, không chép từ `anthropics/skills` | Nội dung CC BY 4.0, script MIT |
| `modules/13-evals/data/*` | Repo tự viết (28/12/2026): câu hỏi về sổ tay hư cấu của module 04, câu trả lời, nhãn và điểm viết tay. Không có câu nào do Claude trả lời | CC BY 4.0 |
| `modules/14-production/data/` | Repo tự viết (28/12/2026): ghi chú ca đêm hư cấu, một phần có câu chỉ dẫn chèn vào để thử lớp bảo vệ. Mọi con số đều bịa | CC BY 4.0 |
| `modules/15-nghien-cuu/data/**` | Repo tự viết (28/12/2026): ba báo cáo kỹ thuật và ba kết quả web hư cấu, số liệu bịa, chỉ dùng tên miền ví dụ. Một kết quả là quảng cáo, một kết quả có chỉ dẫn cài sẵn để dạy an toàn | CC BY 4.0 |

## Nội dung đã chuyển thể

_(chưa có)_ — mỗi mục thêm vào phải ghi: file nguồn, commit, giấy phép, thay đổi đã làm.
