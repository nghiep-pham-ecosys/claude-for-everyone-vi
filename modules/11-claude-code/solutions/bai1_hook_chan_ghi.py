"""Bài 1 — viết hook PreToolUse chặn ghi vào các thư mục được bảo vệ. (LỜI GIẢI)"""
import json
import os
import sys
from pathlib import Path

O_DUONG_DAN = {"Edit": "file_path", "Write": "file_path", "NotebookEdit": "notebook_path"}


def lay_chuoi(bang, khoa):
    if not isinstance(bang, dict) or not isinstance(bang.get(khoa), str) or not bang[khoa].strip():
        raise ValueError(f"thiếu {khoa}")
    return bang[khoa]


def ben_trong(p, thu_muc):
    a, b = ([x.casefold() for x in Path(q).parts] for q in (p, thu_muc))
    return a[:len(b)] == b


def main():
    bao_ve = sys.argv[1:]
    if not bao_ve:
        raise ValueError("chưa khai báo thư mục cần bảo vệ")
    goc = lay_chuoi(dict(os.environ), "CLAUDE_PROJECT_DIR")
    su_kien = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    tool = lay_chuoi(su_kien, "tool_name")
    if tool not in O_DUONG_DAN:
        return 0
    p = lay_chuoi(su_kien.get("tool_input"), O_DUONG_DAN[tool])
    if not os.path.isabs(p):
        p = os.path.join(lay_chuoi(su_kien, "cwd"), p)
    for ten in bao_ve:
        cam = os.path.join(goc, ten)
        # Đường dẫn như được viết, và nơi nó thật sự trỏ tới: dính một trong hai là chặn
        if ben_trong(os.path.normpath(p), os.path.normpath(cam)) or ben_trong(os.path.realpath(p), os.path.realpath(cam)):
            print(f"Chặn: {ten} là thư mục chỉ đọc.", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        ma = main()
    except Exception as loi:  # noqa: BLE001 - không chắc thì chặn
        print(f"Chặn: không đọc được sự kiện ({loi!r}).", file=sys.stderr)
        ma = 2
    sys.exit(ma)
