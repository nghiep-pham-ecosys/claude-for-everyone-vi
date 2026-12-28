# Dự án mẫu: nhật ký lò nung

Phòng thí nghiệm hư cấu. Mọi số liệu đều bịa. Chỉ dẫn này chỉ dành cho thư mục `du_an_mau/`.

## Lệnh

- Xem thống kê: `python3 thong_ke_lo.py`. Chỉ in ra màn hình, không ghi file.

## Dữ liệu

- `data/goc/` là số liệu gốc từ máy đo. Không sửa, không xoá, không đổi tên file ở đây.
- Kết quả tính toán ghi vào `data/da_xu_ly/`. Tạo thư mục này nếu chưa có.
- Quy ước tên cột và đơn vị: @docs/quy_uoc_so_lieu.md

## Code

- Python 3.11 trở lên, chỉ dùng thư viện chuẩn.
- Tên hàm và biến viết tiếng Việt không dấu, dạng `snake_case`.
- Sửa `thong_ke_lo.py` xong thì chạy lại lệnh ở mục "Lệnh" và kiểm dòng `số lần đo`.
