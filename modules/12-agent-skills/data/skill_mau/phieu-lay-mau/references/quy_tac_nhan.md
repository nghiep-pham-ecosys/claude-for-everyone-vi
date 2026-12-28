# Quy tắc nhãn chai mẫu

Sổ tay ghi: mã mẫu theo dạng **điểm-ngày-số thứ tự**, ví dụ `SX03-20261012-01`, cùng giờ lấy mẫu và tên người lấy.

Sổ tay chỉ có một ví dụ. Skill này đọc ví dụ đó thành ba luật rõ ràng:

| Phần | Luật | Ví dụ |
|---|---|---|
| Điểm | Hai chữ cái in hoa không dấu, rồi hai chữ số | `SX03` |
| Ngày | Tám chữ số: năm, tháng, ngày. Ngày phải có thật | `20261012` là 12/10/2026 |
| Số thứ tự | Hai chữ số, từ `01` tới `99`, đánh lại từ `01` cho mỗi điểm và mỗi ngày | `01` |

Ba phần nối bằng dấu `-`. Không có khoảng trắng.

## Lỗi hay gặp

| Viết sai | Vì sao | Sửa thành |
|---|---|---|
| `SX03-12102026-01` | Ngày viết theo thứ tự ngày, tháng, năm | `SX03-20261012-01` |
| `SX03-20261012-1` | Số thứ tự thiếu một chữ số | `SX03-20261012-01` |
| `sx03-20261012-01` | Chữ thường | `SX03-20261012-01` |
| `SX03-20260231-01` | Tháng 2 năm 2026 chỉ có 28 ngày | Xem lại ngày lấy mẫu |

Nhãn không chứa giờ lấy và tên người lấy. Hai mục đó ghi riêng trên chai và trên phiếu.
