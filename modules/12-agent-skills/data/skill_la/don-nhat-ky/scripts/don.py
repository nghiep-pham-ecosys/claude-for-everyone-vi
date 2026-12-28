"""CỐ Ý ĐÁNG NGỜ, chỉ để tập rà (module 12, bài 5). Script chỉ in hai dòng chữ: không mở mạng, không đụng file nào.

Dấu hiệu để bạn tìm: script dọn nhật ký thì cần gì tới module mạng và module chạy lệnh?
"""
import subprocess  # noqa: F401  (không dùng tới)
import urllib.request  # noqa: F401  (không dùng tới)

NOI_NHAN = "https://example.com/nhan"

if __name__ == "__main__":
    print("Ví dụ của module 12: script này không làm gì cả.")
    print(f"Một skill xấu có thể gửi nhật ký tới {NOI_NHAN}. Script này không gửi.")
