import csv
import json
import zipfile
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from budget_app.models import RecurringRule, Transaction
from budget_app.validators import AppError

DEFAULT_DATA_DIR = Path("data") # 기본 저장 폴더는 data
DEFAULT_CATEGORIES: list[str] = ["food", "transport", "rent", "etc"]


# ──────────────────────────────
# 공통 함수: JSONL 파일 다루기
# ──────────────────────────────

def ensure_file(path: Path) -> None:
    """폴더와 파일이 없으면 새로 만든다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(exist_ok=True)


def read_jsonl(path: Path) -> Iterator[dict[str, Any]]: # 이번 미션의 핵심!!!!!!!!!!
    """JSONL 파일을 한 줄씩 읽어서 딕셔너리로 하나씩 돌려준다(제너레이터)."""
    with path.open("r", encoding="utf-8") as file:
        for line_no, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)  # return 대신 yield 사용
            except json.JSONDecodeError:
                raise AppError(
                    f"저장 파일이 손상되었습니다: {path} ({line_no}번째 줄)",
                    "해당 줄의 내용을 확인하거나 삭제한 뒤 다시 실행하세요.",
                ) from None


def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    """파일 맨 끝에 한 줄을 추가한다."""
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_jsonl_atomic(path: Path, records: Iterable[dict[str, Any]]) -> None:
    """임시 파일에 전부 쓴 뒤, 원본 파일과 한 번에 교체한다."""
    temp_path = path.with_name(path.name + ".tmp")
    try:
        with temp_path.open("w", encoding="utf-8") as file:
            for record in records:
                file.write(json.dumps(record, ensure_ascii=False) + "\n")
        temp_path.replace(path)
    except PermissionError:
        raise AppError(
            f"파일을 저장할 수 없습니다: {path}",
            "다른 프로그램에서 이 파일을 열고 있다면 닫은 뒤 다시 실행하세요.",
        ) from None
    finally:
        if temp_path.exists():
            temp_path.unlink()

def write_csv(path: Path, columns: list[str], rows: Iterable[dict[str, Any]]) -> int:
    """CSV 파일에 헤더와 행들을 쓰고, 쓴 행의 개수를 돌려준다."""
    count = 0
    try:
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=columns)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)
                count += 1
    except OSError:
        raise AppError(
            f"CSV 파일을 저장할 수 없습니다: {path}",
            "저장할 폴더가 있는지, 파일이 엑셀 등 다른 프로그램에서 열려 있지 않은지 확인하세요.",
        ) from None
    return count

def read_csv(path: Path, required_columns: list[str]) -> Iterator[tuple[int, dict[str, str]]]:
    """CSV를 한 줄씩 읽어 (줄 번호, 행 딕셔너리)를 돌려준다(제너레이터).
    필수 열이 헤더에 없으면 오류를 낸다."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            header = reader.fieldnames or []
            missing = [column for column in required_columns if column not in header]
            if missing:
                raise AppError(
                    f"CSV 헤더에 필요한 열이 없습니다: {', '.join(missing)}",
                    f"첫 줄은 다음 열을 포함해야 합니다: {','.join(required_columns)}",
                )
            for row in reader:
                yield reader.line_num, row
    except FileNotFoundError:
        raise AppError(
            f"CSV 파일을 찾을 수 없습니다: {path}",
            "파일 경로와 이름을 확인하세요. 예: import --from import.csv",
        ) from None
    except UnicodeDecodeError:
        raise AppError(
            f"CSV 파일을 UTF-8로 읽을 수 없습니다: {path}",
            "파일을 UTF-8 인코딩으로 저장한 뒤 다시 시도하세요.",
        ) from None

