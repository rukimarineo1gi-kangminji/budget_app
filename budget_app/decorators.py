import functools
import sys
import time
from collections.abc import Callable
from typing import Any

from budget_app.validators import AppError


def handle_errors(func: Callable[..., int]) -> Callable[..., int]:
    """예외를 잡아 원인과 힌트만 출력하고, 오류 종료 코드(1)를 돌려준다."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> int:
        try:
            return func(*args, **kwargs)
        except AppError as error:
            print(f"[오류] {error.message}", file=sys.stderr)
            if error.hint:
                print(f"[힌트] {error.hint}", file=sys.stderr)
            return 1
        except (KeyboardInterrupt, EOFError):
            print("\n[취소] 입력이 중단되었습니다.", file=sys.stderr)
            return 1
        except Exception as error:
            print(f"[오류] 예상하지 못한 문제가 발생했습니다: {error}", file=sys.stderr)
            print("[힌트] 입력값과 data 폴더의 파일 상태를 확인한 뒤 다시 실행하세요.", file=sys.stderr)
            return 1

    return wrapper


def measure_time(func: Callable[..., int]) -> Callable[..., int]:
    """함수의 실행 시간을 측정해서 로그로 출력한다."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> int:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            print(f"[로그] {func.__name__} 실행 시간: {elapsed:.3f}초", file=sys.stderr)

    return wrapper