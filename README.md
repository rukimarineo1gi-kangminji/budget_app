# budget_app

Python 표준 라이브러리만으로 만든 **콘솔 가계부 프로그램**입니다.
수입/지출 내역의 추가, 조회, 검색, 수정, 삭제와 월별 요약, 예산 관리, 카테고리 관리, CSV 가져오기/내보내기를 지원합니다.

---

## 1. 실행 환경

- Python **3.10 이상**
- 외부 라이브러리 없음 (`pip install` 불필요, 표준 라이브러리만 사용)

## 2. 실행 방법

프로젝트 폴더(README.md가 있는 위치)에서 실행합니다.

```bash
python -m budget_app <command> [options]
```

> Mac/Linux에서 `python`이 동작하지 않으면 `python3`, Windows에서는 `py`로 실행합니다.

모든 명령은 `--help`(또는 `-h`)로 사용 방법을 확인할 수 있습니다.

```bash
python -m budget_app --help
python -m budget_app add --help
python -m budget_app budget set --help
```

### 공통 옵션

| 옵션 | 설명 | 기본값 |
| --- | --- | --- |
| `--data-dir <경로>` | 데이터 저장 폴더 | `data` |

`--data-dir`은 명령 이름 뒤에 붙입니다.

```bash
python -m budget_app list --data-dir my_data
python -m budget_app budget set --month 2024-01 --amount 500000 --data-dir my_data
```

---

## 3. 저장 파일

### 위치와 형식

- 저장 포맷: **JSONL** (한 줄에 JSON 객체 하나, UTF-8)
- 기본 저장 폴더: `./data` (`--data-dir`로 변경 가능)

| 파일 | 내용 | 한 줄 예시 |
| --- | --- | --- |
| `data/transactions.jsonl` | 거래 내역 | `{"id": "TX-000001", "type": "expense", "date": "2024-01-15", "amount": 15000, "category": "food", "memo": "점심", "tags": ["meal"]}` |
| `data/categories.jsonl` | 카테고리 목록 | `{"name": "food"}` |
| `data/budgets.jsonl` | 월별 예산 | `{"month": "2024-01", "amount": 500000}` |

### 거래(Transaction) 필드

| 필드 | 타입 | 필수 | 설명 |
| --- | --- | --- | --- |
| `id` | 문자열 | Y | 자동 생성, `TX-000001` 형식 (유일) |
| `type` | 문자열 | Y | `income` 또는 `expense` |
| `date` | 문자열 | Y | `YYYY-MM-DD` |
| `amount` | 정수 | Y | 양의 정수 |
| `category` | 문자열 | Y | 등록된 카테고리 |
| `memo` | 문자열 | N | 메모 |
| `tags` | 문자열 목록 | N | 태그 |

### 초기 실행

- 저장 폴더나 파일이 없으면 **자동으로 생성**합니다.
- 카테고리 파일이 비어 있으면 **기본 카테고리(`food`, `transport`, `rent`, `etc`)를 자동 생성**합니다.
  (카테고리를 모두 삭제한 경우에도 다음 실행 시 기본 카테고리가 다시 생성됩니다.)

### 저장 안정성

수정(`update`), 삭제(`delete`), 카테고리 삭제, 같은 월의 예산 변경처럼 파일 내용을 바꾸는 작업은
**임시 파일(`*.tmp`)에 전체를 먼저 쓴 뒤 원본과 한 번에 교체**합니다.
작업 중 오류가 나도 원본 파일은 이전 상태 그대로 유지됩니다.

---

## 4. 설계 결정 사항

