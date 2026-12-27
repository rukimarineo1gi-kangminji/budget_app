# budget_app

**Python 콘솔 가계부 프로그램**입니다. 터미널에서 수입과 지출을 기록하고, 검색하고, 월별로 요약합니다.

- Python 3.10 이상, **표준 라이브러리만 사용** (`pip install` 불필요)
- 데이터는 JSONL 파일 4개에 영구 저장
- 거래 파일은 제너레이터로 **한 줄씩 스트리밍** 처리

## 구현 체크리스트

미션 기술서의 요구사항과 보너스 과제를 모두 구현했습니다. 각 항목의 **설명** 링크를 누르면 해당 섹션으로 이동합니다.

### 필수 기능 (10개)

| | 기능 | 명령 | 설명 |
| :---: | --- | --- | --- |
| ✅ | 거래 추가 | `add` (대화형) | [2-1](#2-1-add--거래-추가) |
| ✅ | 거래 목록 | `list --limit N` (최신순, 스트리밍) | [2-2](#2-2-list--거래-목록) |
| ✅ | 거래 검색 | `search --from --to --category --type --q --tag` | [2-3](#2-3-search--거래-검색) |
| ✅ | 월별 요약 | `summary --month --top` | [2-4](#2-4-summary--월별-요약) |
| ✅ | 예산 설정/조회 | `budget set` + summary의 사용률·초과 경고 | [2-5](#2-5-budget-set--예산-설정) |
| ✅ | 카테고리 관리 | `category add/list/remove` (사용 중 삭제 차단) | [2-6](#2-6-category--카테고리-관리) |
| ✅ | 거래 수정 | `update --id ...` (옵션 방식 고정) | [2-7](#2-7-update--거래-수정) |
| ✅ | 거래 삭제 | `delete --id` (없는 id 처리) | [2-8](#2-8-delete--거래-삭제) |
| ✅ | 내보내기 | `export --out --month / --from --to` | [4-2](#4-2-export--내보내기) |
| ✅ | 가져오기 | `import --from` (처리 건수 출력) | [4-3](#4-3-import--가져오기) |

### 필수 조건

| | 요구사항 | 구현 내용 | 설명 |
| :---: | --- | --- | --- |
| ✅ | 저장 파일 3개 이상 | JSONL 4개 (transactions, categories, budgets, recurring) | [3-1](#3-1-저장-파일) |
| ✅ | README 필수 내용 | 실행 방법, 저장 위치·형식, 명령 예시, CSV 스키마 | [1](#1-빠른-시작) · [3](#3-데이터-저장) · [4-1](#4-1-형식) |
| ✅ | 실행 방식과 도움말 | `python -m budget_app`, 모든 명령 `--help` | [1-1](#1-1-전체-명령) |
| ✅ | 입력 방식 | 기본 대화형, 조회·입출력 명령은 옵션 | [6-1](#6-1-결정-사항) |
| ✅ | 옵션 표기 통일 | `--limit`처럼 `--`로 통일 | [6-1](#6-1-결정-사항) |
| ✅ | 데이터 모델 | `@dataclass` Transaction, 클래스 2개 이상 | [3-2](#3-2-거래-필드) · [6-4](#6-4-주요-클래스) |
| ✅ | 입력 검증 | 날짜, 금액(양수), type, 등록된 category | [5](#5-오류-처리와-종료-코드) |
| ✅ | 초기 실행 처리 | 파일 자동 생성, 기본 카테고리 자동 생성 | [3-3](#3-3-처음-실행할-때와-다시-실행할-때) |
| ✅ | update/delete 안정성 | 임시 파일에 쓴 뒤 원자적 교체 | [3-4](#3-4-안전한-저장) |
| ✅ | 제너레이터 스트리밍 | `yield`로 한 줄씩 처리 | [8](#8-스트리밍과-성능) |
| ✅ | 데코레이터 | 예외 처리, 실행 시간 로그 (명령 16개 전부 적용) | [6-5](#6-5-공통-관심사-분리) |
| ✅ | 타입 힌트 | 모든 함수의 매개변수·반환값 | [7](#7-타입-힌트) |
| ✅ | 오류 처리와 종료 코드 | 원인 + 힌트 출력, 정상 0 / 오류 1·2 | [5](#5-오류-처리와-종료-코드) |
| ✅ | 모듈 분리 | CLI / 서비스 / 저장소 / 모델 등 7개 모듈 | [6-2](#6-2-폴더-구조) |
| ✅ | 개발 환경 | Python 3.10 이상, 표준 라이브러리만 사용 | [1](#1-빠른-시작) |

### 보너스 과제 (4개)

| | 보너스 | 구현 내용 | 설명 |
| :---: | --- | --- | --- |
| ✅ | 백업 기능 | `backup` → 타임스탬프가 붙은 zip 파일 | [10-3](#10-3-백업-기능) |
| ✅ | 반복 내역 기능 | `recurring add/list/apply` (윤년·중복 처리) | [10-4](#10-4-반복-내역-기능) |
| ✅ | 출력 테이블 정렬 | 한글 너비를 고려한 표, `formatters.py` 분리 | [10-2](#10-2-출력-테이블-정렬) |
| ✅ | 저장 원자성 강화 | 임시 파일 + rename 교체, 실패 상황 검증 | [10-1](#10-1-저장-원자성-강화) |

## 목차

1. [빠른 시작](#1-빠른-시작)
2. [명령어 사용법](#2-명령어-사용법)
3. [데이터 저장](#3-데이터-저장)
4. [CSV 가져오기와 내보내기](#4-csv-가져오기와-내보내기)
5. [오류 처리와 종료 코드](#5-오류-처리와-종료-코드)
6. [설계](#6-설계)
7. [타입 힌트](#7-타입-힌트)
8. [스트리밍과 성능](#8-스트리밍과-성능)
9. [알려진 제한 사항](#9-알려진-제한-사항)
10. [보너스 과제](#10-보너스-과제)

---

## 1. 빠른 시작

프로젝트 폴더(README.md가 있는 위치)에서 실행합니다.

```bash
python -m budget_app --help                      # 전체 명령 보기
python -m budget_app category add                # 카테고리 추가 (예: salary)
python -m budget_app add                         # 거래 추가 (대화형)
python -m budget_app list                        # 최근 거래 10건
python -m budget_app summary --month 2024-01     # 월별 요약
```

> Mac/Linux에서 `python`이 동작하지 않으면 `python3`, Windows에서는 `py`로 실행합니다.

**📷 실행 화면**

![전체 명령 도움말 화면](docs/images/01_help.png)

### 1-1. 전체 명령

| 기능 | 명령 | 입력 방식 |
| --- | --- | --- |
| 거래 추가 | `add` | 대화형 |
| 거래 목록 | `list [--limit N]` | 옵션 |
| 거래 검색 | `search [--from] [--to] [--category] [--type] [--q] [--tag]` | 옵션 |
| 월별 요약 | `summary --month YYYY-MM [--top N]` | 옵션 |
| 예산 설정 | `budget set --month YYYY-MM --amount 금액` | 옵션 |
| 카테고리 관리 | `category add` / `category list` / `category remove` | 대화형 |
| 거래 수정 | `update --id <id> [--date] [--type] [--category] [--amount] [--memo] [--tags]` | 옵션 |
| 거래 삭제 | `delete --id <id>` | 옵션 |
| 내보내기 | `export --out <csv> [--month] [--from] [--to]` | 옵션 |
| 가져오기 | `import --from <csv>` | 옵션 |
| 백업 (보너스) | `backup` | - |
| 반복 내역 (보너스) | `recurring add` / `recurring list` / `recurring apply --month YYYY-MM` | add는 대화형, apply는 옵션 |

- 모든 명령은 `--help`로 사용법을 볼 수 있습니다. (예: `python -m budget_app budget set --help`)
- 모든 명령에 `--data-dir <폴더>`를 붙여 저장 폴더를 바꿀 수 있습니다. 기본값은 `data`입니다.

---

## 2. 명령어 사용법

### 2-1. add — 거래 추가

```text
$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리: food
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분, 없으면 엔터): meal
[저장 완료] id=TX-000001
```

- 잘못 입력한 항목은 원인과 힌트를 보여준 뒤 **그 항목만 다시** 묻습니다.
- 등록되지 않은 카테고리를 입력하면 등록된 목록과 `category add` 안내를 보여줍니다.

**📷 실행 화면**

![잘못 입력한 항목만 다시 묻는 add 실행 화면](docs/images/02_add_retry.png)

### 2-2. list — 거래 목록

```text
$ python -m budget_app list --limit 3
ID        | 날짜       | 타입    | 카테고리 |    금액 | 메모
----------+------------+---------+----------+---------+---------
TX-000006 | 2024-02-05 | expense | food     |  12,000 | 저녁
TX-000004 | 2024-01-20 | expense | rent     | 150,000 | 1월 월세
TX-000001 | 2024-01-15 | expense | food     |  15,000 | 점심
```

- 날짜 최신순으로 출력합니다. 같은 날짜는 나중에 저장한 거래가 먼저입니다.
- `--limit` 기본값은 **10**이며 1 이상이어야 합니다.

### 2-3. search — 거래 검색

```bash
python -m budget_app search --from 2024-01-01 --to 2024-01-31
python -m budget_app search --category food --type expense
python -m budget_app search --q 월세
python -m budget_app search --tag meal
```

| 옵션 | 조건 |
| --- | --- |
| `--from` / `--to` | 날짜 범위 (`YYYY-MM-DD`, 당일 포함) |
| `--category` | 카테고리가 같은 거래 (등록된 카테고리만) |
| `--type` | `income` 또는 `expense` |
| `--q` | 메모에 검색어가 포함된 거래 |
| `--tag` | 해당 태그가 있는 거래 |

여러 조건을 함께 쓰면 **모두 만족하는** 거래만 최신순으로 출력합니다.

### 2-4. summary — 월별 요약

```text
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

`--top` 기본값은 **3**입니다. 상황에 따라 출력이 달라집니다.

| 상황 | 출력 |
| --- | --- |
| 그 달 거래가 없음 | `2024-03: 데이터 없음` 한 줄만 출력 |
| 예산 미설정 | 수입 / 지출 / 잔액 / TOP N만 출력 (예산 줄 없음) |
| 지출 ≤ 예산 | 예산과 사용률(%) 출력 |
| 지출 > 예산 | 사용률과 함께 `[경고] 예산을 N원 초과했습니다!` 출력 |
| 지출이 없음 | TOP N 자리에 `지출 내역 없음` |

사용률은 `총 지출 ÷ 예산 × 100`이며 소수점 첫째 자리까지 표시합니다. 지출이 예산과 같으면 경고하지 않습니다.

**📷 실행 화면**

![예산 사용률과 초과 경고가 나온 summary 실행 화면](docs/images/03_summary_warning.png)

### 2-5. budget set — 예산 설정

```text
$ python -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500000원
```

- 같은 달에 다시 설정하면 새 금액으로 바뀝니다.
- 예산은 `summary`에서 사용률과 함께 확인합니다.

### 2-6. category — 카테고리 관리

```text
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

**모든 거래의 카테고리는 등록된 목록에 있어야 한다**는 규칙을 지킵니다.

- 이미 있는 이름, 빈 이름은 추가할 수 없습니다.
- 거래가 **1건이라도** 사용 중인 카테고리는 삭제할 수 없습니다. 먼저 `update`로 카테고리를 바꾸거나 `delete`로 거래를 지웁니다.
- `add`, `update`, `import`에서도 등록되지 않은 카테고리는 거부합니다.
- 이름은 대소문자를 구분합니다. (`Food` ≠ `food`)

### 2-7. update — 거래 수정

```text
$ python -m budget_app update --id TX-000003 --amount 25000 --memo 버스
[수정 완료] id=TX-000003
ID        | 날짜       | 타입    | 카테고리  |   금액 | 메모
----------+------------+---------+-----------+--------+-----
TX-000003 | 2024-01-12 | expense | transport | 25,000 | 버스
```

- **옵션 방식**으로 고정했습니다. `--id`는 필수이고, 입력한 옵션의 항목만 바꿉니다.
- 바꿀 수 있는 항목: `--date`, `--type`, `--category`, `--amount`, `--memo`, `--tags "a,b"`
- 값 중 하나라도 틀리면 **아무것도 저장하지 않습니다.**
- 없는 id는 `없는 데이터입니다`로 안내합니다.

### 2-8. delete — 거래 삭제

```text
$ python -m budget_app delete --id TX-000007
[삭제 완료] id=TX-000007
```

없는 id는 `없는 데이터입니다`로 안내합니다.

### 2-9. export / import

[4. CSV 가져오기와 내보내기](#4-csv-가져오기와-내보내기)에서 설명합니다.

---

## 3. 데이터 저장

### 3-1. 저장 파일

기본 폴더는 `./data`이며 `--data-dir`로 바꿀 수 있습니다. 모든 파일은 **JSONL**(한 줄에 JSON 하나, UTF-8)입니다.

| 파일 | 내용 | 한 줄 예시 |
| --- | --- | --- |
| `transactions.jsonl` | 거래 내역 | `{"id": "TX-000001", "type": "expense", "date": "2024-01-15", "amount": 15000, "category": "food", "memo": "점심", "tags": ["meal"]}` |
| `categories.jsonl` | 카테고리 | `{"name": "food"}` |
| `budgets.jsonl` | 월별 예산 | `{"month": "2024-01", "amount": 500000}` |
| `recurring.jsonl` | 반복 내역 규칙 (보너스) | `{"id": "RC-001", "type": "income", "day": 25, "amount": 3000000, "category": "salary", "memo": "월급", "tags": [], "applied_months": ["2024-02"]}` |

### 3-2. 거래 필드

| 필드 | 타입 | 필수 | 설명 |
| --- | --- | --- | --- |
| `id` | 문자열 | Y | 자동 생성, `TX-000001` 형식 |
| `type` | 문자열 | Y | `income` / `expense` |
| `date` | 문자열 | Y | `YYYY-MM-DD` |
| `amount` | 정수 | Y | 양의 정수 |
| `category` | 문자열 | Y | 등록된 카테고리 |
| `memo` | 문자열 | N | 메모 |
| `tags` | 문자열 목록 | N | 태그 |

### 3-3. 처음 실행할 때와 다시 실행할 때

- 폴더나 파일이 없으면 **자동으로 만듭니다.**
- 카테고리 파일이 비어 있으면 기본 카테고리 `food`, `transport`, `rent`, `etc`를 만듭니다.
- 프로그램은 데이터를 메모리에 들고 있지 않고 **명령마다 파일에서 다시 읽습니다.** 그래서 종료 후 다시 실행해도 마지막으로 저장된 내용이 그대로 보입니다.

### 3-4. 안전한 저장

수정·삭제처럼 파일 중간을 바꾸는 작업은 **임시 파일(`.tmp`)에 전부 쓴 뒤 원본과 한 번에 교체**합니다. 도중에 오류가 나도 원본은 이전 상태 그대로 남습니다. 추가(`add`, `import`)는 파일 끝에 한 줄씩 덧붙입니다.

### 3-5. 왜 JSONL인가

미션은 JSONL과 CSV 중 하나를 고르도록 했습니다.

| 기준 | JSONL | CSV |
| --- | --- | --- |
| 태그 같은 목록 | 그대로 저장 | 이어 붙였다가 다시 나눠야 함 |
| 숫자 | 정수로 저장·복원 | 모두 문자열이라 매번 변환 |
| 한 줄 = 한 건 | 항상 보장 | 메모에 줄바꿈이 있으면 깨질 수 있음 |
| 필드 추가 | 예전 줄도 그대로 읽힘 | 모든 줄의 열 개수를 맞춰야 함 |
| 엑셀에서 열기 | 불편 | 편리 |
| 파일 크기 (10만 건) | 약 13.6MB | 약 1/3 |

**내부 저장은 JSONL, 사람과 주고받는 파일은 CSV로 나눴습니다.** 저장 파일은 정확하게 읽고 쓰는 것이 가장 중요하고, 한 줄이 항상 한 건이라 스트리밍과 손상된 줄 안내가 단순해집니다. 파일 크기가 커지는 단점은 감수했고, 엑셀용으로는 `export`/`import`에서 CSV를 사용합니다.

---

## 4. CSV 가져오기와 내보내기

### 4-1. 형식

UTF-8, 헤더 포함. `id`는 넣지 않으며 import한 거래에는 새 id가 붙습니다.

| 열 | 필수 | 형식 | export | import |
| --- | --- | --- | --- | --- |
| `date` | Y | `YYYY-MM-DD` | 항상 출력 | 헤더·값 필수 |
| `type` | Y | `income` / `expense` | 항상 출력 | 헤더·값 필수 |
| `category` | Y | 등록된 카테고리 | 항상 출력 | 헤더·값 필수 |
| `amount` | Y | 양의 정수 | 항상 출력 | 헤더·값 필수 |
| `memo` | N | 문자열 | 없으면 빈 칸 | 열이 없어도 됨 |
| `tags` | N | 쉼표 구분 (`meal,mart`) | 없으면 빈 칸 | 열이 없어도 됨 |

- export는 열 순서를 `date,type,category,amount,memo,tags`로 고정합니다.
- import는 열 이름으로 읽으므로 순서가 달라도 되고, 그 밖의 열은 무시합니다. 엑셀에서 저장한 UTF-8(BOM 포함) 파일도 읽습니다.
- **export한 파일은 그대로 import할 수 있습니다.**

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,점심,meal
2024-01-14,income,salary,3000000,,
2024-01-03,expense,food,30000,장보기,"meal,mart"
```

### 4-2. export — 내보내기

```text
$ python -m budget_app export --out export.csv --month 2024-01
[완료] export.csv (5 records)
```

- `--month`, `--from`, `--to` 중 **하나 이상이 필수**입니다.
- 같은 이름의 파일이 있으면 덮어씁니다.
- 엑셀에서 한글이 깨져 보이면 `데이터 → 텍스트/CSV`에서 UTF-8을 선택해 엽니다.

### 4-3. import — 가져오기

```text
$ python -m budget_app import --from import.csv
[건너뜀] 5번째 줄: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[건너뜀] 6번째 줄: 등록되지 않은 카테고리입니다: 'coffee'
[건너뜀] 7번째 줄: 금액은 0보다 커야 합니다.
[완료] imported=3, skipped=3
```

**📷 실행 화면**

![잘못된 행을 건너뛰고 가져온 import 실행 화면](docs/images/04_import_skipped.png)

### 4-4. import 성공과 실패 범위

import는 **행 단위 부분 성공** 방식이며, 전체를 되돌리는 롤백은 하지 않습니다.

| 상황 | 결과 | 종료 코드 |
| --- | --- | --- |
| 파일 없음 / 헤더에 필수 열 없음 | 아무것도 저장하지 않음 | 1 |
| 일부 행의 값이 틀림 | **그 행만 건너뛰고** 나머지 저장, 줄 번호와 사유 출력 | 0 |
| 처리 중 `Ctrl + C` 또는 인코딩 오류 | 그 전까지 저장한 행은 남음 | 1 |

- **이유:** 미션 예시(`imported`, `skipped`)처럼 결과를 나눠 보고하고, 한 줄 오류 때문에 수백 줄 전체를 다시 넣지 않도록 했습니다. 대신 틀린 줄의 번호와 사유를 알려줍니다.
- **주의:** 중복은 검사하지 않습니다. 같은 파일을 다시 가져오면 거래가 새 id로 또 추가되므로, 건너뛴 행만 고쳐서 **새 파일**로 가져옵니다.
- **전체 롤백이 필요하다면 (미구현):** 정상 행을 임시 파일에 모았다가, 모든 검사가 끝난 뒤 `원본 + 새 행`을 한 번에 교체하는 방식으로 바꿀 수 있습니다.

---

## 5. 오류 처리와 종료 코드

오류가 나면 스택트레이스 대신 **원인과 해결 힌트**를 출력합니다.

```text
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15
```

**📷 실행 화면**

![없는 id를 삭제할 때 원인과 힌트를 출력하는 화면](docs/images/05_error_exitcode.png)

| 종료 코드 | 의미 | 예 |
| --- | --- | --- |
| `0` | 정상 종료 | 저장 완료, 결과 없음, 데이터 없음 |
| `1` | 실행 중 오류 | 잘못된 값, 없는 id, 사용 중인 카테고리 삭제, 파일 오류, `Ctrl + C` |
| `2` | 명령·옵션 형식 오류 (argparse) | 필수 옵션 누락, 없는 명령, `--limit abc` |

- 오류 메시지와 실행 시간 로그(`[로그] cmd_list 실행 시간: 0.001초`)는 stderr로, 정상 결과는 stdout으로 출력합니다.
- `add`는 값이 틀려도 종료하지 않고 다시 묻습니다.

<details>
<summary><b>오류 유형별 메시지 전체 보기</b></summary>

| 유형 | 예시 명령 | 메시지 |
| --- | --- | --- |
| 날짜 | `search --from 2024-13-01` | 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD). |
| 월 | `summary --month 2024-3` | 월 형식이 올바르지 않습니다 (YYYY-MM). |
| 금액 | `budget set --month 2024-01 --amount 0` | 금액은 0보다 커야 합니다. |
| 타입 | `search --type outcome` | 허용되지 않은 타입입니다: 'outcome' |
| 카테고리 | `update --id TX-000001 --category money` | 등록되지 않은 카테고리입니다: 'money' |
| 카테고리 삭제 | `category remove` → 사용 중인 이름 | 'food' 카테고리를 사용하는 거래가 N건 있어 삭제할 수 없습니다. |
| 없는 데이터 | `delete --id TX-999999` | 없는 데이터입니다: id=TX-999999 |
| 수정 항목 없음 | `update --id TX-000001` | 수정할 항목이 없습니다. |
| 기간 순서 | `search --from 2024-02-01 --to 2024-01-01` | 시작 날짜가 끝 날짜보다 늦습니다. |
| 개수 | `list --limit 0` | --limit은 1 이상이어야 합니다. |
| export 조건 | `export --out a.csv` | 내보낼 기간 조건이 없습니다. |
| CSV 파일 | `import --from no.csv` | CSV 파일을 찾을 수 없습니다: no.csv |
| CSV 헤더 | 헤더에 `date` 없음 | CSV 헤더에 필요한 열이 없습니다: date |
| 저장 파일 손상 | JSONL에 잘못된 줄 | 저장 파일이 손상되었습니다: data\transactions.jsonl (4번째 줄) |
| 파일 잠김 | 엑셀로 연 파일에 저장 | 파일을 저장할 수 없습니다 |
| 입력 중단 | 입력 중 `Ctrl + C` | [취소] 입력이 중단되었습니다. |
| 예상 못한 오류 | 코드 결함 등 | 예상하지 못한 문제가 발생했습니다: ... |

</details>

---

## 6. 설계

### 6-1. 결정 사항

| 항목 | 결정 |
| --- | --- |
| 저장 포맷 | JSONL ([3-5. 왜 JSONL인가](#3-5-왜-jsonl인가)) |
| 입력 방식 | `add`, `category add/remove`는 대화형, 나머지는 옵션 |
| update 방식 | 옵션 기반으로 고정 |
| 빈 카테고리 파일 | 기본 카테고리 자동 생성 |
| 사용 중인 카테고리 삭제 | 막음 |
| 옵션 표기 | `--limit`처럼 `--`로 통일 |
| 기본값 | `list --limit` 10, `summary --top` 3 |
| import 잘못된 행 | 그 행만 건너뜀 (부분 성공) |

### 6-2. 폴더 구조

```text
budget_app/
├── README.md
├── docs/images/             # README 실행 화면
├── data/                    # 저장 폴더 (자동 생성, Git 제외)
└── budget_app/
    ├── __main__.py          # python -m budget_app 진입점
    ├── cli.py               # 명령 해석, 입력, 출력
    ├── services.py          # 가계부 규칙
    ├── repository.py        # 파일 읽기/쓰기
    ├── models.py            # Transaction, RecurringRule 데이터 구조
    ├── validators.py        # 입력 검증, AppError
    ├── decorators.py        # 예외 처리, 실행 시간 로그
    └── formatters.py        # 표 출력 형식 (열 정렬)
```

### 6-3. 계층별 책임

호출은 항상 **CLI → 서비스 → 저장소** 한 방향으로만 일어납니다.

| 계층 | 맡는 일 | 맡지 않는 일 |
| --- | --- | --- |
| CLI (`cli.py`) | 옵션 해석, `input()`, 결과 출력, 종료 코드 반환 | 규칙 판단, 파일 접근 |
| 서비스 (`services.py`) | 저장소를 조합한 규칙 (사용 중인 카테고리 삭제 막기, 요약 계산, 옵션 값 검증) | 출력, 입력 |
| 저장소 (`repository.py`) | JSONL/CSV 읽기·쓰기, 파일 자동 생성, 원자적 교체, id 번호 | 다른 파일의 데이터가 필요한 규칙 |
| 모델 (`models.py`) | 데이터 모양과 딕셔너리 변환 | 검증, 저장 |

<details>
<summary><b>호출 흐름 예시: category remove</b></summary>

```text
cmd_category_remove            ← @handle_errors, @measure_time
 ├─ input("삭제할 카테고리명: ")                     [CLI]
 └─ LedgerService.remove_category()                 [서비스]
     ├─ count_transactions_in_category()
     │    └─ TransactionRepository.iter_all()       [저장소] 거래를 한 건씩 yield
     ├─ 사용 중이면 raise AppError → 데코레이터가 [오류]/[힌트] 출력, 종료 코드 1
     └─ CategoryStore.remove()                      [저장소] 임시 파일 교체
```

</details>

### 6-4. 주요 클래스

| 클래스 | 역할 |
| --- | --- |
| `Transaction` | 거래 1건 데이터 구조 (`@dataclass`) |
| `RecurringRule` | 반복 내역 규칙 1건 (`@dataclass`, 보너스) |
| `TransactionRepository` / `CategoryStore` / `BudgetStore` / `RecurringStore` | 파일별 저장소 |
| `LedgerService` | 저장소 4개를 조합한 가계부 규칙 |
| `MonthlySummary` | 요약 결과. 잔액·사용률·초과 여부는 `@property`로 계산 |
| `AppError` | 원인(`message`)과 힌트(`hint`)를 담는 사용자 정의 예외 |

### 6-5. 공통 관심사 분리

| 공통 관심사 | 분리 방법 | 사용처 |
| --- | --- | --- |
| 예외 → `[오류]`/`[힌트]` + 종료 코드 | `@handle_errors` 데코레이터 | 명령 함수 16개 전부 |
| 실행 시간 로그 | `@measure_time` 데코레이터 | 명령 함수 16개 전부 |
| 값 검증 | `validators.py` 함수 | add, update, budget, search, export, import, recurring |
| 틀리면 다시 묻기 | `_ask(prompt, 검증함수)` | add, recurring add |
| 조건 필터 | `filter_transactions()` 제너레이터 | search, summary, export |
| 표 출력 | `formatters.format_table()` | list, search, update, recurring |

명령 함수에는 `try/except`가 없습니다. 오류는 `AppError`로 발생시키고 데코레이터 한 곳에서 처리합니다. 검증은 데코레이터로 만들지 않았는데, 실패했을 때의 동작이 명령마다 달라서(add는 다시 묻기, import는 그 행 건너뛰기) **호출하는 쪽이 처리 방법을 고르도록** 함수로 분리했습니다.

---

## 7. 타입 힌트

모든 함수의 매개변수와 반환값에 타입 힌트를 붙여 **무엇을 넣으면 무엇이 나오는지**를 코드에 적었습니다.

| 코드 | 약속(계약) | 얻은 효과 |
| --- | --- | --- |
| `validate_amount(value: str) -> int` | 입력받은 글자를 넣으면 검증된 **정수**가 나온다 | 호출하는 쪽에서 `int()`로 다시 바꿀 필요가 없음 |
| `add_transaction(..., amount: int)` | 이미 검증한 정수를 넘긴다 | **누가 검증하는지** 시그니처만 보고 앎 |
| `update_transaction(..., amount: str \| None)` | 검증 전 글자를 넘기면 메서드가 검증한다. `None`은 "바꾸지 않음" | 같은 금액이라도 넘길 값이 헷갈리지 않음 |
| `get_amount(month: str) -> int \| None` | 예산이 없으면 `None` | `None` 확인을 강제해 예산 0원 착각, 0으로 나누기를 막음 |
| `iter_all() -> Iterator[Transaction]` | 리스트가 아니라 **한 번만 순회**하는 제너레이터 | `len()`이나 인덱스를 쓰는 실수를 막음 |
| `handle_errors(func: Callable[..., int])` | 데코레이터를 붙일 함수는 종료 코드(`int`)를 돌려준다 | 명령 함수 16개가 모두 `-> int` |
| `filter_transactions(..., *, month=None, ...)` | `*` 뒤는 `month="2024-01"`처럼 **이름을 붙여야만** 넘길 수 있다 | 조건 순서 실수를 막고, 조건을 추가해도 기존 호출을 고치지 않음 |

**정리:** 함수를 열어 보지 않고도 사용법을 알 수 있고, VS Code 자동완성과 타입 표시가 정확해지며, `None` 같은 빠뜨리기 쉬운 경우가 드러납니다.

---

## 8. 스트리밍과 성능

### 8-1. 스트리밍 구조

```text
transactions.jsonl → read_jsonl() → iter_all() → filter_transactions() → 명령별 처리
                     (줄 → dict)    (→ Transaction)  (조건 통과한 것만)
```

| 명령 | 처리 방식 | 메모리에 남는 것 |
| --- | --- | --- |
| list | `heapq.nlargest(N, 제너레이터)` | 최신 N건 |
| search | 필터 → `sorted()` | 조건에 맞는 거래만 |
| summary | 한 번 훑으며 합계 계산 | 숫자 몇 개 + 카테고리별 합계 |
| export / import | 한 줄 읽고 바로 쓰기 | 처리 중인 1건 |
| update / delete | 한 줄씩 읽으며 임시 파일에 쓰기 | 처리 중인 1건 |

### 8-2. 10만 건 측정 결과

거래 100,000건(약 13.6MB)으로 측정했습니다. (Linux, Python 3.13 기준. 절대 시간은 컴퓨터마다 다릅니다.)

| 작업 | 시간 | 최대 추가 메모리 |
| --- | --- | --- |
| `list --limit 10` (제너레이터 + heapq) | 0.28초 | **0.06MB** |
| 비교: 전부 리스트로 모아 정렬 | 0.41초 | **60.1MB** |
| `search --category food` (결과 약 2.2만 건) | 0.29초 | 13.4MB |
| `summary --month` | 0.41초 | 0.05MB |
| `export --month` | 0.29초 | 0.2MB |
| `add` 1건의 id 계산 | 0.37초 | 0.05MB |
| `update` / `delete` 1건 | 1.0~1.3초 | - |
| `import` 1만 행 | 0.49초 | - |

**같은 "최신 10건"이라도 리스트 방식은 약 60MB, 스트리밍 방식은 약 0.06MB(약 1,000분의 1)를 씁니다.** 리스트 방식은 거래 수에 비례해 늘어나지만, 스트리밍은 `--limit` 개수만큼만 씁니다.

### 8-3. 병목

1. **모든 명령이 매번 파일 전체를 읽습니다.** 메모리는 일정하지만 시간은 거래 수에 비례합니다(10만 건에 0.2~0.4초).
2. **update/delete가 가장 느립니다.** id 확인용으로 한 번(약 0.39초), 임시 파일에 다시 쓰면서 한 번 더(약 0.92초) 읽기 때문입니다. 안전한 교체의 대가입니다.
3. **add는 한 줄을 쓰려고 전체를 읽습니다.** 가장 큰 id 번호를 찾기 위해서입니다.
4. **필요 없는 줄도 객체로 바꿉니다.** `summary --month`는 한 달치만 필요하지만 모든 줄을 `Transaction`으로 만든 뒤 걸러냅니다.

<details>
<summary><b>개선 방안 (미구현)</b></summary>

미션 범위(JSONL 저장, 표준 라이브러리)와 단순함을 우선해 구현하지 않았습니다.

| 병목 | 개선 방안 | 효과 |
| --- | --- | --- |
| 2 | id 사전 확인 없이, 다시 쓰면서 대상을 찾았는지 기록 | 읽기 2회 → 1회 |
| 3 | 마지막 id 번호를 별도 파일(`meta.json`)에 저장 | add가 파일 크기와 무관해짐 |
| 1, 4 | 거래 파일을 월별로 분할 (`transactions/2024-06.jsonl`) | 월 단위 명령이 해당 월만 읽음 |
| 4 | `Transaction`을 만들기 전에 딕셔너리의 `date`로 먼저 거름 | 불필요한 객체 생성 제거 |
| 전반 | 표준 라이브러리 `sqlite3` + 인덱스 | 전체 읽기 없이 조회 (미션의 JSONL 조건과 맞지 않음) |

</details>

---

## 9. 알려진 제한 사항

- **동시 실행:** 한 사용자가 한 번에 한 명령을 실행하는 것을 전제로 하며 파일 잠금은 없습니다. 두 터미널에서 동시에 쓰면 나중에 저장한 쪽만 남을 수 있습니다.
- **id 재사용:** id는 "가장 큰 번호 + 1"이라, 가장 마지막 번호를 삭제하면 그 번호가 다시 쓰일 수 있습니다. 저장된 거래끼리는 항상 유일합니다.
- **import 중복:** 같은 CSV를 두 번 가져오면 거래가 중복 추가됩니다.
- **파일 잠김(Windows):** 저장 파일이나 CSV를 엑셀 등으로 열어 두면 저장할 수 없다는 오류가 납니다. 파일을 닫고 다시 실행합니다.
- **반복 규칙의 카테고리:** 카테고리 삭제 시 거래에서 쓰는지만 확인하므로, 반복 규칙만 쓰는 카테고리는 삭제할 수 있습니다. 이 경우 apply에서 그 규칙을 건너뜁니다.


---

## 10. 보너스 과제

### 10-1. 저장 원자성 강화

> **요약:** update, delete처럼 파일을 다시 쓰는 작업은 임시 파일에 전부 쓴 뒤 rename으로 원본과 한 번에 교체합니다. 도중에 실패해도 원본은 그대로 남습니다.

update, delete, 카테고리 삭제, 같은 달의 예산 변경, 반복 내역 생성 기록은 모두 `write_jsonl_atomic()`으로 저장합니다.

1. 원본을 한 줄씩 읽으며 바뀐 내용을 임시 파일(`transactions.jsonl.tmp`)에 씁니다.
2. 모두 쓰면 `Path.replace()`(= `os.replace`, rename)로 원본과 **한 번에 교체**합니다.
3. 도중에 오류가 나면 교체하지 않고, `finally`에서 임시 파일을 지웁니다.

원본을 `"w"` 모드로 바로 열어 쓰면 여는 순간 내용이 비워지기 때문에, 중간에 실패하면 데이터를 잃습니다. 임시 파일 방식은 교체 직전까지 원본을 건드리지 않습니다.

**검증:** 거래 3건을 다시 쓰는 도중 세 번째 줄에서 일부러 오류를 내는 확인용 스크립트를 실행했습니다. (확인용이라 저장소에는 포함하지 않았습니다.)

```text
PS D:\budget_app> python test_atomic.py
저장 전 거래 수: 3
오류 발생: 세 번째 줄을 쓰다가 일부러 낸 오류
원본이 그대로인가? True
임시 파일이 남아 있나? False
```

<details>
<summary><b>확인용 스크립트 보기</b></summary>

```python
from pathlib import Path

from budget_app.models import Transaction
from budget_app.repository import TransactionRepository, write_jsonl_atomic

# 테스트용 저장소에 거래 3건 만들기
repo = TransactionRepository(Path("atomic_test"))
for day in range(1, 4):
    repo.add(Transaction(
        id=repo.next_id(), type="expense", date=f"2024-05-0{day}",
        amount=day * 1000, category="food",
    ))

before = repo.path.read_text(encoding="utf-8")
print("저장 전 거래 수:", len(before.splitlines()))


def broken_records():
    """금액을 모두 999999로 바꿔 쓰다가, 세 번째 줄에서 일부러 오류를 낸다."""
    for index, transaction in enumerate(repo.iter_all()):
        if index == 2:
            raise RuntimeError("세 번째 줄을 쓰다가 일부러 낸 오류")
        yield {**transaction.to_dict(), "amount": 999999}


try:
    write_jsonl_atomic(repo.path, broken_records())
except RuntimeError as error:
    print("오류 발생:", error)

after = repo.path.read_text(encoding="utf-8")
temp_path = repo.path.with_name(repo.path.name + ".tmp")
print("원본이 그대로인가?", before == after)
print("임시 파일이 남아 있나?", temp_path.exists())
```

</details>

### 10-2. 출력 테이블 정렬

> **요약:** `list`, `search`, `update`, `recurring` 결과를 열이 맞춰진 표로 출력합니다. 표를 만드는 코드는 `formatters.py`로 분리했습니다.

`list`, `search`, `update`의 결과를 헤더와 구분선이 있는 표로 출력합니다. 외부 라이브러리 없이 문자열 정렬로 구현했습니다.

- 각 열의 너비는 그 열에서 **가장 넓은 값**에 맞춥니다.
- 금액은 오른쪽 정렬하고 천 단위 쉼표를 넣습니다. (`3,000,000`)
- 한글은 터미널에서 영문보다 두 칸을 차지하므로, `len()` 대신 `unicodedata.east_asian_width()`로 **화면 너비**를 계산합니다. (넓은 글자 `W`/`F`는 2칸, 나머지는 1칸)

**포맷터 분리:** 표를 만드는 일은 `formatters.py`가, 화면 출력은 `cli.py`가 맡습니다. `format_table(headers, rows, aligns)`는 거래뿐 아니라 어떤 표든 만들 수 있고, `print()` 없이 글자만 돌려주므로 출력 모양을 바꿀 때 명령 함수를 고치지 않아도 됩니다.

**바꾸기 전 / 후**

```text
# 전: 값 길이에 따라 세로줄이 어긋남
TX-000002 | 2024-01-14 | income | salary | 3000000 |
TX-000003 | 2024-01-12 | expense | transport | 20000 | 버스

# 후: 열 너비를 맞추고 금액은 오른쪽 정렬
ID        | 날짜       | 타입    | 카테고리  |      금액 | 메모
----------+------------+---------+-----------+-----------+-----
TX-000002 | 2024-01-14 | income  | salary    | 3,000,000 |
TX-000003 | 2024-01-12 | expense | transport |    20,000 | 버스
```

**📷 실행 화면**

![열이 정렬된 list 실행 화면](docs/images/06_list_table.png)

### 10-3. 백업 기능

> **요약:** `backup` 한 번으로 저장 파일 4개를 타임스탬프가 붙은 zip 파일 하나로 백업하고, 압축을 풀어 덮어쓰면 그 시점으로 복구할 수 있습니다.

```text
$ python -m budget_app backup
[완료] 백업 파일: data\backups\backup_20261227_122656.zip
포함된 파일: transactions.jsonl, categories.jsonl, budgets.jsonl, recurring.jsonl
```

**📷 실행 화면**

![backup 명령 실행 화면](docs/images/07_backup_run.png)

- 저장 파일 4개를 **같은 시점의 zip 파일 하나**로 묶어 `data/backups/`에 저장합니다. (`--data-dir`을 바꾸면 그 폴더의 `backups/`)
- 파일 이름은 `backup_연월일_시분초.zip`이라 이름순 정렬이 곧 시간순입니다.
- 같은 초에 두 번 실행해 이름이 겹치면, 기존 백업을 덮어쓰지 않고 오류로 알립니다. (`"x"` 모드)
- 백업 도중 실패하면 반쯤 만들어진 zip 파일은 지웁니다.

**📷 백업 폴더와 zip 파일 내용**

![타임스탬프가 붙은 백업 zip 파일 목록](docs/images/08_backup_folder.png)

![백업 zip 안에 들어 있는 저장 파일](docs/images/09_backup_zip_inside.png)

(반복 내역 기능을 추가하기 전에 찍은 화면이라 파일이 3개입니다. 지금은 `recurring.jsonl`까지 4개가 들어갑니다.)

**복구 방법**

1. 되돌리고 싶은 시점의 zip 파일을 압축 해제합니다.
2. 풀린 파일을 `data` 폴더에 복사해 덮어씁니다. (일부 파일만 복구할 수도 있습니다)

**📷 복구 확인** (삭제 전 → 삭제 후 → 백업으로 복구 후)

![거래를 삭제한 뒤 백업으로 복구한 화면](docs/images/10_backup_restore.png)

### 10-4. 반복 내역 기능

> **요약:** 월급, 월세 같은 반복 내역을 규칙으로 등록해 두고, `recurring apply --month`로 원하는 달의 거래를 한 번에 생성합니다.

월급, 월세처럼 매달 반복되는 내역을 **규칙**으로 등록해 두고, 원하는 달에 규칙대로 거래를 생성합니다.

```text
$ python -m budget_app recurring list
ID     | 매월 | 타입    | 카테고리 |      금액 | 메모 | 생성한 달
-------+------+---------+----------+-----------+------+----------
RC-001 | 25일 | income  | salary   | 3,000,000 | 월급 | -
RC-002 | 31일 | expense | rent     |   500,000 | 월세 | -

$ python -m budget_app recurring apply --month 2024-02
ID        | 날짜       | 타입    | 카테고리 |      금액 | 메모
----------+------------+---------+----------+-----------+-----
TX-000001 | 2024-02-25 | income  | salary   | 3,000,000 | 월급
TX-000002 | 2024-02-29 | expense | rent     |   500,000 | 월세
[완료] created=2, skipped=0
```

| 명령 | 설명 |
| --- | --- |
| `recurring add` | 규칙 등록 (대화형: 매월 며칠, 타입, 카테고리, 금액, 메모, 태그) |
| `recurring list` | 등록한 규칙과 이미 생성한 달 확인 |
| `recurring apply --month YYYY-MM` | 그 달의 거래를 규칙대로 생성 |

**생성 규칙과 예외 처리**

| 상황 | 처리 |
| --- | --- |
| 그 달에 없는 날짜 (31일 규칙의 2월, 4월 등) | 그 달의 **마지막 날**로 생성 (2024-02 → 29일, 2024-04 → 30일) |
| 이미 생성한 달에 다시 apply | 규칙의 `applied_months`를 보고 **건너뜀** (중복 방지) |
| 규칙의 카테고리가 삭제됨 | 그 규칙만 건너뛰고 사유 출력, 나머지 규칙은 생성 |
| 등록된 규칙이 없음 | 오류와 `recurring add` 안내 (종료 코드 1) |
| 매월 며칠에 1~31 밖의 값 | 다시 입력 요청 |

- 날짜는 `calendar.monthrange()`로 구한 그 달의 날짜 수와 규칙의 날 중 **작은 값**(`min`)을 씁니다. 윤년도 자동으로 계산됩니다.
- 생성한 달 기록은 거래를 모두 만든 뒤 원자적 교체로 한 번에 저장합니다.
- **제한:** 거래를 추가한 뒤 생성한 달을 기록하기 전에 프로그램이 강제 종료되면, 다음 apply 때 그 달이 다시 생성될 수 있습니다.