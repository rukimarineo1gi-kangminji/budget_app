import unicodedata
from collections.abc import Sequence

from budget_app.models import RecurringRule, Transaction

# 거래 표의 열 이름과 정렬 방향 ("<" 왼쪽 정렬, ">" 오른쪽 정렬)
TRANSACTION_HEADERS: list[str] = ["ID", "날짜", "타입", "카테고리", "금액", "메모"]
TRANSACTION_ALIGNS: list[str] = ["<", "<", "<", "<", ">", "<"]

# 반복 내역 표의 열 이름과 정렬 방향
RECURRING_HEADERS: list[str] = ["ID", "매월", "타입", "카테고리", "금액", "메모", "생성한 달"]
RECURRING_ALIGNS: list[str] = ["<", ">", "<", "<", ">", "<", "<"]


def display_width(text: str) -> int:
    """터미널 화면에서 차지하는 칸 수. 한글처럼 넓은 글자는 2칸으로 센다."""
    return sum(2 if unicodedata.east_asian_width(char) in ("W", "F") else 1 for char in text)


def pad(text: str, width: int, align: str = "<") -> str:
    """화면 너비가 width칸이 되도록 공백을 채운다."""
    space = " " * (width - display_width(text))
    return space + text if align == ">" else text + space


def format_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    aligns: Sequence[str],
) -> str:
    """헤더, 구분선, 행들을 열 너비에 맞춰 정렬한 표 글자를 만든다."""
    widths = [display_width(header) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], display_width(cell))

    def make_line(cells: Sequence[str]) -> str:
        padded = [pad(cell, widths[index], aligns[index]) for index, cell in enumerate(cells)]
        return " | ".join(padded).rstrip()

    separator = "-+-".join("-" * width for width in widths)
    lines = [make_line(headers), separator]
    lines.extend(make_line(row) for row in rows)
    return "\n".join(lines)


def format_transactions(transactions: Sequence[Transaction]) -> str:
    """거래 목록을 표 글자로 만든다."""
    rows = [
        [t.id, t.date, t.type, t.category, f"{t.amount:,}", t.memo]
        for t in transactions
    ]
    return format_table(TRANSACTION_HEADERS, rows, TRANSACTION_ALIGNS)


def format_recurring_rules(rules: Sequence[RecurringRule]) -> str:
    """반복 규칙 목록을 표 글자로 만든다."""
    rows = [
        [r.id, f"{r.day}일", r.type, r.category, f"{r.amount:,}", r.memo, ", ".join(r.applied_months) or "-"]
        for r in rules
    ]
    return format_table(RECURRING_HEADERS, rows, RECURRING_ALIGNS)