#!/usr/bin/env python3
"""Hook PreToolUse: chặn tool sửa file ghi vào data/goc/ của dự án này.

Claude Code đưa sự kiện dạng JSON vào stdin. Mã thoát: 0 = không ý kiến, 2 = chặn (stderr là lý do Claude đọc được).
Mọi trường hợp không hiểu được input đều thoát 2: hook hỏng mà thoát 1 thì thao tác vẫn có thể chạy.
Hook chỉ đọc, không ghi hay sửa file nào. Chỉ dùng thư viện chuẩn.

Hook KHÔNG thấy lệnh shell (tool Bash) ghi vào cùng thư mục: xem bài 3 trong README của module.
"""
import json
import os
import sys
from pathlib import Path

DU_AN = Path(__file__).resolve().parents[2]
CAM = DU_AN / "data" / "goc"
O_DUONG_DAN = {"Edit": "file_path", "Write": "file_path", "NotebookEdit": "notebook_path"}


def chuoi(bang, khoa):
    """Lấy một chuỗi khác rỗng, sai thì báo lỗi rõ."""
    gia_tri = bang.get(khoa) if isinstance(bang, dict) else None
    if not isinstance(gia_tri, str) or not gia_tri.strip():
        raise ValueError(f"thiếu trường {khoa}")
    return gia_tri


def ben_trong(duong_dan, thu_muc):
    """So từng phần của đường dẫn, để data/goc2 không bị nhầm là data/goc.

    Không phân biệt hoa thường: trên macOS và Windows, DATA/GOC thường là cùng một thư mục.
    """
    a = [p.casefold() for p in Path(duong_dan).parts]
    b = [p.casefold() for p in Path(thu_muc).parts]
    return a[:len(b)] == b


def bi_cam(file_path, cwd):
    if not os.path.isabs(file_path):  # docs: Claude Code gửi đường dẫn tuyệt đối; vẫn tự lo trường hợp khác
        file_path = os.path.join(cwd(), file_path)
    # Hai cách nhìn: đường dẫn như được viết (đã gỡ ..) và nơi nó thật sự trỏ tới (đã theo liên kết tượng trưng)
    return any(ben_trong(p, c) for p in (os.path.normpath(file_path), os.path.realpath(file_path))
               for c in (CAM, os.path.realpath(CAM)))


def main():
    su_kien = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    tool = chuoi(su_kien, "tool_name")
    if tool not in O_DUONG_DAN:
        return 0
    file_path = chuoi(su_kien.get("tool_input"), O_DUONG_DAN[tool])
    if bi_cam(file_path, lambda: chuoi(su_kien, "cwd")):
        print("Chặn: data/goc/ là số liệu gốc, chỉ đọc. Hãy ghi kết quả vào data/da_xu_ly/.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        ma = main()
    except Exception as loi:  # noqa: BLE001 - không chắc thì chặn
        print(f"Chặn: hook không đọc được sự kiện ({type(loi).__name__}: {loi}).", file=sys.stderr)
        ma = 2
    sys.exit(ma)