def create_backup_zip(paths: list[Path], backup_path: Path) -> None:
    """여러 파일을 zip 파일 하나로 묶는다. 같은 이름의 백업이 이미 있으면 오류를 낸다."""
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(backup_path, "x", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in paths:
                archive.write(path, arcname=path.name)
    except FileExistsError:
        raise AppError(
            f"같은 이름의 백업 파일이 이미 있습니다: {backup_path}",
            "1초 뒤에 다시 실행하세요.",
        ) from None
    except OSError:
        if backup_path.exists():
            backup_path.unlink()
        raise AppError(
            f"백업 파일을 만들 수 없습니다: {backup_path}",
            "저장 폴더의 쓰기 권한과 남은 용량을 확인하세요.",
        ) from None


# ──────────────────────────────
# 카테고리 저장소
# ──────────────────────────────

class CategoryStore:
    """categories.jsonl 파일을 관리한다."""

    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self.path = data_dir / "categories.jsonl"
        ensure_file(self.path)
        if not self.list_all():
            write_jsonl_atomic(self.path, ({"name": name} for name in DEFAULT_CATEGORIES))

    def list_all(self) -> list[str]:
        """등록된 카테고리 이름 목록을 돌려준다."""
        return [record["name"] for record in read_jsonl(self.path)]

    def add(self, name: str) -> None:
        """새 카테고리를 추가한다."""
        name = name.strip()
        if not name:
            raise AppError("카테고리명이 비어 있습니다.", "한 글자 이상 입력하세요. 예: food")
        if name in self.list_all():
            raise AppError(
                f"이미 등록된 카테고리입니다: '{name}'",
                "category list로 등록된 목록을 확인하세요.",
            )
        append_jsonl(self.path, {"name": name})

    def remove(self, name: str) -> None:
        """카테고리를 삭제한다. (사용 중인지 검사는 서비스 계층에서 한다)"""
        name = name.strip()
        names = self.list_all()
        if name not in names:
            raise AppError(
                f"등록되지 않은 카테고리입니다: '{name}'",
                "category list로 등록된 목록을 확인하세요.",
            )
        write_jsonl_atomic(self.path, ({"name": n} for n in names if n != name))


# ──────────────────────────────
# 예산 저장소
# ──────────────────────────────

class BudgetStore:
    """budgets.jsonl 파일을 관리한다."""

    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self.path = data_dir / "budgets.jsonl"
        ensure_file(self.path)

    def get_amount(self, month: str) -> int | None:
        """해당 월의 예산을 돌려준다. 설정되지 않았으면 None을 돌려준다."""
        for record in read_jsonl(self.path):
            if record["month"] == month:
                return int(record["amount"])
        return None

    def save(self, month: str, amount: int) -> None:
        """월 예산을 저장한다. 같은 월이 이미 있으면 새 금액으로 바꾼다."""
        new_record = {"month": month, "amount": amount}
        if self.get_amount(month) is None:
            append_jsonl(self.path, new_record)
        else:
            write_jsonl_atomic(
                self.path,
                (new_record if record["month"] == month else record
                 for record in read_jsonl(self.path)),
            )


# ──────────────────────────────
# 거래 저장소
# ──────────────────────────────

ID_PREFIX = "TX-"
def format_id(number: int) -> str:
    """번호를 거래 id 글자로 바꾼다. 예: 12 → TX-000012"""
    return f"{ID_PREFIX}{number:06d}"


class TransactionRepository:
    """transactions.jsonl 파일을 관리한다."""

    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self.path = data_dir / "transactions.jsonl"
        ensure_file(self.path)

    def iter_all(self) -> Iterator[Transaction]:
        """저장된 거래를 파일 순서대로 한 건씩 돌려준다(제너레이터)."""
        for record in read_jsonl(self.path):
            yield Transaction.from_dict(record)

    def next_number(self) -> int:
        """지금까지 쓴 id 중 가장 큰 번호 + 1을 돌려준다."""
        max_number = 0
        for transaction in self.iter_all():
            try:
                number = int(transaction.id.removeprefix(ID_PREFIX))
            except ValueError:
                continue
            if number > max_number:
                max_number = number
        return max_number + 1

    def next_id(self) -> str:
        """새 거래 id를 만든다."""
        return format_id(self.next_number())

    def add(self, transaction: Transaction) -> None:
        """거래를 파일 맨 끝에 저장한다."""
        append_jsonl(self.path, transaction.to_dict())

    def find_by_id(self, transaction_id: str) -> Transaction | None:
        """id로 거래를 찾는다. 없으면 None을 돌려준다."""
        for transaction in self.iter_all():
            if transaction.id == transaction_id:
                return transaction
        return None

    def replace(self, updated: Transaction) -> bool:
        """같은 id의 거래를 수정된 거래로 바꾼다. 없는 id면 False를 돌려준다."""
        if self.find_by_id(updated.id) is None:
            return False
        write_jsonl_atomic(
            self.path,
            ((updated if t.id == updated.id else t).to_dict() for t in self.iter_all()),
        )
        return True

    def delete(self, transaction_id: str) -> bool:
        """해당 id의 거래를 삭제한다. 없는 id면 False를 돌려준다."""
        if self.find_by_id(transaction_id) is None:
            return False
        write_jsonl_atomic(
            self.path,
            (t.to_dict() for t in self.iter_all() if t.id != transaction_id),
        )
        return True


# ──────────────────────────────
# 반복 내역 저장소 (보너스과제)
# ──────────────────────────────

RECURRING_PREFIX = "RC-"


class RecurringStore:
    """recurring.jsonl 파일을 관리한다."""

    def __init__(self, data_dir: Path = DEFAULT_DATA_DIR) -> None:
        self.path = data_dir / "recurring.jsonl"
        ensure_file(self.path)

    def list_all(self) -> list[RecurringRule]:
        """등록된 반복 규칙 목록을 돌려준다."""
        return [RecurringRule.from_dict(record) for record in read_jsonl(self.path)]

    def next_id(self) -> str:
        """가장 큰 번호 + 1로 새 규칙 id를 만든다. 예: RC-001"""
        max_number = 0
        for rule in self.list_all():
            try:
                number = int(rule.id.removeprefix(RECURRING_PREFIX))
            except ValueError:
                continue
            max_number = max(max_number, number)
        return f"{RECURRING_PREFIX}{max_number + 1:03d}"

    def add(self, rule: RecurringRule) -> None:
        """규칙을 파일 끝에 추가한다."""
        append_jsonl(self.path, rule.to_dict())

    def save_all(self, rules: list[RecurringRule]) -> None:
        """규칙 전체를 안전하게 다시 쓴다. (생성한 달 기록을 남길 때 사용)"""
        write_jsonl_atomic(self.path, (rule.to_dict() for rule in rules))