| 항목 | 결정 |
| --- | --- |
| 저장 포맷 | JSONL |
| 입력 방식 | `add`, `category add`, `category remove`는 대화형 입력 / 나머지는 옵션 방식 |
| `update` 방식 | **옵션 기반** (`update --id <id> [--date ...] [--type ...] ...`) |
| 카테고리 파일이 비었을 때 | 기본 카테고리 자동 생성 |
| 사용 중인 카테고리 삭제 | **삭제를 막음** (해당 거래를 수정/삭제한 뒤 다시 시도) |
| 옵션 표기 | `--limit` 형태로 통일 |
| `list` 기본 출력 개수 | 10 |
| `summary` 지출 TOP N 기본값 | 3 |
| 목록/검색 정렬 | 날짜 최신순, 같은 날짜는 나중에 저장한 거래가 먼저 |

---

## 5. 명령어 사용법

### 5-1. 거래 추가 `add` (대화형)

```bash
$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리: food
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분, 없으면 엔터): meal
[저장 완료] id=TX-000001
```

- 잘못 입력한 항목은 오류와 힌트를 보여준 뒤 **그 항목만 다시 입력**받습니다.
- 등록되지 않은 카테고리를 입력하면 등록된 목록과 `category add` 안내를 보여줍니다.

### 5-2. 거래 목록 `list`

```bash
$ python -m budget_app list --limit 3
TX-000006 | 2024-02-05 | expense | food | 12000 | 저녁
TX-000004 | 2024-01-20 | expense | rent | 150000 | 1월 월세
TX-000001 | 2024-01-15 | expense | food | 15000 | 점심
```

| 옵션 | 설명 | 기본값 |
| --- | --- | --- |
| `--limit N` | 출력할 개수 (1 이상) | 10 |

### 5-3. 거래 검색 `search`

```bash
python -m budget_app search --from 2024-01-01 --to 2024-01-31
python -m budget_app search --category food --type expense
python -m budget_app search --q 월세
python -m budget_app search --tag meal
```

| 옵션 | 조건 |
| --- | --- |
| `--from YYYY-MM-DD` | 이 날짜 이후 (당일 포함) |
| `--to YYYY-MM-DD` | 이 날짜 이전 (당일 포함) |
| `--category <이름>` | 카테고리가 같은 거래 |
| `--type income\|expense` | 타입이 같은 거래 |
| `--q <검색어>` | 메모에 검색어가 포함된 거래 |
| `--tag <태그>` | 해당 태그가 있는 거래 |

- 여러 조건을 함께 쓰면 **모든 조건을 만족하는** 거래만 출력합니다.
- 결과는 최신순으로 출력합니다.

### 5-4. 월별 요약 `summary`

```bash
$ python -m budget_app summary --month 2024-01 --top 3
총 수입: 3000000원
총 지출: 215000원
잔액: 2785000원
예산: 500000원 (사용률 43.0%)

지출 TOP 3
1) rent 150000원
2) food 45000원
3) transport 20000원
```

| 옵션 | 설명 | 기본값 |
| --- | --- | --- |
| `--month YYYY-MM` | 요약할 월 (필수) | - |
| `--top N` | 지출 상위 카테고리 개수 (1 이상) | 3 |

- 예산이 설정된 달은 **예산 사용률(%)**을 함께 출력하고, 초과하면 경고를 출력합니다.
  ```
  예산: 10000원 (사용률 120.0%)
  [경고] 예산을 2000원 초과했습니다!
  ```
- 거래가 없는 달은 `2024-03: 데이터 없음`을 출력합니다.

### 5-5. 예산 설정 `budget set`

```bash
$ python -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500000원
```

- 같은 월에 다시 설정하면 새 금액으로 변경됩니다.
- 예산 조회는 `summary`에서 사용률과 함께 확인합니다.

### 5-6. 카테고리 관리 `category`

```bash
$ python -m budget_app category add
카테고리명: salary
[저장 완료] category=salary

$ python -m budget_app category list
- food
- transport
- rent
- etc
- salary

$ python -m budget_app category remove
삭제할 카테고리명: salary
[오류] 'salary' 카테고리를 사용하는 거래가 1건 있어 삭제할 수 없습니다.
[힌트] 해당 거래의 카테고리를 update로 바꾸거나 delete로 삭제한 뒤 다시 시도하세요.
```

