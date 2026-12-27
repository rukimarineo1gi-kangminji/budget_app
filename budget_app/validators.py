from datetime import datetime

from budget_app.models import TRANSACTION_TYPES


class AppError(Exception):
    """사용자에게 보여줄 오류. 원인(message)과 해결 힌트(hint)를 함께 담는다."""

    def __init__(self, message: str, hint: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint


def validate_date(value: str) -> str:
    """YYYY-MM-DD 형식이고 실제로 존재하는 날짜인지 검사한다."""
    value = value.strip()
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
        if parsed.strftime("%Y-%m-%d") != value:
            raise ValueError
    except ValueError:
        raise AppError(
            "날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).",
            "예: 2024-01-15",
        ) from None
    return value


def validate_month(value: str) -> str:
    """YYYY-MM 형식의 월인지 검사한다."""
    value = value.strip()
    try:
        parsed = datetime.strptime(value, "%Y-%m")
        if parsed.strftime("%Y-%m") != value:   # 이 글자를 이 형식의 날짜로 읽어 봐
            raise ValueError
    except ValueError:
        raise AppError(
            "월 형식이 올바르지 않습니다 (YYYY-MM).",
            "예: 2024-01",
        ) from None
    return value


def validate_type(value: str) -> str:
    """income 또는 expense인지 검사한다."""
    value = value.strip()
    if value not in TRANSACTION_TYPES:
        raise AppError(
            f"허용되지 않은 타입입니다: '{value}'",
            "income 또는 expense 중 하나를 입력하세요.",
        )
    return value


def validate_amount(value: str) -> int:
    """양의 정수인지 검사하고 정수로 바꿔서 돌려준다."""
    value = value.strip()
    try:
        amount = int(value) # 글자를 정수로 바꿔 본다
    except ValueError:  # 바꾸다가 ValueError가 나면
        raise AppError( # 내가 만든 AppError로 바꿔서 던진다
            "금액은 정수로 입력해야 합니다.",
            "쉼표, 소수점, 단위 없이 숫자만 입력하세요. 예: 15000",
        ) from None
    if amount <= 0:
        raise AppError(
            "금액은 0보다 커야 합니다.",
            "양수로 입력하세요. 예: 15000",
        )
    return amount


def validate_category(value: str, categories: list[str]) -> str:
    """등록된 카테고리 목록에 있는지 검사한다."""
    value = value.strip()   # 앞뒤 공백 제거
    if value not in categories:
        raise AppError(
            f"등록되지 않은 카테고리입니다: '{value}'",
            f"등록된 카테고리: {', '.join(categories)} / 새 카테고리는 category add로 등록하세요.",
        )
    return value


def parse_tags(value: str) -> list[str]:
    """쉼표로 구분된 문자열을 태그 목록으로 바꾼다. 빈 태그는 버린다."""
    return [tag.strip() for tag in value.split(",") if tag.strip()]


def validate_day(value: str) -> int:
    """매월 며칠인지(1~31) 검사하고 정수로 돌려준다."""
    value = value.strip()
    try:
        day = int(value)
    except ValueError:
        raise AppError("날짜(일)는 숫자로 입력해야 합니다.", "1부터 31 사이의 숫자를 입력하세요. 예: 25") from None
    if not 1 <= day <= 31:
        raise AppError("날짜(일)는 1부터 31 사이여야 합니다.", "예: 25 (없는 날짜는 그 달의 마지막 날로 생성됩니다)")
    return day