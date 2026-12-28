"""Module 12 — skill hay thứ khác? Bốn câu hỏi, rồi chọn chỗ đặt một nhu cầu.

Bốn câu hỏi và thứ tự của chúng là cách rút gọn của module này, không phải luật của docs. Một nhu cầu có thể cần
hai thứ: MCP server cho Claude *khả năng* đọc dữ liệu, skill dạy *cách* dùng dữ liệu đó.

Chạy:  uv run python modules/12-agent-skills/python/01_chon_dung.py        ($0, không gọi Claude)
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NhuCau:
    viec: str
    phai_dung_moi_lan: bool = False    # phải xảy ra ở mọi lần, không để model quyết định
    phien_nao_cung_can: bool = False   # Claude cần biết ở mọi phiên
    can_he_thong_ngoai: bool = False   # cần đọc hoặc ghi ở nơi Claude chưa với tới
    nhieu_ung_dung: bool = False       # nhiều ứng dụng cùng dùng khả năng đó
    quy_trinh_lap_lai: bool = False    # nhiều bước, làm đi làm lại, không phải phiên nào cũng cần


def chon(n: NhuCau) -> list[tuple[str, str]]:
    """[(chỗ đặt, lý do)]. Không câu nào đúng thì một prompt thường là đủ."""
    out = []
    if n.phai_dung_moi_lan:
        out.append(("hook", "chạy theo sự kiện, không chờ Claude quyết định"))
    if n.phien_nao_cung_can:
        out.append(("CLAUDE.md", "nạp ở mọi phiên; giữ ngắn vì phiên nào cũng trả token"))
    if n.can_he_thong_ngoai:
        out.append(("MCP server", "một kết nối, nhiều ứng dụng dùng lại") if n.nhieu_ung_dung
                   else ("tool", "một hàm trong chính ứng dụng của bạn"))
    if n.quy_trinh_lap_lai:
        out.append(("skill", "dạy cách làm; thân chỉ nạp khi cần"))
    return out or [("prompt", "việc một lần, nói thẳng trong hội thoại")]


TINH_HUONG = [
    NhuCau("Viết phiếu lấy mẫu nước theo sổ tay, tuần nào cũng làm", quy_trinh_lap_lai=True),
    NhuCau("Chặn mọi lần sửa file kết quả đo gốc", phai_dung_moi_lan=True),
    NhuCau("Báo cáo của phòng luôn viết số thập phân bằng dấu phẩy", phien_nao_cung_can=True),
    NhuCau("Ứng dụng đặt lịch của phòng tra lịch máy đo", can_he_thong_ngoai=True),
    NhuCau("Ba ứng dụng khác nhau cùng đọc kho mẫu", can_he_thong_ngoai=True, nhieu_ung_dung=True),
    NhuCau("Đọc kho mẫu rồi viết báo cáo tháng theo mẫu của phòng", can_he_thong_ngoai=True, nhieu_ung_dung=True,
           quy_trinh_lap_lai=True),
    NhuCau("Dịch một email hỏi giá hoá chất"),
]


def main() -> None:
    for n in TINH_HUONG:
        print(f"- {n.viec}")
        for cho, ly_do in chon(n):
            print(f"    -> {cho}: {ly_do}")
    print("\nSkill là chỉ dẫn: Claude đọc và tự áp dụng. Luật phải đúng ở mọi lần thì đặt trong hook, đừng chỉ viết vào skill.")


if __name__ == "__main__":
    main()