- `add`, `remove`는 대화형으로 카테고리명을 입력받습니다.
- 이미 등록된 이름은 추가할 수 없고, **사용 중인 카테고리는 삭제할 수 없습니다.**

### 5-7. 거래 수정 `update` (옵션 방식)

```bash
$ python -m budget_app update --id TX-000003 --amount 25000 --memo 버스
[수정 완료] id=TX-000003
TX-000003 | 2024-01-12 | expense | transport | 25000 | 버스
```

| 옵션 | 설명 |
| --- | --- |
| `--id <id>` | 수정할 거래 id (필수) |
| `--date YYYY-MM-DD` | 새 날짜 |
| `--type income\|expense` | 새 타입 |
| `--category <이름>` | 새 카테고리 (등록된 카테고리) |
| `--amount <금액>` | 새 금액 (양의 정수) |
| `--memo <메모>` | 새 메모 |
| `--tags "a,b"` | 새 태그 (쉼표로 구분) |

- 입력한 옵션의 항목만 수정합니다. 수정할 옵션이 하나도 없으면 오류를 출력합니다.
- 입력값 중 하나라도 잘못되면 **아무것도 저장하지 않습니다.**
- 없는 id는 `없는 데이터입니다` 오류를 출력합니다.

### 5-8. 거래 삭제 `delete`

```bash
$ python -m budget_app delete --id TX-000007
[삭제 완료] id=TX-000007

$ python -m budget_app delete --id TX-000007
[오류] 없는 데이터입니다: id=TX-000007
[힌트] list 또는 search 명령으로 거래 id를 확인하세요. 예: TX-000001
```

### 5-9. 내보내기 `export`

```bash
$ python -m budget_app export --out export.csv --month 2024-01
[완료] export.csv (5 records)

$ python -m budget_app export --out period.csv --from 2024-01-10 --to 2024-01-20
[완료] period.csv (4 records)
```

| 옵션 | 설명 |
| --- | --- |
| `--out <파일>` | 저장할 CSV 파일 (필수) |
| `--month YYYY-MM` | 내보낼 월 |
| `--from YYYY-MM-DD` | 시작 날짜 |
| `--to YYYY-MM-DD` | 끝 날짜 |

- `--month`, `--from`, `--to` 중 **하나 이상이 필수**입니다.
- 거래는 저장된 순서대로 내보냅니다.

### 5-10. 가져오기 `import`

```bash
$ python -m budget_app import --from import.csv
[건너뜀] 5번째 줄: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[완료] imported=3, skipped=1
```

| 옵션 | 설명 |
| --- | --- |
| `--from <파일>` | 가져올 CSV 파일 (필수) |

- 값이 잘못된 줄은 **그 줄만 건너뛰고** 사유를 출력합니다.
- 파일이 없거나 헤더에 필수 열이 없으면 전체를 가져오지 않고 오류를 출력합니다.
- 가져온 거래에는 새 id가 부여됩니다. 같은 파일을 두 번 가져오면 거래가 중복 추가됩니다.

---

## 6. import/export CSV 스키마

| column | required | 설명 |
| --- | --- | --- |
| `date` | Y | `YYYY-MM-DD` |
| `type` | Y | `income` / `expense` |
| `category` | Y | 등록된 카테고리 |
| `amount` | Y | 양수 정수 |
| `memo` | N | 문자열 |
| `tags` | N | 쉼표(`,`) 구분 문자열 |

- 공통: **UTF-8, 헤더 포함**
- 열 순서는 `date,type,category,amount,memo,tags`로 고정합니다(export 기준).
- import는 `memo`, `tags` 열이 없어도 가져올 수 있습니다.
- import는 BOM이 있는 UTF-8(엑셀에서 저장한 CSV)도 읽을 수 있습니다.

