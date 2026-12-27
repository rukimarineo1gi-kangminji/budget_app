from dataclasses import asdict, dataclass, field    # import는 "다른 곳에 이미 만들어진 도구를 가져와서 쓰겠다"는 뜻
from typing import Any

# 허용되는 거래 타입
TRANSACTION_TYPES: tuple[str, ...] = ("income", "expense")  # 이름을 전부 대문자로 쓰는 건 "이 값은 바꾸지 않는 고정값(상수)"이라는 파이썬 관례


@dataclass
class Transaction:
    """거래 내역 1건을 나타내는 데이터 구조"""

    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Transaction 객체를 파일 저장용 딕셔너리로 바꾼다."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transaction":
        """파일에서 읽은 딕셔너리를 Transaction 객체로 바꾼다."""
        return cls(
            id=data["id"],
            type=data["type"],
            date=data["date"],
            amount=int(data["amount"]),
            category=data["category"],
            memo=data.get("memo", ""),
            tags=list(data.get("tags", [])),
        )

@dataclass
class RecurringRule:
    """반복 내역 규칙 1건 (예: 매월 25일 월급)"""

    id: str
    type: str
    day: int
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)
    applied_months: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """RecurringRule 객체를 파일 저장용 딕셔너리로 바꾼다."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RecurringRule":
        """파일에서 읽은 딕셔너리를 RecurringRule 객체로 바꾼다."""
        return cls(
            id=data["id"],
            type=data["type"],
            day=int(data["day"]),
            amount=int(data["amount"]),
            category=data["category"],
            memo=data.get("memo", ""),
            tags=list(data.get("tags", [])),
            applied_months=list(data.get("applied_months", [])),
        )