# budget_app

Python 표준 라이브러리만으로 만든 **콘솔 가계부 프로그램**입니다.
수입/지출 내역의 추가, 조회, 검색, 수정, 삭제와 월별 요약, 예산 관리, 카테고리 관리, CSV 가져오기/내보내기를 지원합니다.

## 목차

1. [실행 환경](#1-실행-환경)
2. [실행 방법과 명령 요약](#2-실행-방법과-명령-요약)
3. [저장 파일](#3-저장-파일)
4. [설계 결정 사항](#4-설계-결정-사항)
5. [명령어 사용법](#5-명령어-사용법)
6. [import/export CSV 스키마](#6-importexport-csv-스키마)
7. [import 부분 성공과 롤백 정책](#7-import-부분-성공과-롤백-정책)
8. [오류 처리와 종료 코드](#8-오류-처리와-종료-코드)
9. [프로젝트 구조와 계층별 책임](#9-프로젝트-구조와-계층별-책임)
10. [타입 힌트로 정한 입출력 계약](#10-타입-힌트로-정한-입출력-계약)
11. [스트리밍 처리와 10만 건 성능 분석](#11-스트리밍-처리와-10만-건-성능-분석)

---

## 1. 실행 환경

- Python **3.10 이상** (`int | None` 같은 타입 힌트 문법을 사용합니다)
- 외부 라이브러리 없음 (`pip install` 불필요, 표준 라이브러리만 사용)

## 2. 실행 방법과 명령 요약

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
**📷 실행 화면**

![전체 명령 도움말 화면](docs/images/01_help.png)


### 명령 요약

| 기능 | 명령 | 입력 방식 | 대표 예시 |
| --- | --- | --- | --- |
| 거래 추가 | `add` | 대화형 | `python -m budget_app add` |
| 거래 목록 | `list` | 옵션 | `python -m budget_app list --limit 5` |
| 거래 검색 | `search` | 옵션 | `python -m budget_app search --category food --from 2024-01-01` |
| 월별 요약 | `summary` | 옵션 | `python -m budget_app summary --month 2024-01 --top 3` |
| 예산 설정 | `budget set` | 옵션 | `python -m budget_app budget set --month 2024-01 --amount 500000` |
| 카테고리 추가 | `category add` | 대화형 | `python -m budget_app category add` |
| 카테고리 목록 | `category list` | - | `python -m budget_app category list` |
| 카테고리 삭제 | `category remove` | 대화형 | `python -m budget_app category remove` |
| 거래 수정 | `update` | 옵션 | `python -m budget_app update --id TX-000003 --amount 25000` |
| 거래 삭제 | `delete` | 옵션 | `python -m budget_app delete --id TX-000003` |
| 내보내기 | `export` | 옵션 | `python -m budget_app export --out export.csv --month 2024-01` |
| 가져오기 | `import` | 옵션 | `python -m budget_app import --from import.csv` |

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

### 3-1. 위치와 형식

- 저장 포맷: **JSONL** (한 줄에 JSON 객체 하나, UTF-8)
- 기본 저장 폴더: `./data` (`--data-dir`로 변경 가능)

| 파일 | 내용 | 한 줄 예시 |
| --- | --- | --- |
| `data/transactions.jsonl` | 거래 내역 | `{"id": "TX-000001", "type": "expense", "date": "2024-01-15", "amount": 15000, "category": "food", "memo": "점심", "tags": ["meal"]}` |
| `data/categories.jsonl` | 카테고리 목록 | `{"name": "food"}` |
| `data/budgets.jsonl` | 월별 예산 | `{"month": "2024-01", "amount": 500000}` |

### 3-2. 거래(Transaction) 필드

| 필드 | 타입 | 필수 | 설명 |
| --- | --- | --- | --- |
| `id` | 문자열 | Y | 자동 생성, `TX-000001` 형식 (유일) |
| `type` | 문자열 | Y | `income` 또는 `expense` |
| `date` | 문자열 | Y | `YYYY-MM-DD` |
| `amount` | 정수 | Y | 양의 정수 |
| `category` | 문자열 | Y | 등록된 카테고리 |
| `memo` | 문자열 | N | 메모 |
| `tags` | 문자열 목록 | N | 태그 |

- id는 "저장된 id 중 가장 큰 번호 + 1"로 만듭니다. 중간 번호를 삭제해도 번호가 겹치지 않습니다.
- 단, **가장 마지막 번호를 삭제하면** 그 번호가 다음 거래에 다시 쓰일 수 있습니다. 저장된 거래끼리는 항상 id가 유일합니다.

### 3-3. 저장 포맷 선택: JSONL vs CSV

미션은 JSONL과 CSV 중 하나를 고르도록 했습니다. 두 포맷을 비교한 결과는 다음과 같습니다.

| 기준 | JSONL | CSV |
| --- | --- | --- |
| 목록 값(`tags`) 저장 | `["meal", "mart"]` 그대로 저장 | `"meal,mart"`처럼 이어 붙이고, 읽을 때 다시 나눠야 함 |
| 숫자 타입 | `15000`이 정수로 저장·복원됨 | 모든 값이 문자열이라 읽을 때마다 변환 필요 |
| 한 줄 = 한 건 보장 | `json.dumps`가 줄바꿈을 `\n`으로 바꿔 항상 한 줄 | 메모에 줄바꿈이 있으면 한 건이 여러 줄이 될 수 있음 |
| 필드 추가 | 새 필드가 없는 예전 줄도 `data.get()`으로 읽힘 | 헤더와 모든 줄의 열 개수를 함께 맞춰야 함 |
| 사람이 읽기 / 엑셀 | 개발자용 텍스트 | 엑셀·스프레드시트에서 바로 열림 |
| 파일 크기 (10만 건 측정) | 약 13.6MB | 약 1/3 (키 이름이 반복되지 않음) |

**선택: 내부 저장은 JSONL, 사람과 주고받는 파일은 CSV**

- 내부 저장 파일은 프로그램이 정확하게 읽고 쓰는 것이 가장 중요합니다. 태그 목록과 정수 금액을 변환 없이 그대로 저장할 수 있고, 한 줄이 항상 거래 한 건이라 **줄 단위 스트리밍**과 **손상된 줄 번호 안내**가 단순해지는 JSONL을 선택했습니다.
- 대신 파일 크기는 CSV보다 큽니다. 키 이름이 줄마다 반복되기 때문입니다.
- 엑셀에서 열거나 다른 사람과 주고받는 용도는 CSV가 유리하므로, `export`/`import`는 미션 스키마의 CSV를 사용합니다.

### 3-4. 초기 실행과 재시작 후 데이터 유지

```
명령 실행
  → LedgerService 생성
    → CategoryStore / BudgetStore / TransactionRepository 생성
      → ensure_file(): 폴더·파일이 없으면 빈 파일 생성 (있으면 그대로 둠)
      → 카테고리 파일이 비어 있으면 기본 카테고리 생성
  → 명령 처리 (필요한 파일만 읽고 쓰기)
  → 프로그램 종료 (메모리 내용은 사라지고, 파일은 그대로 남음)
```

- 저장 폴더나 파일이 없으면 **자동으로 생성**합니다.
- 카테고리 파일이 비어 있으면 **기본 카테고리(`food`, `transport`, `rent`, `etc`)를 자동 생성**합니다. 카테고리를 모두 삭제한 경우에도 다음 실행 때 다시 생성됩니다.
- 프로그램은 데이터를 메모리에 계속 들고 있지 않습니다. **명령을 실행할 때마다 파일에서 다시 읽습니다.** 그래서 프로그램을 종료하고 다시 실행해도, 마지막으로 저장된 파일 내용이 그대로 보입니다.
- `add`, `import`, `category add`, 새 달의 `budget set`은 파일 끝에 한 줄을 **추가**하는 방식으로 저장합니다.

### 3-5. 저장 안정성과 동시 실행 정책

**원자적 교체**

수정(`update`), 삭제(`delete`), 카테고리 삭제, 같은 달의 예산 변경처럼 파일 중간을 바꾸는 작업은 다음 순서로 저장합니다.

1. 원본을 한 줄씩 읽으면서 바뀐 내용을 임시 파일(`*.tmp`)에 씁니다.
2. 다 쓰면 `Path.replace()`로 임시 파일을 원본 자리로 **한 번에 교체**합니다.
3. 중간에 오류가 나면 `finally`에서 임시 파일을 지웁니다. 원본은 이전 상태 그대로입니다.

원본은 "이전 내용 전부" 또는 "새 내용 전부" 둘 중 하나이고, 절반만 쓰인 상태가 남지 않습니다.

**동시 실행 정책**

- 이 프로그램은 **한 사용자가 한 번에 한 명령을 실행**하는 콘솔 프로그램을 전제로 합니다. 파일 잠금(lock)은 사용하지 않습니다.
- 두 터미널에서 같은 데이터 폴더에 동시에 쓰면 변경이 사라질 수 있습니다.
  - `update`/`delete` 두 개가 겹치면 **나중에 교체한 쪽의 내용만 남습니다.**
  - `update`/`delete`가 파일을 다시 쓰는 도중에 다른 터미널에서 `add`를 하면, 추가된 줄이 교체 과정에서 사라질 수 있습니다.
- Windows에서 저장 파일을 다른 프로그램(예: 엑셀)이 열고 있어 교체할 수 없으면, 원본은 그대로 두고 `[오류] 파일을 저장할 수 없습니다`와 힌트를 출력합니다.

---

## 4. 설계 결정 사항

| 항목 | 결정 |
| --- | --- |
| 저장 포맷 | JSONL (선택 근거는 [3-3](#3-3-저장-포맷-선택-jsonl-vs-csv)) |
| 입력 방식 | `add`, `category add`, `category remove`는 대화형 입력 / 나머지는 옵션 방식 |
| `update` 방식 | **옵션 기반** (`update --id <id> [--date ...] [--type ...] ...`) |
| 카테고리 파일이 비었을 때 | 기본 카테고리 자동 생성 |
| 사용 중인 카테고리 삭제 | **삭제를 막음** (해당 거래를 수정/삭제한 뒤 다시 시도) |
| 옵션 표기 | `--limit` 형태로 통일 |
| `list` 기본 출력 개수 | 10 |
| `summary` 지출 TOP N 기본값 | 3 |
| 목록/검색 정렬 | 날짜 최신순, 같은 날짜는 나중에 저장한 거래가 먼저 |
| import 잘못된 행 | 그 행만 건너뛰고 나머지는 저장 (부분 성공, [7번](#7-import-부분-성공과-롤백-정책)) |

---

## 5. 명령어 사용법

### 5-1. 거래 추가 `add` (대화형)

```bash
$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-13-40
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리: food
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분, 없으면 엔터): meal
[저장 완료] id=TX-000001
```

**📷 실행 화면**
![잘못 입력한 항목만 다시 묻는 add 실행 화면](docs/images/02_add_retry.png)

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

거래가 없으면 `거래 내역이 없습니다.`를 출력합니다.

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
| `--category <이름>` | 카테고리가 같은 거래 (등록된 카테고리만 입력 가능) |
| `--type income\|expense` | 타입이 같은 거래 |
| `--q <검색어>` | 메모에 검색어가 포함된 거래 |
| `--tag <태그>` | 해당 태그가 있는 거래 |

- 여러 조건을 함께 쓰면 **모든 조건을 만족하는** 거래만 출력합니다.
- 결과는 최신순으로 출력하고, 없으면 `조건에 맞는 거래가 없습니다.`를 출력합니다.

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

**예산과 데이터 상태별 출력 규칙**

| 상황 | 출력 |
| --- | --- |
| 그 달 거래가 하나도 없음 | `2024-03: 데이터 없음` 한 줄만 출력 (예산 줄도 출력하지 않음) |
| 거래 있음 + 예산 **미설정** | 총 수입 / 총 지출 / 잔액 / 지출 TOP N. **예산 줄은 출력하지 않음** |
| 거래 있음 + 예산 설정, 지출 ≤ 예산 | 위 내용 + `예산: 500000원 (사용률 43.0%)` |
| 거래 있음 + 예산 설정, 지출 > 예산 | 위 내용 + `[경고] 예산을 2000원 초과했습니다!` |
| 수입만 있고 지출 없음 | 지출 TOP N 자리에 `지출 내역 없음` |

- 사용률 = 총 지출 ÷ 예산 × 100 (소수점 첫째 자리까지)
- 지출이 예산과 **같으면** 사용률 100.0%이고 경고는 출력하지 않습니다. 예산보다 **클 때만** 초과입니다.
- 예산은 0보다 큰 값만 저장되므로 0으로 나누는 경우는 생기지 않습니다.

```bash
$ python -m budget_app summary --month 2024-02
총 수입: 0원
총 지출: 12000원
잔액: -12000원
예산: 10000원 (사용률 120.0%)
[경고] 예산을 2000원 초과했습니다!

지출 TOP 3
1) food 12000원
```

**📷 실행 화면**
![예산 사용률과 초과 경고가 나온 summary 실행 화면](docs/images/03_summary_warning.png)

### 5-5. 예산 설정 `budget set`

```bash
$ python -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500000원
```

- 같은 월에 다시 설정하면 새 금액으로 바뀝니다(줄이 늘어나지 않고 교체됩니다).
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

**카테고리 무결성 규칙**

"모든 거래의 카테고리는 등록된 카테고리 목록에 있어야 한다"는 규칙을 지키기 위해 아래처럼 처리합니다.

| 상황 | 처리 |
| --- | --- |
| 이미 등록된 이름 추가 | 거부 (`이미 등록된 카테고리입니다`) |
| 빈 이름(공백만 입력) 추가 | 거부 (`카테고리명이 비어 있습니다`) |
| 등록되지 않은 이름 삭제 | 거부 (`등록되지 않은 카테고리입니다`) |
| **거래가 1건이라도 사용 중**인 카테고리 삭제 | **거부**. 사용 중인 거래 수와 해결 방법 안내 |
| 사용 중인 거래가 0건인 카테고리 삭제 | 삭제 |
| `add` / `update` / `import`에서 미등록 카테고리 사용 | 거부 (add는 다시 입력, update는 오류, import는 그 행만 건너뜀) |

- 삭제 차단 기준은 **거래 파일 전체**를 확인해서 정합니다. 기간이나 타입과 상관없이 한 건이라도 있으면 막습니다.
- 카테고리 이름은 대소문자를 구분합니다. `Food`와 `food`는 다른 카테고리입니다.
- 사용 중인 카테고리를 지우려면 먼저 `update --id <id> --category <다른 카테고리>`로 옮기거나 `delete`로 거래를 지운 뒤 다시 시도합니다.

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
- 입력값 중 하나라도 잘못되면 **아무것도 저장하지 않습니다.** (모든 검사를 통과한 뒤 마지막에 한 번만 저장)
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
| `--out <파일>` | 저장할 CSV 파일 (필수, 같은 이름이 있으면 덮어씀) |
| `--month YYYY-MM` | 내보낼 월 |
| `--from YYYY-MM-DD` | 시작 날짜 |
| `--to YYYY-MM-DD` | 끝 날짜 |

- `--month`, `--from`, `--to` 중 **하나 이상이 필수**입니다. 여러 개를 주면 모두 만족하는 거래만 내보냅니다.
- 거래는 저장된 순서대로 한 줄씩 내보냅니다(스트리밍).

### 5-10. 가져오기 `import`

```bash
$ python -m budget_app import --from import.csv
[건너뜀] 5번째 줄: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[건너뜀] 6번째 줄: 등록되지 않은 카테고리입니다: 'coffee'
[건너뜀] 7번째 줄: 금액은 0보다 커야 합니다.
[완료] imported=3, skipped=3
```

**📷 실행 화면**
![잘못된 행을 건너뛰고 가져온 import 실행 화면](docs/images/04_import_skipped.png)


| 옵션 | 설명 |
| --- | --- |
| `--from <파일>` | 가져올 CSV 파일 (필수) |

성공/실패 범위와 롤백 기준은 [7번](#7-import-부분-성공과-롤백-정책)에 정리했습니다.

---

## 6. import/export CSV 스키마

### 6-1. 미션 최소 스키마

| column | required | 설명 |
| --- | --- | --- |
| `date` | Y | `YYYY-MM-DD` |
| `type` | Y | `income` / `expense` |
| `category` | Y | 등록된 카테고리 |
| `amount` | Y | 양수 정수 |
| `memo` | N | 문자열 |
| `tags` | N | 쉼표(`,`) 구분 문자열 |

- 공통: **UTF-8, 헤더 포함**
- `id`는 CSV에 포함하지 않습니다. import한 거래에는 새 id가 부여됩니다.

### 6-2. export와 import의 열 처리 차이

| 열 | export (쓰기) | import (읽기) |
| --- | --- | --- |
| `date` | 항상 출력 | **헤더 필수**, 값 필수 (`YYYY-MM-DD`) |
| `type` | 항상 출력 | **헤더 필수**, 값 필수 (`income`/`expense`) |
| `category` | 항상 출력 | **헤더 필수**, 값 필수 (등록된 카테고리) |
| `amount` | 항상 출력 | **헤더 필수**, 값 필수 (양의 정수) |
| `memo` | 항상 출력 (없으면 빈 칸) | 헤더 **선택**. 열이 없거나 빈 칸이면 `""` |
| `tags` | 항상 출력 (`meal,mart`, 없으면 빈 칸) | 헤더 **선택**. 열이 없거나 빈 칸이면 `[]` |
| 열 순서 | `date,type,category,amount,memo,tags`로 고정 | 순서 상관없음 (열 이름으로 읽음) |
| 그 밖의 열 | 출력하지 않음 | 무시함 |
| 인코딩 | UTF-8 (BOM 없음) | UTF-8, BOM이 있는 UTF-8(엑셀 저장 파일)도 읽음 |

export한 파일은 그대로 import할 수 있습니다.

### 6-3. CSV 예시

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,점심,meal
2024-01-14,income,salary,3000000,,
2024-01-03,expense,food,30000,장보기,"meal,mart"
```

태그가 여러 개이면 칸 안의 쉼표 때문에 해당 칸이 큰따옴표로 감싸집니다.

> 내보낸 CSV를 엑셀에서 더블클릭으로 열면 한글이 깨져 보일 수 있습니다.
> 엑셀의 `데이터 → 텍스트/CSV`에서 인코딩을 UTF-8로 선택해 열면 정상으로 보입니다.

---

## 7. import 부분 성공과 롤백 정책

import는 **행 단위 부분 성공** 방식입니다. 전체를 되돌리는 롤백은 하지 않습니다.

### 7-1. 성공/실패 범위

| 상황 | 범위 | 저장 결과 | 종료 코드 |
| --- | --- | --- | --- |
| 파일이 없음 | 전체 실패 | 아무것도 저장하지 않음 | 1 |
| 헤더에 필수 열(`date`, `type`, `category`, `amount`)이 없음 | 전체 실패 | 아무것도 저장하지 않음 (첫 행을 읽기 전에 검사) | 1 |
| 특정 행의 값이 잘못됨 (날짜, 타입, 카테고리, 금액) | **그 행만 실패** | 나머지 정상 행은 저장, `[건너뜀] N번째 줄: 사유` 출력 | 0 |
| 모든 행이 잘못됨 | 행 단위 실패 | 저장 0건, `imported=0, skipped=N` | 0 |
| UTF-8이 아닌 내용 발견 | 그 지점에서 중단 | 파일 앞부분에서 발견되면 0건, **중간에서 발견되면 그 전까지 처리한 정상 행은 이미 저장됨** | 1 |
| 처리 중 `Ctrl + C`로 중단 | 그 지점에서 중단 | **그 전까지 저장한 행은 남음** | 1 |

### 7-2. 이렇게 정한 이유

- 미션 결과 예시(`imported=5, skipped=0`)처럼 **가져온 건수와 건너뛴 건수를 따로 보고**하는 방식을 따랐습니다.
- 수백 줄짜리 파일에서 한 줄이 틀렸다고 전체를 거부하면, 사용자가 틀린 줄을 찾아 고친 뒤 처음부터 다시 실행해야 합니다. 대신 **틀린 줄의 번호와 사유를 출력**해서 그 줄만 고칠 수 있게 했습니다.
- 정상 행은 한 줄씩 파일 끝에 추가합니다. 그래서 파일이 아무리 커도 메모리를 적게 쓰지만, 중간에 멈추면 그 전 행은 되돌리지 않습니다.

### 7-3. 다시 가져올 때 주의할 점

- import는 중복을 검사하지 않습니다. **같은 파일을 다시 가져오면 같은 거래가 새 id로 또 추가됩니다.**
- 건너뛴 행만 다시 넣으려면, 건너뛴 줄만 고쳐서 **새 CSV 파일**로 만들어 가져옵니다.
- 중간에 멈췄다면 `list`나 `search`로 어디까지 들어갔는지 확인한 뒤, 남은 행만 새 파일로 가져옵니다.

### 7-4. 전체 롤백이 필요할 때의 개선 방향 (미구현)

"한 행이라도 틀리면 아무것도 저장하지 않기"가 필요하다면, 정상 행을 바로 추가하지 않고 임시 파일에 모은 뒤, 모든 행 검사가 끝나면 `원본 + 새 행`을 원자적으로 교체하는 방식으로 바꿀 수 있습니다. 미션 요구사항에는 없어 구현하지 않았습니다.

---

## 8. 오류 처리와 종료 코드

### 8-1. 출력 방식

오류가 나면 스택트레이스 대신 **원인과 해결 힌트**를 출력합니다.

```
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15
```

- 오류 메시지와 실행 시간 로그는 표준 오류(stderr)로, 정상 결과는 표준 출력(stdout)으로 출력합니다.
- 명령 실행 후 실행 시간 로그(`[로그] cmd_list 실행 시간: 0.001초`)가 함께 출력됩니다.

### 8-2. 오류 유형별 출력 예시

| 유형 | 예시 명령 | 출력 |
| --- | --- | --- |
| 날짜 형식 | `search --from 2024-13-01` | `[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).` / `[힌트] 예: 2024-01-15` |
| 금액 | `budget set --month 2024-01 --amount 0` | `[오류] 금액은 0보다 커야 합니다.` / `[힌트] 양수로 입력하세요. 예: 15000` |
| 타입 | `search --type outcome` | `[오류] 허용되지 않은 타입입니다: 'outcome'` / `[힌트] income 또는 expense 중 하나를 입력하세요.` |
| 카테고리 | `update --id TX-000001 --category money` | `[오류] 등록되지 않은 카테고리입니다: 'money'` / `[힌트] 등록된 카테고리: food, transport, ... / 새 카테고리는 category add로 등록하세요.` |
| 없는 데이터 | `delete --id TX-999999` | `[오류] 없는 데이터입니다: id=TX-999999` / `[힌트] list 또는 search 명령으로 거래 id를 확인하세요.` |
| 기간 순서 | `search --from 2024-02-01 --to 2024-01-01` | `[오류] 시작 날짜가 끝 날짜보다 늦습니다.` |
| export 조건 누락 | `export --out a.csv` | `[오류] 내보낼 기간 조건이 없습니다.` |
| CSV 파일 없음 | `import --from no.csv` | `[오류] CSV 파일을 찾을 수 없습니다: no.csv` |
| 저장 파일 손상 | (transactions.jsonl에 잘못된 줄) | `[오류] 저장 파일이 손상되었습니다: data\transactions.jsonl (4번째 줄)` |
| 입력 중단 | `add` 입력 중 `Ctrl + C` | `[취소] 입력이 중단되었습니다.` |
| 예상하지 못한 오류 | (코드 결함 등) | `[오류] 예상하지 못한 문제가 발생했습니다: ...` / `[힌트] 입력값과 data 폴더의 파일 상태를 확인한 뒤 다시 실행하세요.` |
| 옵션 형식 | `delete` (`--id` 누락) | argparse의 `usage:` 안내와 `error: the following arguments are required: --id` |

### 8-3. 종료 코드

| 종료 코드 | 의미 | 발생 위치 |
| --- | --- | --- |
| `0` | 정상 종료 | 명령 함수가 끝까지 실행됨 |
| `1` | 실행 중 오류 | `handle_errors` 데코레이터가 `AppError`, 입력 중단, 예상 못한 예외를 잡았을 때 |
| `2` | 명령/옵션 형식 오류 | argparse가 명령 실행 **전에** 거부했을 때 |

**📷 실행 화면**
![스택트레이스 없이 원인과 힌트를 출력하고 종료 코드 1을 반환하는 화면](docs/images/05_error_exitcode.png)

### 8-4. 명령별 종료 코드 매핑

| 명령 | 0 (정상) | 1 (실행 중 오류) | 2 (형식 오류) |
| --- | --- | --- | --- |
| `add` | 저장 완료 | 입력 중단(`Ctrl + C`) | - |
| `list` | 목록 출력, 결과 없음 | `--limit` 0 이하 | `--limit abc` |
| `search` | 결과 출력, 결과 없음 | 날짜/타입/카테고리 오류, 기간 순서 오류 | - |
| `summary` | 요약 출력, 데이터 없음 | 월 형식 오류, `--top` 0 이하 | `--month` 누락, `--top abc` |
| `budget set` | 저장 완료 | 월/금액 오류 | `--month`/`--amount` 누락 |
| `category add` | 저장 완료 | 중복 이름, 빈 이름, 입력 중단 | - |
| `category list` | 목록 출력 | - | - |
| `category remove` | 삭제 완료 | 미등록 이름, **사용 중인 카테고리**, 입력 중단 | - |
| `update` | 수정 완료 | 없는 id, 수정 항목 없음, 값 오류 | `--id` 누락 |
| `delete` | 삭제 완료 | 없는 id | `--id` 누락 |
| `export` | 저장 완료 (0건 포함) | 조건 누락, 월/날짜 오류, 저장 폴더 없음 | `--out` 누락 |
| `import` | 완료 (일부 행 건너뜀 포함) | 파일 없음, 헤더 오류, 인코딩 오류 | `--from` 누락 |
| 공통 | - | 저장 파일 손상, 저장 파일 잠김 | 없는 명령 |

`add`는 잘못된 값을 입력해도 종료하지 않고 다시 묻기 때문에, 값 오류로는 종료 코드 1이 나오지 않습니다.

---

## 9. 프로젝트 구조와 계층별 책임

### 9-1. 폴더 구조

```
budget_app/                  # 프로젝트 폴더
├── README.md
├── data/                    # 저장 폴더 (실행 시 자동 생성, Git에는 올리지 않음)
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
    ├── validators.py        # 입력 검증 함수, AppError(원인 + 힌트)
    └── decorators.py        # 공통 관심사: 예외 처리, 실행 시간 로그
```

### 9-2. 호출 흐름

`python -m budget_app category remove`를 예로 들면 다음 순서로 호출됩니다.

```
__main__.py
  └─ cli.main()
       ├─ build_parser().parse_args()        # "category remove" 해석
       └─ args.func(args) = cmd_category_remove   ← @handle_errors, @measure_time로 포장
            ├─ input("삭제할 카테고리명: ")                  [CLI]
            └─ LedgerService.remove_category(name)          [서비스]
                 ├─ count_transactions_in_category(name)
                 │    └─ TransactionRepository.iter_all()    [저장소] 거래를 한 건씩 yield
                 ├─ (사용 중이면) raise AppError  ──→ handle_errors가 [오류]/[힌트] 출력, 종료 코드 1
                 └─ CategoryStore.remove(name)               [저장소] 임시 파일 교체
       ← 종료 코드 0
  └─ sys.exit(종료 코드)
```

모든 명령이 같은 방향으로만 호출합니다. **CLI → 서비스 → 저장소**이며, 저장소가 서비스나 CLI를 부르지 않습니다.

### 9-3. 계층별 책임과 맡지 않는 일

| 계층 | 파일 | 맡는 일 | 맡지 않는 일 |
| --- | --- | --- | --- |
| CLI | `cli.py` | 명령/옵션 해석, `input()`, 결과 출력, 종료 코드 반환 | 규칙 판단, 파일 접근 |
| 서비스 | `services.py` | 여러 저장소를 조합한 규칙 적용 (사용 중인 카테고리 삭제 막기, 요약 계산, 옵션 값 검증 후 저장) | 화면 출력, `input()`, 파일 형식 처리 |
| 저장소 | `repository.py` | JSONL/CSV 읽기·쓰기, 파일 자동 생성, 원자적 교체, id 번호 계산 | 다른 저장소의 데이터를 보는 규칙 (예: 카테고리 사용 여부) |
| 모델 | `models.py` | 데이터 모양(필드, 타입)과 딕셔너리 변환 | 값 검증, 저장 |
| 검증 | `validators.py` | 값 하나의 형식 검사, `AppError` 정의 | 다시 묻기, 저장, 출력 |
| 공통 관심사 | `decorators.py` | 예외를 `[오류]`/`[힌트]`와 종료 코드로 변환, 실행 시간 로그 | 명령의 실제 기능 |

### 9-4. 주요 클래스

| 클래스 | 파일 | 역할 | 맡지 않는 일 |
| --- | --- | --- | --- |
| `Transaction` | models.py | 거래 1건 데이터 구조 (`@dataclass`) | 값이 올바른지 판단 |
| `TransactionRepository` | repository.py | 거래 파일 읽기/추가/수정/삭제, 다음 id 번호 | 카테고리 등록 여부 확인 |
| `CategoryStore` | repository.py | 카테고리 파일 관리, 중복·미등록 이름 거부 | 거래에서 사용 중인지 확인 |
| `BudgetStore` | repository.py | 월 예산 저장(같은 달은 교체)/조회 | 월·금액 형식 검사 |
| `LedgerService` | services.py | 저장소 3개를 조합한 가계부 규칙 | 화면 출력, 사용자 입력 |
| `MonthlySummary` | services.py | 요약 결과, 잔액·사용률·초과 여부 계산 (`@property`) | 파일 읽기 |
| `AppError` | validators.py | 원인(`message`)과 힌트(`hint`)를 담는 사용자 정의 예외 | 출력 (데코레이터가 담당) |

### 9-5. 공통 관심사 분리

| 공통 관심사 | 분리 방법 | 사용하는 곳 |
| --- | --- | --- |
| 예외 → `[오류]`/`[힌트]` + 종료 코드 | `@handle_errors` 데코레이터 | 명령 함수 12개 전부 |
| 실행 시간 로그 | `@measure_time` 데코레이터 | 명령 함수 12개 전부 |
| 값 검증 | `validators.py`의 검증 함수 | `add`(다시 묻기), `update`/`budget`/`search`/`export`(옵션 검사), `import`(행 검사) |
| 잘못 입력하면 다시 묻기 | `cli._ask(prompt, 검증함수)` | `add`의 날짜·타입·카테고리·금액 |
| 거래 조건 필터 | `filter_transactions()` 제너레이터 | `search`, `summary`, `export` |
| 거래 한 줄 출력 형식 | `cli._format_transaction()` | `list`, `search`, `update` |

명령 함수에는 `try/except`가 없습니다. 오류는 서비스나 저장소에서 `AppError`로 발생시키고, 데코레이터 한 곳에서 출력과 종료 코드를 처리합니다.

검증은 데코레이터로 만들지 않았습니다. 데코레이터는 함수 전체의 앞뒤를 감싸는 데 맞지만, 검증은 명령마다 검사할 값과 실패했을 때의 동작(add는 다시 묻기, import는 그 행 건너뛰기)이 달라서, 같은 검증 함수를 **호출하는 쪽이 실패 처리 방법을 고르는** 구조로 분리했습니다.

---

## 10. 타입 힌트로 정한 입출력 계약

모든 함수의 매개변수와 반환값에 타입 힌트를 붙였습니다. 타입 힌트는 실행 결과를 바꾸지 않지만, **"무엇을 넣으면 무엇이 나오는지"라는 약속(계약)**을 코드에 적어 둡니다.

### 10-1. 입력과 출력의 타입이 다른 함수

```python
def validate_amount(value: str) -> int:
```

- `input()`이나 CSV에서 받은 **글자**를 넣으면, 검사를 통과한 **정수**가 나온다는 뜻입니다.
- 호출하는 쪽은 결과를 `int()`로 다시 바꿀 필요가 없다는 걸 시그니처만 보고 알 수 있습니다.

### 10-2. 누가 검증하는지 드러내는 계약

```python
def add_transaction(self, date: str, tx_type: str, category: str, amount: int, ...) -> Transaction:
def update_transaction(self, transaction_id: str, *, amount: str | None = None, ...) -> Transaction:
```

| 메서드 | `amount` 타입 | 의미 |
| --- | --- | --- |
| `add_transaction` | `int` | 호출하는 쪽(cli의 `_ask`)이 **이미 검증하고 변환한** 값을 넘겨야 함 |
| `update_transaction` | `str \| None` | 옵션에서 받은 **검증 전 글자**를 그대로 넘기면 메서드가 검증함. `None`은 "이 항목은 수정하지 않음" |

같은 금액이라도 타입이 다르기 때문에, 각 메서드에 무엇을 넘겨야 하는지 헷갈리지 않습니다.

### 10-3. "값이 없을 수 있음"을 강제로 확인하게 하기

```python
def get_amount(self, month: str) -> int | None:      # BudgetStore
def find_by_id(self, transaction_id: str) -> Transaction | None:
```

`| None`이 붙어 있으므로 호출하는 쪽은 `None`인 경우를 반드시 처리해야 합니다.

```python
if summary.budget is not None:          # 예산이 설정된 달만 사용률 출력
    print(f"예산: {summary.budget}원 (사용률 {summary.budget_usage_rate:.1f}%)")
```

예산이 없는 달을 `0`원으로 처리하는 실수(예산 0원으로 오해, 0으로 나누기)를 막습니다.

### 10-4. 제너레이터와 함수 매개변수

```python
def iter_all(self) -> Iterator[Transaction]:                 # 거래를 하나씩 꺼내 줌
def write_csv(path: Path, columns: list[str], rows: Iterable[dict[str, Any]]) -> int:
def handle_errors(func: Callable[..., int]) -> Callable[..., int]:
```

- `Iterator[Transaction]`: 리스트가 아니라 **한 번만 순회할 수 있는 제너레이터**라는 뜻입니다. `len()`이나 인덱스(`[0]`)를 쓰면 안 된다는 것을 알려줍니다.
- `Iterable[...]`: 리스트든 제너레이터든 `for`로 돌 수 있으면 받습니다.
- `Callable[..., int]`: 데코레이터를 붙일 함수는 **종료 코드(int)를 돌려줘야** 한다는 약속입니다. 명령 함수가 모두 `-> int`인 이유입니다.

### 10-5. 키워드 전용 매개변수로 순서 실수 막기

```python
def filter_transactions(transactions: Iterable[Transaction], *, month: str | None = None,
                        date_from: str | None = None, category: str | None = None, ...) -> Iterator[Transaction]:
```

조건 6~7개가 모두 `str | None`이라 순서대로 넘기면 날짜 자리에 카테고리를 넣는 실수를 알아차리기 어렵습니다. `*` 뒤의 매개변수는 `month="2024-01"`처럼 **이름을 붙여야만** 넘길 수 있게 했습니다. `summary`를 만들 때 `month` 조건을 새로 추가했지만, 이름으로 부르던 `search`는 고치지 않아도 됐습니다.

### 10-6. 얻은 이점 정리

| 이점 | 이 프로젝트에서의 예 |
| --- | --- |
| 함수를 열어 보지 않고도 사용법을 앎 | `validate_amount(value: str) -> int` |
| 편집기 자동완성과 설명 | VS Code에서 `summary.`까지 입력하면 `total_income`, `balance` 등이 자동완성되고, 마우스를 올리면 타입이 보임 |
| 빠뜨리기 쉬운 경우를 드러냄 | `int \| None` → 예산 미설정 처리 |
| 계층 사이 약속을 문서화 | `add_transaction(amount: int)` vs `update_transaction(amount: str \| None)` |
| 고칠 때 영향 범위가 줄어듦 | 키워드 전용 인자로 매개변수 추가가 기존 호출에 영향 없음 |

---

## 11. 스트리밍 처리와 10만 건 성능 분석

### 11-1. 스트리밍 구조

거래 파일은 `yield` 기반 제너레이터로 **한 줄씩** 읽습니다.

```
transactions.jsonl → read_jsonl() → iter_all() → filter_transactions() → 명령별 처리
                     (줄 → dict)    (dict → Transaction)  (조건 통과한 것만)
```

| 명령 | 처리 방식 | 메모리에 남는 것 |
| --- | --- | --- |
| `list` | `heapq.nlargest(N, 제너레이터)` | 최신 N건 |
| `search` | 필터 제너레이터 → `sorted()` | 조건에 맞는 거래만 |
| `summary` | 한 번 훑으며 합계를 동시에 계산 | 숫자 몇 개 + 카테고리별 합계 |
| `export` | 필터 → CSV 행 변환 → 바로 쓰기 | 지금 처리 중인 1건 |
| `import` | CSV 한 줄 읽기 → 검사 → 바로 추가 | 지금 처리 중인 1건 + 건너뛴 사유 목록 |
| `update`/`delete` | 원본을 한 줄씩 읽으며 임시 파일에 쓰기 | 지금 처리 중인 1건 |

### 11-2. 10만 건 측정 결과

**측정 방법**

- 거래 100,000건(2024~2025년, 카테고리 5종, 수입 약 10%)을 만든 `transactions.jsonl` (약 13.6MB)
- 각 기능의 서비스 메서드를 실행해 시간(`time.perf_counter`)과 최대 메모리 사용량(`tracemalloc` peak)을 측정
- 측정 환경: Linux, Python 3.13, CPU 2코어. **절대 시간은 컴퓨터마다 다르며**, 비교와 경향을 보기 위한 값입니다.

| 작업 | 시간 | 최대 추가 메모리 |
| --- | --- | --- |
| 파일 한 번 읽기만 (`read_jsonl`로 줄 수 세기) | 0.20초 | 0.05MB |
| `list --limit 10` (`heapq.nlargest`) | 0.28초 | **0.06MB** |
| 비교: 전부 리스트로 모은 뒤 `sorted()` | 0.41초 | **60.1MB** |
| `search --category food` (결과 약 2.2만 건) | 0.29초 | 13.4MB |
| `search --q 월세 --from/--to` (한 달) | 0.27초 | 0.4MB |
| `summary --month 2024-06` | 0.41초 | 0.05MB |
| `export --month 2024-06` | 0.29초 | 0.2MB |
| `add` 1건의 id 계산 (`next_id`) | 0.37초 | 0.05MB |
| `category remove`의 사용 여부 검사 | 0.32초 | 0.05MB |
| `update` 1건 | 1.31초 | - |
| `delete` 1건 | 1.04초 | - |
| `import` 1만 행 | 0.49초 | - |

**스트리밍의 메모리 이점**

같은 "최신 10건 출력"이라도, 거래를 전부 리스트로 모아 정렬하면 **약 60MB**를 쓰고, 제너레이터와 `heapq.nlargest`로 처리하면 **약 0.06MB**를 씁니다(약 1,000분의 1). 리스트 방식은 거래 수에 비례해 메모리가 늘어나지만(100만 건이면 수백 MB), 스트리밍 방식은 거래 수와 상관없이 `--limit` 개수만큼만 씁니다.

`search`는 결과를 최신순으로 정렬해야 해서 **결과 건수에 비례**하는 메모리를 씁니다(2.2만 건 → 13.4MB). 결과가 적으면(한 달, 검색어) 메모리도 적습니다.

### 11-3. 병목 분석

**① 모든 명령이 매번 파일 전체를 읽음 (시간 O(n))**

메모리는 일정하지만, 거의 모든 명령이 실행될 때마다 거래 파일을 처음부터 끝까지 읽습니다. 10만 건에서 0.2~0.4초이고, 거래 수에 비례해 늘어납니다(100만 건이면 약 10배).

**② `update`/`delete`가 가장 느림 (약 1~1.3초)**

| 단계 | 시간 (10만 건) |
| --- | --- |
| `find_by_id`로 id가 있는지 먼저 확인 (전체 읽기 1회) | 약 0.39초 |
| 임시 파일에 전체 다시 쓰기 (읽기 1회 + JSON 변환 + 13.6MB 쓰기) | 약 0.92초 |

한 건만 바꿔도 **파일을 두 번 읽고 한 번 전부 씁니다.** 원자적 교체로 안전성을 얻는 대신 치르는 비용입니다.

**③ `add`는 한 줄을 쓰려고 전체를 읽음**

다음 id를 구하려고 파일 전체를 읽어 가장 큰 번호를 찾습니다(0.37초). 실제로 쓰는 것은 한 줄입니다.

**④ 필요 없는 줄도 객체로 변환함**

`summary --month`는 한 달 거래(약 4천 건)만 필요하지만, 10만 줄 모두를 JSON 파싱하고 `Transaction` 객체로 만든 뒤 월을 비교합니다. 순수 읽기(0.20초)와 요약(0.41초)의 차이가 대부분 이 변환 비용입니다.

**⑤ import는 상대적으로 빠름**

시작 번호를 한 번만 계산하고 이후 1씩 늘리도록 만들어, 1만 행에 0.49초입니다. 행마다 `next_id()`로 전체 파일을 읽었다면 1만 번 × 약 0.37초가 걸렸을 것입니다.

### 11-4. 개선 방안 (미구현)

미션 범위(JSONL 저장, 표준 라이브러리)와 단순함을 우선해 아래는 구현하지 않았습니다. 데이터가 커질 때 효과가 큰 순서입니다.

| 병목 | 개선 방안 | 기대 효과 |
| --- | --- | --- |
| ② update/delete 2회 읽기 | 미리 `find_by_id`로 확인하지 않고, 임시 파일에 다시 쓰면서 대상을 찾았는지 기록 → 못 찾았으면 임시 파일을 버림 | 읽기 2회 → 1회 |
| ③ add의 전체 읽기 | 마지막으로 발급한 번호를 별도 파일(예: `data/meta.json`)에 저장 | add가 파일 크기와 무관해짐, 지운 번호 재사용도 사라짐 |
| ①④ 월 단위 명령의 전체 읽기 | 거래 파일을 월별로 나눔 (예: `transactions/2024-06.jsonl`) | summary/export --month가 해당 월 파일만 읽음 |
| ④ 불필요한 객체 변환 | JSON 파싱 후 `Transaction`을 만들기 전에 딕셔너리의 `date`로 먼저 걸러냄 | 걸러지는 줄의 객체 생성 비용 제거 |
| ② 전체 재작성 | 수정/삭제를 바로 반영하지 않고 변경 기록만 추가한 뒤, 가끔 한 번에 정리 | 수정/삭제가 한 줄 추가 비용으로 줄어듦 |
| 전반 | 표준 라이브러리 `sqlite3`와 인덱스 사용 | id/날짜 조회가 전체 읽기 없이 가능 (단, 미션의 JSONL/CSV 저장 조건과 맞지 않음) |