### CSV 예시

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,점심,meal
2024-01-14,income,salary,3000000,,
2024-01-03,expense,food,30000,장보기,"meal,mart"
```

태그가 여러 개이면 해당 칸이 큰따옴표로 감싸집니다.

> 내보낸 CSV를 엑셀에서 더블클릭으로 열면 한글이 깨져 보일 수 있습니다.
> 엑셀의 `데이터 → 텍스트/CSV`에서 인코딩을 UTF-8로 선택해 열면 정상으로 보입니다.

---

## 7. 오류 처리와 종료 코드

오류가 나면 스택트레이스 대신 **원인과 해결 힌트**를 출력합니다.

```
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15
```

| 종료 코드 | 의미 |
| --- | --- |
| `0` | 정상 종료 |
| `1` | 입력값 오류, 없는 데이터, 파일 오류, 입력 중단(`Ctrl + C`) 등 |
| `2` | 명령/옵션 형식 오류 (필수 옵션 누락, 없는 명령 등, argparse가 출력) |

명령 실행 후 실행 시간 로그(`[로그] cmd_list 실행 시간: 0.001초`)가 함께 출력됩니다.
오류 메시지와 로그는 표준 오류(stderr)로, 정상 결과는 표준 출력(stdout)으로 출력합니다.

---

## 8. 프로젝트 구조

```
budget_app/                  # 프로젝트 폴더
├── README.md
├── data/                    # 저장 폴더 (실행 시 자동 생성)
│   ├── transactions.jsonl
│   ├── categories.jsonl
│   └── budgets.jsonl
└── budget_app/              # 파이썬 패키지
    ├── __init__.py
    ├── __main__.py          # python -m budget_app 진입점
    ├── cli.py               # [CLI] 명령/옵션 해석, 대화형 입력, 화면 출력
    ├── services.py          # [서비스] 검색·요약·예산·카테고리 규칙, import/export
    ├── repository.py        # [저장소] JSONL/CSV 파일 입출력, 제너레이터 스트리밍
    ├── models.py            # [모델] Transaction 데이터클래스
    ├── validators.py        # 입력 검증, AppError(원인 + 힌트)
    └── decorators.py        # 공통 관심사: 예외 처리, 실행 시간 로그
```

### 계층별 책임

| 계층 | 파일 | 책임 |
| --- | --- | --- |
| CLI | `cli.py` | 사용자 입력을 받고 결과를 출력한다. 규칙 판단은 하지 않는다. |
| 서비스 | `services.py` | 여러 저장소를 조합해 규칙을 적용한다. (예: 사용 중인 카테고리 삭제 막기, 월별 요약 계산) |
| 저장소 | `repository.py` | 파일 읽기/쓰기만 담당한다. 거래는 제너레이터로 한 건씩 읽는다. |
| 모델 | `models.py` | 데이터의 모양(필드와 타입)을 정의한다. |

### 주요 클래스

- `Transaction` (models.py): 거래 1건 데이터 구조 (`@dataclass`)
- `TransactionRepository`, `CategoryStore`, `BudgetStore` (repository.py): 파일별 저장소
- `LedgerService` (services.py): 가계부 규칙 처리
- `MonthlySummary` (services.py): 월별 요약 결과 (`@dataclass`, `@property`)
- `AppError` (validators.py): 원인과 힌트를 담는 사용자 정의 예외

### 스트리밍 처리

거래 파일은 `yield` 기반 제너레이터로 **한 줄씩** 읽습니다.

- `list`: `heapq.nlargest`로 최신순 상위 N개만 메모리에 유지
- `search`: 조건 필터 제너레이터를 연결해 조건에 맞는 거래만 모음
- `summary`: 해당 월 거래를 한 번만 훑으면서 합계를 동시에 계산
- `export` / `import`: 한 줄씩 읽고 바로 쓰기