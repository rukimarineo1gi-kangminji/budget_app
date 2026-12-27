import calendar
import heapq
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from budget_app.models import RecurringRule, Transaction
from budget_app.repository import (
    DEFAULT_DATA_DIR,
    BudgetStore,
    CategoryStore,
    RecurringStore,
    TransactionRepository,
    create_backup_zip,
    format_id,
    read_csv,
    write_csv,
)
from budget_app.validators import (
    AppError,
    parse_tags,
    validate_amount,
    validate_category,
    validate_date,
    validate_month,
    validate_type,
)

# import/export에서 함께 쓰는 CSV 열 순서 (미션 스키마)
CSV_COLUMNS: list[str] = ["date", "type", "category", "amount", "memo", "tags"]
# import 시 반드시 있어야 하는 열 (memo, tags는 선택)
CSV_REQUIRED_COLUMNS: list[str] = ["date", "type", "category", "amount"]


def transaction_to_csv_row(transaction: Transaction) -> dict[str, Any]:
    """거래 1건을 CSV 한 줄용 딕셔너리로 바꾼다. tags는 쉼표로 이어 붙인다."""
    return {
        "date": transaction.date,
        "type": transaction.type,
        "category": transaction.category,
        "amount": transaction.amount,
        "memo": transaction.memo,
        "tags": ",".join(transaction.tags),
    }

def newest_first_key(transaction: Transaction) -> tuple[str, str]:
    """최신순 정렬 기준: 날짜가 늦을수록, 같은 날짜면 나중에 저장한 거래일수록 앞에 온다."""
    return (transaction.date, transaction.id)

def validate_period(
    date_from: str | None, date_to: str | None
) -> tuple[str | None, str | None]:
    """시작/끝 날짜 형식과 순서를 검사한다. 없는 값(None)은 그대로 둔다."""
    if date_from is not None:
        date_from = validate_date(date_from)
    if date_to is not None:
        date_to = validate_date(date_to)
    if date_from and date_to and date_from > date_to:
        raise AppError(
            "시작 날짜가 끝 날짜보다 늦습니다.",
            "--from에는 더 이른 날짜를, --to에는 더 늦은 날짜를 입력하세요.",
        )
    return date_from, date_to

def filter_transactions(
    transactions: Iterable[Transaction],
    *,
    month: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    category: str | None = None,
    tx_type: str | None = None,
    keyword: str | None = None,
    tag: str | None = None,
) -> Iterator[Transaction]:
    """조건에 맞는 거래만 하나씩 통과시킨다(제너레이터). 값이 None인 조건은 검사하지 않는다."""
    for transaction in transactions:
        if month is not None and not transaction.date.startswith(month):
            continue
        if date_from is not None and transaction.date < date_from:
            continue
        if date_to is not None and transaction.date > date_to:
            continue
        if category is not None and transaction.category != category:
            continue
        if tx_type is not None and transaction.type != tx_type:
            continue
        if keyword is not None and keyword not in transaction.memo:
            continue
        if tag is not None and tag not in transaction.tags:
            continue
        yield transaction

@dataclass
class MonthlySummary:
    """월별 요약 결과"""

    month: str
    transaction_count: int
    total_income: int
    total_expense: int
    top_expenses: list[tuple[str, int]]
    budget: int | None

    @property
    def balance(self) -> int:
        """잔액 = 총수입 - 총지출"""
        return self.total_income - self.total_expense

    @property
    def budget_usage_rate(self) -> float | None:
        """예산 대비 지출 비율(%). 예산이 없으면 None."""
        if self.budget is None:
            return None
        return self.total_expense / self.budget * 100

    @property
    def is_over_budget(self) -> bool:
        """예산을 초과했는지 여부"""
        return self.budget is not None and self.total_expense > self.budget


