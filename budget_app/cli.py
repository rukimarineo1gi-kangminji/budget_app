import argparse
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from budget_app.decorators import handle_errors, measure_time
from budget_app.formatters import format_recurring_rules, format_transactions
from budget_app.repository import DEFAULT_DATA_DIR
from budget_app.services import LedgerService
from budget_app.validators import (
    AppError,
    parse_tags,
    validate_amount,
    validate_category,
    validate_date,
    validate_day,
    validate_type,
)

DEFAULT_LIST_LIMIT = 10
DEFAULT_SUMMARY_TOP = 3


# ──────────────────────────────
# 입력 도우미
# ──────────────────────────────

def _ask(prompt: str, convert: Callable[[str], Any]) -> Any:
    """올바른 값이 들어올 때까지 반복해서 입력받는다."""
    while True:
        value = input(prompt)
        try:
            return convert(value)
        except AppError as error:
            print(f"[오류] {error.message}", file=sys.stderr)
            if error.hint:
                print(f"[힌트] {error.hint}", file=sys.stderr)


# ──────────────────────────────
# 명령 함수
# ──────────────────────────────

@handle_errors
@measure_time
def cmd_add(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    categories = service.list_categories()

    date = _ask("날짜(YYYY-MM-DD): ", validate_date)
    tx_type = _ask("타입(income/expense): ", validate_type)
    category = _ask("카테고리: ", lambda value: validate_category(value, categories))
    amount = _ask("금액(양수): ", validate_amount)
    memo = input("메모(선택): ").strip()
    tags = parse_tags(input("태그(쉼표로 구분, 없으면 엔터): "))

    transaction = service.add_transaction(date, tx_type, category, amount, memo, tags)
    print(f"[저장 완료] id={transaction.id}")
    return 0


@handle_errors
@measure_time
def cmd_list(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    transactions = service.list_latest(args.limit)
    if not transactions:
        print("거래 내역이 없습니다.")
        return 0
    print(format_transactions(transactions))
    return 0


@handle_errors
@measure_time
def cmd_search(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    results = service.search(
        date_from=args.date_from,
        date_to=args.date_to,
        category=args.category,
        tx_type=args.type,
        keyword=args.q,
        tag=args.tag,
    )
    if not results:
        print("조건에 맞는 거래가 없습니다.")
        return 0
    print(format_transactions(results))
    return 0


@handle_errors
@measure_time
def cmd_summary(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    summary = service.monthly_summary(args.month, args.top)

    if summary.transaction_count == 0:
        print(f"{summary.month}: 데이터 없음")
        return 0

    print(f"총 수입: {summary.total_income}원")
    print(f"총 지출: {summary.total_expense}원")
    print(f"잔액: {summary.balance}원")
    if summary.budget is not None:
        print(f"예산: {summary.budget}원 (사용률 {summary.budget_usage_rate:.1f}%)")
        if summary.is_over_budget:
            over = summary.total_expense - summary.budget
            print(f"[경고] 예산을 {over}원 초과했습니다!")

    print()
    print(f"지출 TOP {args.top}")
    if not summary.top_expenses:
        print("지출 내역 없음")
    for rank, (category, amount) in enumerate(summary.top_expenses, start=1):
        print(f"{rank}) {category} {amount}원")
    return 0


@handle_errors
@measure_time
def cmd_budget_set(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    month, amount = service.set_budget(args.month, args.amount)
    print(f"[저장 완료] {month} 예산 {amount}원")
    return 0


@handle_errors
@measure_time
def cmd_category_add(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    name = input("카테고리명: ")
    added = service.add_category(name)
    print(f"[저장 완료] category={added}")
    return 0


@handle_errors
@measure_time
def cmd_category_list(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    for name in service.list_categories():
        print(f"- {name}")
    return 0


@handle_errors
@measure_time
def cmd_category_remove(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    name = input("삭제할 카테고리명: ")
    removed = service.remove_category(name)
    print(f"[삭제 완료] category={removed}")
    return 0


@handle_errors
@measure_time
def cmd_update(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    updated = service.update_transaction(
        args.id,
        date=args.date,
        tx_type=args.type,
        category=args.category,
        amount=args.amount,
        memo=args.memo,
        tags=args.tags,
    )
    print(f"[수정 완료] id={updated.id}")
    print(format_transactions([updated]))
    return 0


@handle_errors
@measure_time
def cmd_delete(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    deleted_id = service.delete_transaction(args.id)
    print(f"[삭제 완료] id={deleted_id}")
    return 0


@handle_errors
@measure_time
def cmd_import(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    imported, skipped = service.import_csv(Path(args.source))
    for message in skipped:
        print(f"[건너뜀] {message}", file=sys.stderr)
    print(f"[완료] imported={imported}, skipped={len(skipped)}")
    return 0


@handle_errors
@measure_time
def cmd_export(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    out_path = Path(args.out)
    count = service.export_csv(
        out_path,
        month=args.month,
        date_from=args.date_from,
        date_to=args.date_to,
    )
    print(f"[완료] {out_path} ({count} records)")
    return 0

@handle_errors
@measure_time
def cmd_backup(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    backup_path, file_names = service.backup()
    print(f"[완료] 백업 파일: {backup_path}")
    print(f"포함된 파일: {', '.join(file_names)}")
    return 0

@handle_errors
@measure_time
def cmd_recurring_add(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    categories = service.list_categories()

    day = _ask("매월 며칠(1~31): ", validate_day)
    tx_type = _ask("타입(income/expense): ", validate_type)
    category = _ask("카테고리: ", lambda value: validate_category(value, categories))
    amount = _ask("금액(양수): ", validate_amount)
    memo = input("메모(선택): ").strip()
    tags = parse_tags(input("태그(쉼표로 구분, 없으면 엔터): "))

    rule = service.add_recurring(day, tx_type, category, amount, memo, tags)
    print(f"[저장 완료] id={rule.id} (매월 {rule.day}일)")
    return 0


@handle_errors
@measure_time
def cmd_recurring_list(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    rules = service.list_recurring()
    if not rules:
        print("등록된 반복 내역이 없습니다.")
        return 0
    print(format_recurring_rules(rules))
    return 0


@handle_errors
@measure_time
def cmd_recurring_apply(args: argparse.Namespace) -> int:
    service = LedgerService(args.data_dir)
    created, skipped = service.apply_recurring(args.month)
    for message in skipped:
        print(f"[건너뜀] {message}", file=sys.stderr)
    if created:
        print(format_transactions(created))
    print(f"[완료] created={len(created)}, skipped={len(skipped)}")
    return 0


# ──────────────────────────────
# 명령어와 옵션 등록
# ──────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """모든 명령과 옵션을 등록한 파서를 만든다."""

    # 모든 명령에 공통으로 붙는 옵션
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--data-dir", type=Path, default=DEFAULT_DATA_DIR,
        help="저장 폴더 경로 (기본값: data)",
    )

    parser = argparse.ArgumentParser(
        prog="python -m budget_app",
        description="콘솔 가계부 프로그램",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="<command>")

    # add
    p = commands.add_parser("add", parents=[common], help="거래 추가 (대화형 입력)")
    p.set_defaults(func=cmd_add)

    # list
    p = commands.add_parser("list", parents=[common], help="거래 목록 (최신순)")
    p.add_argument(
        "--limit", type=int, default=DEFAULT_LIST_LIMIT,
        help=f"출력할 개수 (기본값: {DEFAULT_LIST_LIMIT})",
    )
    p.set_defaults(func=cmd_list)

    # search
    p = commands.add_parser("search", parents=[common], help="조건으로 거래 검색 (최신순)")
    p.add_argument("--from", dest="date_from", metavar="YYYY-MM-DD", help="시작 날짜")
    p.add_argument("--to", dest="date_to", metavar="YYYY-MM-DD", help="끝 날짜")
    p.add_argument("--category", help="카테고리")
    p.add_argument("--type", help="income 또는 expense")
    p.add_argument("--q", help="메모 검색어")
    p.add_argument("--tag", help="태그")
    p.set_defaults(func=cmd_search)

    # summary
    p = commands.add_parser("summary", parents=[common], help="월별 요약")
    p.add_argument("--month", required=True, metavar="YYYY-MM", help="요약할 월")
    p.add_argument(
        "--top", type=int, default=DEFAULT_SUMMARY_TOP,
        help=f"지출 상위 카테고리 개수 (기본값: {DEFAULT_SUMMARY_TOP})",
    )
    p.set_defaults(func=cmd_summary)

    # budget set
    p = commands.add_parser("budget", help="예산 관리")
    budget_commands = p.add_subparsers(dest="budget_command", required=True, metavar="<action>")
    sp = budget_commands.add_parser("set", parents=[common], help="월 예산 설정")
    sp.add_argument("--month", required=True, metavar="YYYY-MM", help="예산을 설정할 월")
    sp.add_argument("--amount", required=True, help="예산 금액 (양의 정수)")
    sp.set_defaults(func=cmd_budget_set)

    # category add / list / remove
    p = commands.add_parser("category", help="카테고리 관리")
    category_commands = p.add_subparsers(dest="category_command", required=True, metavar="<action>")
    sp = category_commands.add_parser("add", parents=[common], help="카테고리 추가 (대화형 입력)")
    sp.set_defaults(func=cmd_category_add)
    sp = category_commands.add_parser("list", parents=[common], help="카테고리 목록")
    sp.set_defaults(func=cmd_category_list)
    sp = category_commands.add_parser("remove", parents=[common], help="카테고리 삭제 (대화형 입력)")
    sp.set_defaults(func=cmd_category_remove)

    # update
    p = commands.add_parser("update", parents=[common], help="거래 수정 (옵션 방식)")
    p.add_argument("--id", required=True, help="수정할 거래 id")
    p.add_argument("--date", metavar="YYYY-MM-DD", help="새 날짜")
    p.add_argument("--type", help="새 타입 (income 또는 expense)")
    p.add_argument("--category", help="새 카테고리")
    p.add_argument("--amount", help="새 금액 (양의 정수)")
    p.add_argument("--memo", help="새 메모")
    p.add_argument("--tags", help="새 태그 (쉼표로 구분)")
    p.set_defaults(func=cmd_update)

    # delete
    p = commands.add_parser("delete", parents=[common], help="거래 삭제")
    p.add_argument("--id", required=True, help="삭제할 거래 id")
    p.set_defaults(func=cmd_delete)

    # import
    p = commands.add_parser("import", parents=[common], help="CSV에서 거래 가져오기")
    p.add_argument("--from", dest="source", required=True, metavar="CSV", help="가져올 CSV 파일")
    p.set_defaults(func=cmd_import)

    # export
    p = commands.add_parser("export", parents=[common], help="거래를 CSV로 내보내기")
    p.add_argument("--out", required=True, metavar="CSV", help="저장할 CSV 파일")
    p.add_argument("--month", metavar="YYYY-MM", help="내보낼 월")
    p.add_argument("--from", dest="date_from", metavar="YYYY-MM-DD", help="시작 날짜")
    p.add_argument("--to", dest="date_to", metavar="YYYY-MM-DD", help="끝 날짜")
    p.set_defaults(func=cmd_export)

    # backup (보너스과제)
    p = commands.add_parser("backup", parents=[common], help="데이터 백업 (타임스탬프가 붙은 zip 파일)")
    p.set_defaults(func=cmd_backup)

    # recurring add / list / apply (보너스과제)
    p = commands.add_parser("recurring", help="반복 내역 관리")
    recurring_commands = p.add_subparsers(dest="recurring_command", required=True, metavar="<action>")
    sp = recurring_commands.add_parser("add", parents=[common], help="반복 내역 등록 (대화형 입력)")
    sp.set_defaults(func=cmd_recurring_add)
    sp = recurring_commands.add_parser("list", parents=[common], help="반복 내역 목록")
    sp.set_defaults(func=cmd_recurring_list)
    sp = recurring_commands.add_parser("apply", parents=[common], help="반복 내역으로 해당 월 거래 생성")
    sp.add_argument("--month", required=True, metavar="YYYY-MM", help="거래를 생성할 월")
    sp.set_defaults(func=cmd_recurring_apply)

    return parser


# ──────────────────────────────
# 프로그램 시작점
# ──────────────────────────────

def main(argv: list[str] | None = None) -> int:
    """명령줄을 해석해서 해당 명령 함수를 실행하고 종료 코드를 돌려준다."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)