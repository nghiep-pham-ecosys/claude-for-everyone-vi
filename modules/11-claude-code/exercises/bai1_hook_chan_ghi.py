"""Bài 1 — viết hook PreToolUse chặn ghi vào các thư mục được bảo vệ.

File này là một CHƯƠNG TRÌNH, được chạy như process con:
    python bai1_hook_chan_ghi.py data/goc data/hieu_chuan      (sự kiện JSON ở stdin)

- Tham số dòng lệnh: một hoặc nhiều thư mục cần bảo vệ, tính từ gốc dự án. Gốc dự án là biến môi trường
  CLAUDE_PROJECT_DIR. Không có tham số nào, hoặc thiếu biến này: thoát 2 (cấu hình sai thì chặn, không cho qua).
- Đường dẫn nằm ở tool_input.file_path với tool Edit và Write, tool_input.notebook_path với NotebookEdit.
  Tool khác: thoát 0.
- Đường dẫn tương đối thì tính từ trường `cwd` của sự kiện (thiếu cwd: thoát 2).
- Nằm trong một thư mục được bảo vệ: thoát 2 và in lý do ra stderr, lý do có tên thư mục đó như ở tham số.
  Phải bắt được cả đường dẫn có `..`, đường dẫn đi qua liên kết tượng trưng (symbolic link) trỏ vào thư mục
  được bảo vệ, và file nằm trong thư mục được bảo vệ nhưng là liên kết trỏ ra ngoài.
  Không phân biệt hoa thường (DATA/GOC cũng chặn). data/goc2 thì KHÔNG phải data/goc.
- Ngoài các thư mục đó: thoát 0, không in gì ra stdout.
- JSON hỏng, không phải object, thiếu trường, sai kiểu, mọi lỗi khác: thoát 2 và có lý do ở stderr.

Đừng mở du_an_mau/.claude/hooks/ trước khi thử tự viết.
Để ý: file chưa làm này thoát mã 1 vì exception. Với Claude Code, mã 1 KHÔNG chặn.

Chấm:  CHAM=exercises uv run pytest modules/11-claude-code -q
"""
import sys


def main() -> int:
    raise NotImplementedError("TODO: bài 1")


if __name__ == "__main__":
    sys.exit(main())