class LedgerService:
    """가계부 규칙을 처리한다. 저장소 3개를 조합해서 사용한다."""

    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self.categories = CategoryStore(data_dir)
        self.budgets = BudgetStore(data_dir)
        self.transactions = TransactionRepository(data_dir)
        self.recurring = RecurringStore(data_dir)

    # ── 카테고리 ──

    def list_categories(self) -> list[str]:
        """등록된 카테고리 목록을 돌려준다."""
        return self.categories.list_all()

    def add_category(self, name: str) -> str:
        """카테고리를 추가하고, 저장된 이름을 돌려준다."""
        name = name.strip()
        self.categories.add(name)
        return name

    def count_transactions_in_category(self, name: str) -> int:
        """해당 카테고리를 사용하는 거래 수를 센다."""
        return sum(1 for t in self.transactions.iter_all() if t.category == name)

    def remove_category(self, name: str) -> str:
        """카테고리를 삭제한다. 사용 중인 거래가 있으면 삭제를 막는다."""
        name = name.strip()
        count = self.count_transactions_in_category(name)
        if count > 0:
            raise AppError(
                f"'{name}' 카테고리를 사용하는 거래가 {count}건 있어 삭제할 수 없습니다.",
                "해당 거래의 카테고리를 update로 바꾸거나 delete로 삭제한 뒤 다시 시도하세요.",
            )
        self.categories.remove(name)
        return name

    # ── 거래 ──

    def add_transaction(
        self,
        date: str,
        tx_type: str,
        category: str,
        amount: int,
        memo: str = "",
        tags: list[str] | None = None,
    ) -> Transaction:
        """새 거래를 만들어 저장하고, 저장된 거래를 돌려준다."""
        validate_category(category, self.list_categories())
        transaction = Transaction(
            id=self.transactions.next_id(),
            type=tx_type,
            date=date,
            amount=amount,
            category=category,
            memo=memo,
            tags=tags or [],
        )
        self.transactions.add(transaction)
        return transaction

    def list_latest(self, limit: int) -> list[Transaction]:
        """최신순으로 limit개의 거래를 돌려준다. 파일 전체를 메모리에 올리지 않는다."""
        if limit <= 0:
            raise AppError("--limit은 1 이상이어야 합니다.", "예: --limit 5")
        return heapq.nlargest(limit, self.transactions.iter_all(), key=newest_first_key)

    def search(
        self,
        *,
        date_from: str | None = None,
        date_to: str | None = None,
        category: str | None = None,
        tx_type: str | None = None,
        keyword: str | None = None,
        tag: str | None = None,
    ) -> list[Transaction]:
        """조건을 검사한 뒤, 맞는 거래를 최신순으로 돌려준다."""
        date_from, date_to = validate_period(date_from, date_to)

        if category is not None:
            category = validate_category(category, self.list_categories())
        if tx_type is not None:
            tx_type = validate_type(tx_type)

        matched = filter_transactions(
            self.transactions.iter_all(),
            date_from=date_from,
            date_to=date_to,
            category=category,
            tx_type=tx_type,
            keyword=keyword,
            tag=tag,
        )
        return sorted(matched, key=newest_first_key, reverse=True)

    def delete_transaction(self, transaction_id: str) -> str:
        """거래를 삭제하고 삭제한 id를 돌려준다. 없는 id면 오류를 낸다."""
        transaction_id = transaction_id.strip()
        if not self.transactions.delete(transaction_id):
            raise AppError(
                f"없는 데이터입니다: id={transaction_id}",
                "list 또는 search 명령으로 거래 id를 확인하세요. 예: TX-000001",
            )
        return transaction_id

    def update_transaction(
        self,
        transaction_id: str,
        *,
        date: str | None = None,
        tx_type: str | None = None,
        category: str | None = None,
        amount: str | None = None,
        memo: str | None = None,
        tags: str | None = None,
    ) -> Transaction:
        """입력한 항목만 검사해서 수정하고, 수정된 거래를 돌려준다."""
        transaction_id = transaction_id.strip()
        if all(value is None for value in (date, tx_type, category, amount, memo, tags)):
            raise AppError(
                "수정할 항목이 없습니다.",
                "--date, --type, --category, --amount, --memo, --tags 중 하나 이상을 입력하세요. "
                "예: update --id TX-000001 --amount 20000",
            )

        transaction = self.transactions.find_by_id(transaction_id)
        if transaction is None:
            raise AppError(
                f"없는 데이터입니다: id={transaction_id}",
                "list 또는 search 명령으로 거래 id를 확인하세요. 예: TX-000001",
            )

        if date is not None:
            transaction.date = validate_date(date)
        if tx_type is not None:
            transaction.type = validate_type(tx_type)
        if category is not None:
            transaction.category = validate_category(category, self.list_categories())
        if amount is not None:
            transaction.amount = validate_amount(amount)
        if memo is not None:
            transaction.memo = memo.strip()
        if tags is not None:
            transaction.tags = parse_tags(tags)

        self.transactions.replace(transaction)
        return transaction

    # ── 예산 ──

    def set_budget(self, month: str, amount: str) -> tuple[str, int]:
        """월과 금액을 검사한 뒤 예산을 저장하고, 저장한 (월, 금액)을 돌려준다."""
        month = validate_month(month)
        budget_amount = validate_amount(amount)
        self.budgets.save(month, budget_amount)
        return month, budget_amount

    # ── 요약 ──

    def monthly_summary(self, month: str, top: int) -> MonthlySummary:
        """해당 월의 거래를 한 번만 훑어서 요약을 계산한다."""
        month = validate_month(month)
        if top <= 0:
            raise AppError("--top은 1 이상이어야 합니다.", "예: --top 3")

        count = 0
        total_income = 0
        total_expense = 0
        expense_by_category: dict[str, int] = {}

        for transaction in filter_transactions(self.transactions.iter_all(), month=month):
            count += 1
            if transaction.type == "income":
                total_income += transaction.amount
            else:
                total_expense += transaction.amount
                expense_by_category[transaction.category] = (
                    expense_by_category.get(transaction.category, 0) + transaction.amount
                )

        top_expenses = sorted(
            expense_by_category.items(),
            key=lambda item: (-item[1], item[0]),
        )[:top]

        return MonthlySummary(
            month=month,
            transaction_count=count,
            total_income=total_income,
            total_expense=total_expense,
            top_expenses=top_expenses,
            budget=self.budgets.get_amount(month),
        )
    # ── 가져오기 / 내보내기 ──

    def export_csv(
        self,
        out_path: Path,
        *,
        month: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> int:
        """조건에 맞는 거래를 CSV로 저장하고, 저장한 건수를 돌려준다."""
        if month is None and date_from is None and date_to is None:
            raise AppError(
                "내보낼 기간 조건이 없습니다.",
                "--month YYYY-MM 또는 --from YYYY-MM-DD --to YYYY-MM-DD 중 하나 이상을 입력하세요.",
            )
        if month is not None:
            month = validate_month(month)
        date_from, date_to = validate_period(date_from, date_to)

        rows = (
            transaction_to_csv_row(transaction)
            for transaction in filter_transactions(
                self.transactions.iter_all(),
                month=month,
                date_from=date_from,
                date_to=date_to,
            )
        )
        return write_csv(out_path, CSV_COLUMNS, rows)

    def import_csv(self, source: Path) -> tuple[int, list[str]]:
        """CSV의 거래를 한 줄씩 검사해서 저장한다.
        (가져온 건수, 건너뛴 줄의 사유 목록)을 돌려준다."""
        categories = self.list_categories()
        number = self.transactions.next_number()
        imported = 0
        skipped: list[str] = []

        for line_no, row in read_csv(source, CSV_REQUIRED_COLUMNS):
            try:
                transaction = Transaction(
                    id=format_id(number),
                    date=validate_date(row.get("date") or ""),
                    type=validate_type(row.get("type") or ""),
                    category=validate_category(row.get("category") or "", categories),
                    amount=validate_amount(row.get("amount") or ""),
                    memo=(row.get("memo") or "").strip(),
                    tags=parse_tags(row.get("tags") or ""),
                )
            except AppError as error:
                skipped.append(f"{line_no}번째 줄: {error.message}")
                continue
            self.transactions.add(transaction)
            number += 1
            imported += 1

        return imported, skipped

        # ── 백업 ──

    def backup(self, now: datetime | None = None) -> tuple[Path, list[str]]:
        """저장 파일 3개를 타임스탬프가 붙은 zip 파일 하나로 백업한다."""
        now = now or datetime.now()
        paths = [self.transactions.path, self.categories.path, self.budgets.path, self.recurring.path]
        backup_dir = self.transactions.path.parent / "backups"
        backup_path = backup_dir / f"backup_{now:%Y%m%d_%H%M%S}.zip"
        create_backup_zip(paths, backup_path)
        return backup_path, [path.name for path in paths]

        # ── 반복 내역 (보너스과제) ──

    def add_recurring(
        self,
        day: int,
        tx_type: str,
        category: str,
        amount: int,
        memo: str = "",
        tags: list[str] | None = None,
    ) -> RecurringRule:
        """반복 규칙을 등록하고, 등록한 규칙을 돌려준다."""
        validate_category(category, self.list_categories())
        rule = RecurringRule(
            id=self.recurring.next_id(),
            type=tx_type,
            day=day,
            amount=amount,
            category=category,
            memo=memo,
            tags=tags or [],
        )
        self.recurring.add(rule)
        return rule

    def list_recurring(self) -> list[RecurringRule]:
        """등록된 반복 규칙 목록을 돌려준다."""
        return self.recurring.list_all()

    def apply_recurring(self, month: str) -> tuple[list[Transaction], list[str]]:
        """규칙대로 해당 월의 거래를 만든다. (만든 거래 목록, 건너뛴 사유 목록)을 돌려준다."""
        month = validate_month(month)
        rules = self.recurring.list_all()
        if not rules:
            raise AppError("등록된 반복 내역이 없습니다.", "recurring add로 먼저 반복 내역을 등록하세요.")

        year, month_number = int(month[:4]), int(month[5:])
        last_day = calendar.monthrange(year, month_number)[1]
        categories = self.list_categories()
        number = self.transactions.next_number()
        created: list[Transaction] = []
        skipped: list[str] = []

        for rule in rules:
            if month in rule.applied_months:
                skipped.append(f"{rule.id}: {month}에 이미 생성했습니다.")
                continue
            if rule.category not in categories:
                skipped.append(f"{rule.id}: 카테고리 '{rule.category}'가 등록되어 있지 않습니다.")
                continue
            transaction = Transaction(
                id=format_id(number),
                type=rule.type,
                date=f"{month}-{min(rule.day, last_day):02d}",
                amount=rule.amount,
                category=rule.category,
                memo=rule.memo,
                tags=list(rule.tags),
            )
            self.transactions.add(transaction)
            rule.applied_months.append(month)
            created.append(transaction)
            number += 1

        if created:
            self.recurring.save_all(rules)
        return created, skipped