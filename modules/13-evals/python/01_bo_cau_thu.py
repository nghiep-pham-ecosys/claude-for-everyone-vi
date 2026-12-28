"""Bài 1 — tiêu chí và bộ câu thử: kiểm file dữ liệu bằng code trước khi tin bất kỳ điểm nào.

Không gọi Claude. Bộ câu thử cũng là code: sai đáp án mẫu thì mọi điểm phía sau đều sai.

Chạy:  uv run python modules/13-evals/python/01_bo_cau_thu.py
"""
from __future__ import annotations

import copy
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bo_eval import SO_TAY, doc_cau_hoi, doc_trang  # noqa: E402
from cham_claude import TIEU_CHI  # noqa: E402
from cham_code import cham  # noqa: E402

LOAI = {"so": "một số có đơn vị", "khoang": "một khoảng", "khong_co": "sổ tay không trả lời được",
        "giai_thich": "giải thích, chấm bằng Claude"}
NHOM = {"sua_prompt": "được nhìn khi sửa prompt", "giu_rieng": "chỉ dùng để kiểm lại"}


def _co_tu(tu: str, text: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(tu)}(?!\w)", text, re.IGNORECASE) is not None


def kiem_bo_cau(ds: list[dict[str, Any]]) -> list[str]:
    """Danh sách lỗi của bộ câu. Rỗng là dùng được."""
    loi = [f"id trùng: {i}" for i, n in Counter(c["id"] for c in ds).items() if n > 1]
    ca_so_tay = "\n".join(p.read_text("utf-8") for p in sorted(SO_TAY.glob("*.md")))
    for c in ds:
        ten = c["id"]
        if c["loai"] not in LOAI or c["nhom"] not in NHOM:
            loi.append(f"{ten}: loại hoặc nhóm lạ")
            continue
        if not (SO_TAY / f"{c['trang']}.md").is_file():
            loi.append(f"{ten}: không có trang {c['trang']}")
            continue
        if c["loai"] == "khong_co":
            # Chỉ là lưới lọc: từ khoá vắng mặt chưa chứng minh sổ tay không trả lời. Người viết vẫn phải đọc trang
            if not c.get("tu_vang"):
                loi.append(f"{ten}: cần tu_vang để kiểm là sổ tay không nói tới")
            loi += [f"{ten}: sổ tay CÓ nhắc '{t}', kiểm lại câu này" for t in c.get("tu_vang", []) if _co_tu(t, ca_so_tay)]
        elif not c.get("trich") or c["trich"] not in doc_trang(c["trang"]):
            loi.append(f"{ten}: câu trích không có nguyên văn trong trang {c['trang']}")
        if c["loai"] == "giai_thich":
            if not c.get("tieu_chi") or set(c["tieu_chi"]) - set(TIEU_CHI):
                loi.append(f"{ten}: tiêu chí thiếu hoặc lạ")
            continue
        # Đáp án mẫu phải qua được chính hàm chấm của nó; câu trích từ sổ tay cũng vậy
        if not cham(c, c["dap_an_mau"]):
            loi.append(f"{ten}: đáp án mẫu trượt hàm chấm")
        if c["loai"] != "khong_co" and not cham(c, c.get("trich", "")):
            loi.append(f"{ten}: đáp án không khớp số liệu trong câu trích")
    if not any(c["loai"] == "khong_co" for c in ds):
        loi.append("cả bộ: không có câu nào mà hệ thống phải nói 'không có thông tin'")
    if {c["nhom"] for c in ds} != set(NHOM):
        loi.append("cả bộ: cần cả hai nhóm, sua_prompt và giu_rieng")
    return loi


def main() -> None:
    ds = doc_cau_hoi()
    print(f"1) Bộ câu thử: {len(ds)} câu (nhỏ hơn mức nên dùng: 20-50 câu là điểm khởi đầu tốt)")
    for c in ds:
        print(f"   {c['id']}  {c['loai']:<11}{c['nhom']:<11} {c['cau_hoi']}\n        đáp án mẫu: {c['dap_an_mau']}")
    print("\n2) Cân bằng")
    for khoa, bang in (("loai", LOAI), ("nhom", NHOM)):
        dem = Counter(c[khoa] for c in ds)
        for ten, y in bang.items():
            print(f"   {ten:<11}{dem[ten]:>3} câu  ({y})")
    print(f"\n3) Kiểm bộ câu: {kiem_bo_cau(ds) or 'không có lỗi'}")

    print("\n4) Bốn lỗi cố ý, để xem bước kiểm bắt được gì")
    hong = copy.deepcopy(ds)
    hong[0]["dap_an"]["so"] = 50                      # người soạn gõ nhầm đáp án
    hong[4]["trich"] = "Độ đục: trong 48 giờ"         # trích theo trí nhớ
    hong[6]["dap_an_mau"] = "Khoảng một khắc."         # đáp án mẫu mà chính hàm chấm không đọc được
    hong[9]["tu_vang"] = ["pin"]                      # tưởng sổ tay không nói, thật ra có
    for loi in kiem_bo_cau(hong):
        print("   -", loi)


if __name__ == "__main__":
    main()
