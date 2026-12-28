---
name: phieu-lay-mau
description: Lập phiếu lấy mẫu nước mặt theo sổ tay phòng thí nghiệm và kiểm mã nhãn trên chai. Dùng khi người dùng cần viết phiếu lấy mẫu, đặt mã cho chai mẫu nước sông, hồ, kênh, hoặc hỏi một nhãn như SX03-20261012-01 có đúng không.
compatibility: Cần Python 3.11 trở lên để chạy scripts/kiem_nhan.py. Chỉ dùng thư viện chuẩn, không cần mạng.
---

# Lập phiếu lấy mẫu nước mặt

Mọi đường dẫn dưới đây tính từ thư mục của skill này.

## Các bước

1. Lấy đủ thông tin: điểm lấy mẫu, ngày lấy, số chai, giờ lấy của từng chai, tên người lấy. Thiếu mục nào thì hỏi. Không tự đoán.
2. Đặt nhãn cho từng chai theo dạng điểm-ngày-số thứ tự, ví dụ `SX03-20261012-01`. Khi cần quy tắc chi tiết, **đọc** [quy tắc nhãn](references/quy_tac_nhan.md).
3. **Chạy** script để kiểm mọi nhãn. Không cần đọc mã nguồn của script:

   ```bash
   python scripts/kiem_nhan.py "SX03-20261012-01" "SX03-20261012-02"
   ```

4. Có dòng `SAI` thì sửa nhãn theo gợi ý trong dòng đó, rồi chạy lại. Chỉ viết phiếu khi mọi dòng là `ĐÚNG`.
5. Điền mẫu phiếu bên dưới.

## Mẫu phiếu

```markdown
# Phiếu lấy mẫu nước mặt

- Điểm lấy mẫu:
- Ngày lấy:
- Người lấy:

| Nhãn chai | Giờ lấy | pH tại chỗ | Nhiệt độ tại chỗ (°C) | DO tại chỗ (mg/L) |
|---|---|---|---|---|
```

Để trống ô chưa có số đo. Không điền số thay người đo.

## Nhắc người lấy mẫu

- Tráng chai ba lần bằng chính nước tại điểm lấy.
- Lấy ở độ sâu khoảng 30 cm, tránh váng nổi và bùn đáy.
- Đo pH, nhiệt độ và DO ngay tại chỗ.
