"""Module 11, bài 5 — dựng lệnh `claude -p` có giới hạn và đọc JSON kết quả mẫu.

Script chỉ IN lệnh ra màn hình, không chạy nó. Các file trong data/ket_qua/ viết tay theo trường ghi trong docs.
Không gọi Claude, không cần API key.

Chạy:  uv run python modules/11-claude-code/python/05_khong_tuong_tac.py
"""
from __future__ import annotations

import json
import shlex
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from du_an import DATA, doc_json

QUA_RONG = {"*", "mcp__*", "Bash", "Bash(*)", "Edit", "Write"}  # luật của khoá học cho việc chạy không người canh


def tao_lenh(cau_hoi: str, cong_cu: list[str], *, toi_da_luot: int, tran_usd: float,
             schema: dict[str, Any] | None = None) -> list[str]:
    """Danh sách tham số cho subprocess.run(...): không ghép chuỗi, nên câu hỏi không thành cú pháp shell."""
    if not cau_hoi.strip() or cau_hoi.startswith("-"):
        raise ValueError("câu hỏi rỗng hoặc bắt đầu bằng '-' (dễ bị hiểu là cờ)")
    if rong := QUA_RONG & set(cong_cu):
        raise ValueError(f"luật quá rộng khi không có người duyệt: {sorted(rong)}")
    if toi_da_luot < 1 or tran_usd <= 0:
        raise ValueError("phải đặt trần lượt và trần chi phí")
    lenh = ["claude", "-p", cau_hoi, "--permission-mode", "dontAsk"]
    if cong_cu:
        lenh += ["--allowedTools", *cong_cu]
    lenh += ["--max-turns", str(toi_da_luot), "--max-budget-usd", f"{tran_usd:.2f}", "--output-format", "json"]
    if schema is not None:
        lenh += ["--json-schema", json.dumps(schema, ensure_ascii=False)]
    return lenh


def main() -> None:
    print("1) Lệnh có giới hạn (chỉ in, không chạy)")
    print("   " + shlex.join(tao_lenh("Lò LN-1200 tuần này trống lúc nào?", ["Read", "mcp__ptn__tra_lich"],
                                      toi_da_luot=5, tran_usd=0.10)))
    try:
        tao_lenh("Dọn thư mục", ["Bash"], toi_da_luot=5, tran_usd=0.10)
    except ValueError as loi:
        print(f"   Từ chối dựng lệnh: {loi}")

    print("\n2) Các trường cần nhìn trong kết quả")
    print(f"   {'file':<16}{'subtype':<18}{'is_error':<10}{'structured_output':<19}{'từ chối':<9}total_cost_usd")
    for f in sorted((DATA / "ket_qua").glob("*.json")):
        kq = doc_json(f)
        print(f"   {f.stem:<16}{kq['subtype']:<18}{kq['is_error']!s:<10}"
              f"{'có' if 'structured_output' in kq else 'không':<19}{len(kq['permission_denials']):<9}"
              f"{kq['total_cost_usd']}")
    print("\n   loi_api: subtype là success nhưng is_error là true. Chỉ nhìn subtype thì bạn đọc nhầm lỗi thành trả lời.")
    print("   thieu_cau_truc: chạy xong, không lỗi, mà không có structured_output. Kiểm trường này trước khi dùng.")
    print("   bi_tu_choi: chạy xong nhưng có tool bị từ chối. Việc bạn nhờ có thể chưa xong.")
    print("   Bài 3 viết hàm đọc các trường hợp này.")


if __name__ == "__main__":
    main()
