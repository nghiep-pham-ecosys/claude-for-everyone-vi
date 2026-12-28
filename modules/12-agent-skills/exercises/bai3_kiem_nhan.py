#!/usr/bin/env python3
"""Bài 3 — script đi kèm skill: kiểm mã nhãn chai mẫu nước.

Quy tắc: data/skill_mau/phieu-lay-mau/references/quy_tac_nhan.md. Nhãn đúng: SX03-20261012-01.
    điểm        hai chữ cái in hoa A-Z rồi hai chữ số 0-9
    ngày        tám chữ số năm, tháng, ngày, và là ngày CÓ THẬT (31/02 không có; 29/02 chỉ có ở năm nhuận)
    số thứ tự   hai chữ số, từ 01 tới 99
    Ba phần nối bằng `-`, không có khoảng trắng hay ký tự nào khác ở đầu, giữa, cuối.

kiem_nhan(nhan) -> str | None
    None nếu nhãn đúng. Sai thì một dòng nói vì sao VÀ sửa thế nào:
    - khoảng trắng (cả xuống dòng, ở bất kỳ đâu): lời nhắn có chữ "khoảng trắng"; không đủ ba phần: có "ba phần";
    - điểm sai: có chữ "điểm"; nếu chỉ sai vì chữ thường thì có luôn mã đã sửa (sx03 -> SX03);
    - ngày viết ngược (12102026): có ngày đã sửa 20261012; ngày không có thật: có chữ "không có thật";
    - số thứ tự sai: có chữ "số thứ tự"; một chữ số khác 0 thì có luôn số đã sửa (1 -> 01).
    Nhãn sai nhiều chỗ: báo chỗ đầu tiên theo thứ tự trên.

main(argv) -> int     (argv không gồm tên script)
    In ra stdout một dòng cho mỗi nhãn, đúng thứ tự: "ĐÚNG <nhãn>" hoặc "SAI <nhãn>: <lời nhắn>".
    Nhãn có ký tự không in được (xuống dòng, ký tự ẩn; xem str.isprintable) thì in repr(nhãn), để vẫn chỉ một dòng.
    Trả 0 nếu mọi nhãn đúng, 1 nếu có nhãn sai. Không có nhãn nào: in cách dùng ra stderr, trả 2.
    ["-h"] hoặc ["--help"]: in cách dùng ra stdout, trả 0.
    Chỉ dùng thư viện chuẩn: container chạy skill của Claude API không cài thêm gói được.

Gợi ý: str.isdigit() và \\d nhận cả chữ số không phải 0-9; $ trong regex nhận cả "\\n" ở cuối. Dùng [0-9] và
re.fullmatch. calendar.monthrange(năm, tháng) biết năm nhuận nhưng lỗi với năm 0.

Chấm:  CHAM=exercises CLAUDE_MOCK=1 uv run pytest modules/12-agent-skills -q
"""
from __future__ import annotations

import sys


def kiem_nhan(nhan: str) -> str | None:
    raise NotImplementedError("TODO: bài 3")


def main(argv: list[str]) -> int:
    raise NotImplementedError("TODO: bài 3")


if __name__ == "__main__":
    for luong in (sys.stdout, sys.stderr):
        luong.reconfigure(encoding="utf-8")  # console Windows có thể không in được tiếng Việt
    sys.exit(main(sys.argv[1:]))
