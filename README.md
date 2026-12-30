# budget_app

**터미널에서 쓰는 Python 가계부 프로그램**입니다. 수입과 지출을 기록하고, 검색하고, 월별로 요약합니다.

**웹에서 바로 쓰기:** <https://rukimarineo1gi-kangminji.github.io/budget_app/>

- Python 3.10 이상, **표준 라이브러리만 사용** (`pip install` 불필요)
- JSONL 파일 4개에 영구 저장, 거래 파일은 제너레이터로 **한 줄씩 스트리밍**
- 자세한 설계 근거는 각 섹션의 **▶ 접힌 부분**을 누르면 볼 수 있습니다.

## 구현 체크리스트

| | 필수 기능 | 명령 | 설명 |
| :---: | --- | --- | --- |
| ✅ | 거래 추가 | `add` | [2](#2-명령어-사용법) |
| ✅ | 거래 목록 | `list --limit N` | [2](#2-명령어-사용법) |
| ✅ | 거래 검색 | `search --from --to --category --type --q --tag` | [2](#2-명령어-사용법) |
| ✅ | 월별 요약 | `summary --month --top` | [2](#2-명령어-사용법) |
| ✅ | 예산 설정/조회 | `budget set` + summary의 사용률·초과 경고 | [2](#2-명령어-사용법) |
| ✅ | 카테고리 관리 | `category add/list/remove` | [2](#2-명령어-사용법) |
| ✅ | 거래 수정 | `update --id ...` (옵션 방식) | [2](#2-명령어-사용법) |
| ✅ | 거래 삭제 | `delete --id` | [2](#2-명령어-사용법) |
| ✅ | 가져오기/내보내기 | `import --from` / `export --out` | [4](#4-csv-가져오기와-내보내기) |

| | 필수 조건 | 구현 내용 | 설명 |
| :---: | --- | --- | --- |
| ✅ | 저장 파일 3개 이상 | JSONL 4개 | [3](#3-데이터-저장) |
| ✅ | README 필수 내용 | 실행 방법, 저장 위치·형식, 명령 예시, CSV 스키마 | [1](#1-빠른-시작) · [3](#3-데이터-저장) · [4](#4-csv-가져오기와-내보내기) |
| ✅ | 실행·도움말 | `python -m budget_app`, 모든 명령 `--help` | [1](#1-빠른-시작) |
| ✅ | 입력 방식·옵션 표기 | 기본 대화형, 옵션은 `--`로 통일 | [6](#6-설계) |
| ✅ | 데이터 모델 | `@dataclass`, 클래스 2개 이상 | [6](#6-설계) |
| ✅ | 입력 검증 | 날짜, 금액, type, category | [5](#5-오류-처리와-종료-코드) |
| ✅ | 초기 실행 | 파일·기본 카테고리 자동 생성 | [3](#3-데이터-저장) |
| ✅ | 저장 안정성 | 임시 파일에 쓴 뒤 원자적 교체 | [3](#3-데이터-저장) |
| ✅ | 제너레이터 스트리밍 | `yield`로 한 줄씩 처리 | [6](#6-설계) |
| ✅ | 데코레이터 | 예외 처리, 실행 시간 로그 | [6](#6-설계) |
| ✅ | 타입 힌트 | 모든 함수 | [6](#6-설계) |
| ✅ | 오류·종료 코드 | 원인 + 힌트, 정상 0 / 오류 1·2 | [5](#5-오류-처리와-종료-코드) |
| ✅ | 모듈 분리 | 7개 모듈 | [6](#6-설계) |

| | 보너스 | 구현 내용 | 설명 |
| :---: | --- | --- | --- |
| ✅ | 백업 | 타임스탬프가 붙은 zip 파일 | [7-1](#7-1-백업) |
| ✅ | 반복 내역 | 규칙 등록 후 특정 월에 생성 | [7-2](#7-2-반복-내역) |
| ✅ | 출력 테이블 정렬 | 한글 너비를 고려한 표 | [7-3](#7-3-출력-테이블-정렬) |
| ✅ | 저장 원자성 강화 | 임시 파일 + rename, 실패 상황 검증 | [7-4](#7-4-저장-원자성-강화) |

## 목차

1. [빠른 시작](#1-빠른-시작)
2. [명령어 사용법](#2-명령어-사용법)
3. [데이터 저장](#3-데이터-저장)
4. [CSV 가져오기와 내보내기](#4-csv-가져오기와-내보내기)
5. [오류 처리와 종료 코드](#5-오류-처리와-종료-코드)
6. [설계](#6-설계)
7. [보너스 과제](#7-보너스-과제)
8. [알려진 제한 사항](#8-알려진-제한-사항)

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

> Mac/Linux에서 `python`이 안 되면 `python3`, Windows에서는 `py`로 실행합니다.

![전체 명령 도움말 화면](docs/images/01_help.png)

- 모든 명령은 `--help`로 사용법을 볼 수 있습니다.
- 모든 명령에 `--data-dir <폴더>`를 붙여 저장 폴더를 바꿀 수 있습니다. (기본값 `data`)

### 웹 화면 — `index.html`

<https://rukimarineo1gi-kangminji.github.io/budget_app/>에 접속하면 설치 없이 바로 쓸 수 있습니다. PC와 휴대폰에서 모두 됩니다.

- **저장:** 입력한 내용은 접속한 브라우저에만 저장되고, 인터넷으로 보내지 않습니다. 브라우저 데이터를 지우거나 Safari(아이폰 포함)에서 7일 넘게 방문하지 않으면 사라질 수 있으니, **설정 → 백업 파일 저장**으로 보관하세요. 다른 기기로 옮길 때도 이 파일을 씁니다.
- **터미널과 함께 쓰기:** PC의 Chrome이나 Edge에서 **설정 → data 폴더 연결**을 누르고 이 프로젝트의 `data` 폴더를 고르면, 터미널과 같은 저장 파일을 보고 수정할 수 있습니다. `data` 폴더는 터미널에서 명령을 한 번 실행하면 생깁니다.
- **터미널과 다른 점:** 웹의 백업은 JSON 파일이라 터미널의 `backup`(zip)과 서로 바꿔 쓸 수 없습니다. CSV에 등록되지 않은 카테고리가 있으면 건너뛰지 않고, 추가해서 가져올지 물어봅니다.
- **파일로 열기:** 내려받은 `index.html`을 직접 열어도 됩니다. 단, 브라우저에 저장한 가계부는 웹 주소와 내려받은 파일이 서로 공유하지 않습니다.

---

## 2. 명령어 사용법

| 명령 | 설명 | 주요 규칙 |
| --- | --- | --- |
| `add` | 거래 추가 (대화형) | 잘못 입력한 항목만 다시 묻고, 저장 후 id 출력 |
| `list [--limit N]` | 최신순 목록 | 기본 10건, 같은 날짜는 나중에 저장한 거래가 먼저 |
| `search [--from] [--to] [--category] [--type] [--q] [--tag]` | 조건 검색 | 여러 조건은 모두 만족해야 함, 날짜는 당일 포함, `--q`는 메모 검색 |
| `summary --month YYYY-MM [--top N]` | 월별 요약 | 수입·지출·잔액, 지출 TOP N(기본 3), 예산 사용률과 초과 경고 |
| `budget set --month YYYY-MM --amount 금액` | 월 예산 설정 | 같은 달은 새 금액으로 교체, 조회는 summary에서 |
| `category add` / `list` / `remove` | 카테고리 관리 (대화형) | 중복·빈 이름 거부, **사용 중인 카테고리는 삭제 불가** |
| `update --id <id> [--date] [--type] [--category] [--amount] [--memo] [--tags]` | 거래 수정 (옵션 방식) | 입력한 항목만 수정, 값 하나라도 틀리면 저장 안 함 |
| `delete --id <id>` | 거래 삭제 | 없는 id는 "없는 데이터" 안내 |

### 거래 추가 — `add`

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

![잘못 입력한 항목만 다시 묻는 add 실행 화면](docs/images/02_add_retry.png)

### 목록 — `list`

```text
$ python -m budget_app list --limit 3
ID        | 날짜       | 타입    | 카테고리 |    금액 | 메모
----------+------------+---------+----------+---------+---------
TX-000006 | 2024-02-05 | expense | food     |  12,000 | 저녁
TX-000004 | 2024-01-20 | expense | rent     | 150,000 | 1월 월세
TX-000001 | 2024-01-15 | expense | food     |  15,000 | 점심
```

### 월별 요약 — `summary`

```text
$ python -m budget_app summary --month 2024-01
총 수입: 3000000원
총 지출: 215000원
잔액: 2785000원
예산: 500000원 (사용률 43.0%)

지출 TOP 3
1) rent 150000원
2) food 45000원
3) transport 20000원
```

- 거래가 없는 달은 `2024-03: 데이터 없음`을 출력합니다.
- 예산이 없으면 예산 줄을 출력하지 않고, 지출이 예산보다 크면 `[경고] 예산을 N원 초과했습니다!`를 출력합니다.

![예산 사용률과 초과 경고가 나온 summary 실행 화면](docs/images/03_summary_warning.png)

### 카테고리 삭제 — `category remove`

```text
$ python -m budget_app category remove
삭제할 카테고리명: salary
[오류] 'salary' 카테고리를 사용하는 거래가 1건 있어 삭제할 수 없습니다.
[힌트] 해당 거래의 카테고리를 update로 바꾸거나 delete로 삭제한 뒤 다시 시도하세요.
```

---

## 3. 데이터 저장

기본 폴더 `./data`(`--data-dir`로 변경 가능)에 **JSONL**(한 줄에 JSON 하나, UTF-8)로 저장합니다.

| 파일 | 내용 | 한 줄 예시 |
| --- | --- | --- |
| `transactions.jsonl` | 거래 | `{"id": "TX-000001", "type": "expense", "date": "2024-01-15", "amount": 15000, "category": "food", "memo": "점심", "tags": ["meal"]}` |
| `categories.jsonl` | 카테고리 | `{"name": "food"}` |
| `budgets.jsonl` | 월별 예산 | `{"month": "2024-01", "amount": 500000}` |
| `recurring.jsonl` | 반복 내역 규칙 (보너스) | `{"id": "RC-001", "day": 25, "type": "income", ..., "applied_months": ["2024-02"]}` |

- **처음 실행:** 폴더·파일이 없으면 자동으로 만들고, 카테고리가 비어 있으면 `food`, `transport`, `rent`, `etc`를 만듭니다.
- **다시 실행:** 명령마다 파일에서 다시 읽으므로, 종료 후에도 마지막으로 저장된 내용이 그대로 보입니다.
- **안전한 저장:** 수정·삭제는 임시 파일(`.tmp`)에 전부 쓴 뒤 원본과 한 번에 교체합니다. 도중에 실패해도 원본은 그대로입니다.
- **왜 JSONL인가:** 태그 목록과 정수 금액을 그대로 저장하고, 한 줄이 항상 한 건이라 스트리밍이 쉽습니다. 엑셀용 파일은 CSV로 내보냅니다.

<details>
<summary><b>JSONL vs CSV 비교와 선택 이유</b></summary>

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

</details>

---

## 4. CSV 가져오기와 내보내기

UTF-8, 헤더 포함. 열 순서는 `date,type,category,amount,memo,tags`로 고정합니다.

| 열 | 필수 | 형식 |
| --- | :---: | --- |
| `date` | Y | `YYYY-MM-DD` |
| `type` | Y | `income` / `expense` |
| `category` | Y | 등록된 카테고리 |
| `amount` | Y | 양의 정수 |
| `memo` | N | 문자열 |
| `tags` | N | 쉼표 구분 (`"meal,mart"`) |

```text
$ python -m budget_app export --out export.csv --month 2024-01
[완료] export.csv (5 records)

$ python -m budget_app import --from import.csv
[건너뜀] 5번째 줄: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[건너뜀] 6번째 줄: 등록되지 않은 카테고리입니다: 'coffee'
[건너뜀] 7번째 줄: 금액은 0보다 커야 합니다.
[완료] imported=3, skipped=3
```

![잘못된 행을 건너뛰고 가져온 import 실행 화면](docs/images/04_import_skipped.png)

- `export`는 `--month`, `--from`, `--to` 중 **하나 이상이 필수**입니다.
- `import`는 잘못된 행만 건너뛰고 나머지를 저장합니다(부분 성공). 파일이 없거나 필수 열이 없으면 아무것도 저장하지 않습니다.
- export한 파일은 그대로 import할 수 있고, 엑셀에서 저장한 CSV(BOM 포함)도 읽습니다.

<details>
<summary><b>import 부분 성공과 롤백 정책</b></summary>

import는 **행 단위 부분 성공** 방식이며, 전체를 되돌리는 롤백은 하지 않습니다.

| 상황 | 결과 | 종료 코드 |
| --- | --- | --- |
| 파일 없음 / 헤더에 필수 열 없음 | 아무것도 저장하지 않음 | 1 |
| 일부 행의 값이 틀림 | **그 행만 건너뛰고** 나머지 저장, 줄 번호와 사유 출력 | 0 |
| 처리 중 `Ctrl + C` 또는 인코딩 오류 | 그 전까지 저장한 행은 남음 | 1 |

- **이유:** 미션 예시(`imported`, `skipped`)처럼 결과를 나눠 보고하고, 한 줄 오류 때문에 수백 줄 전체를 다시 넣지 않도록 했습니다. 대신 틀린 줄의 번호와 사유를 알려줍니다.
- **주의:** 중복은 검사하지 않습니다. 같은 파일을 다시 가져오면 거래가 새 id로 또 추가되므로, 건너뛴 행만 고쳐서 **새 파일**로 가져옵니다.
- **전체 롤백이 필요하다면 (미구현):** 정상 행을 임시 파일에 모았다가, 모든 검사가 끝난 뒤 `원본 + 새 행`을 한 번에 교체하는 방식으로 바꿀 수 있습니다.

</details>

---

## 5. 오류 처리와 종료 코드

오류가 나면 스택트레이스 대신 **원인과 해결 힌트**를 출력합니다.

![없는 id를 삭제할 때 원인과 힌트를 출력하는 화면](docs/images/05_error_exitcode.png)

| 종료 코드 | 의미 | 예 |
| :---: | --- | --- |
| `0` | 정상 종료 | 저장 완료, 결과 없음 |
| `1` | 실행 중 오류 | 잘못된 값, 없는 id, 사용 중인 카테고리 삭제, 파일 오류, `Ctrl + C` |
| `2` | 명령·옵션 형식 오류 (argparse) | 필수 옵션 누락, 없는 명령 |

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

### 구조

```text
budget_app/
├── README.md
├── index.html               # 웹 화면 (단독 실행)
├── docs/images/             # 실행 화면
└── budget_app/
    ├── __main__.py          # python -m budget_app 진입점
    ├── cli.py               # [CLI] 명령 해석, 입력, 출력
    ├── services.py          # [서비스] 가계부 규칙
    ├── repository.py        # [저장소] 파일 읽기/쓰기
    ├── models.py            # [모델] Transaction, RecurringRule
    ├── validators.py        # 입력 검증, AppError
    ├── decorators.py        # 예외 처리, 실행 시간 로그
    └── formatters.py        # 표 출력
```

호출은 항상 **CLI → 서비스 → 저장소** 한 방향입니다. CLI는 입력과 출력만, 서비스는 규칙만, 저장소는 파일만 다룹니다.

<details>
<summary><b>계층별 책임, 주요 클래스, 공통 관심사 분리</b></summary>

**계층별 책임**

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

**주요 클래스**

| 클래스 | 역할 |
| --- | --- |
| `Transaction` | 거래 1건 데이터 구조 (`@dataclass`) |
| `RecurringRule` | 반복 내역 규칙 1건 (`@dataclass`, 보너스) |
| `TransactionRepository` / `CategoryStore` / `BudgetStore` / `RecurringStore` | 파일별 저장소 |
| `LedgerService` | 저장소 4개를 조합한 가계부 규칙 |
| `MonthlySummary` | 요약 결과. 잔액·사용률·초과 여부는 `@property`로 계산 |
| `AppError` | 원인(`message`)과 힌트(`hint`)를 담는 사용자 정의 예외 |

**공통 관심사 분리 (데코레이터)**

| 공통 관심사 | 분리 방법 | 사용처 |
| --- | --- | --- |
| 예외 → `[오류]`/`[힌트]` + 종료 코드 | `@handle_errors` 데코레이터 | 명령 함수 16개 전부 |
| 실행 시간 로그 | `@measure_time` 데코레이터 | 명령 함수 16개 전부 |
| 값 검증 | `validators.py` 함수 | add, update, budget, search, export, import, recurring |
| 틀리면 다시 묻기 | `_ask(prompt, 검증함수)` | add, recurring add |
| 조건 필터 | `filter_transactions()` 제너레이터 | search, summary, export |
| 표 출력 | `formatters.format_table()` | list, search, update, recurring |

명령 함수에는 `try/except`가 없습니다. 오류는 `AppError`로 발생시키고 데코레이터 한 곳에서 처리합니다. 검증은 데코레이터로 만들지 않았는데, 실패했을 때의 동작이 명령마다 달라서(add는 다시 묻기, import는 그 행 건너뛰기) **호출하는 쪽이 처리 방법을 고르도록** 함수로 분리했습니다.

</details>

### 결정 사항

| 항목 | 결정 |
| --- | --- |
| 입력 방식 | `add`, `category add/remove`, `recurring add`는 대화형, 나머지는 옵션 |
| update 방식 | 옵션 기반으로 고정 |
| 빈 카테고리 파일 | 기본 카테고리 자동 생성 |
| 사용 중인 카테고리 삭제 | 막음 |
| 옵션 표기 | `--limit`처럼 `--`로 통일 |

### 핵심 기술

| 기술 | 적용 | 효과 |
| --- | --- | --- |
| 제너레이터 | 거래 파일을 `yield`로 한 줄씩 읽음 | 10만 건에서 최신 10건 조회 시 리스트 방식 **약 60MB → 약 0.06MB** |
| 데코레이터 | `@handle_errors`, `@measure_time`을 명령 함수 16개에 적용 | 명령 함수에 `try/except` 없이 오류를 한곳에서 처리 |
| 타입 힌트 | 모든 함수의 매개변수·반환값 | `validate_amount(value: str) -> int`처럼 입출력 약속이 드러남 |
| dataclass | `Transaction`, `RecurringRule`, `MonthlySummary` | 필드와 타입이 한눈에 보임 |

<details>
<summary><b>타입 힌트로 정한 입출력 계약</b></summary>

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

</details>

<details>
<summary><b>스트리밍 구조와 10만 건 성능 분석</b></summary>

**스트리밍 구조**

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

**10만 건 측정 결과**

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

**병목**

1. **모든 명령이 매번 파일 전체를 읽습니다.** 메모리는 일정하지만 시간은 거래 수에 비례합니다(10만 건에 0.2~0.4초).
2. **update/delete가 가장 느립니다.** id 확인용으로 한 번(약 0.39초), 임시 파일에 다시 쓰면서 한 번 더(약 0.92초) 읽기 때문입니다. 안전한 교체의 대가입니다.
3. **add는 한 줄을 쓰려고 전체를 읽습니다.** 가장 큰 id 번호를 찾기 위해서입니다.
4. **필요 없는 줄도 객체로 바꿉니다.** `summary --month`는 한 달치만 필요하지만 모든 줄을 `Transaction`으로 만든 뒤 걸러냅니다.

**개선 방안 (미구현)**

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

## 7. 보너스 과제

### 7-1. 백업

`backup` 한 번으로 저장 파일 4개를 `data/backups/backup_연월일_시분초.zip` 하나로 묶습니다. 압축을 풀어 `data` 폴더에 덮어쓰면 그 시점으로 복구됩니다.

```text
$ python -m budget_app backup
[완료] 백업 파일: data\backups\backup_20261227_122656.zip
포함된 파일: transactions.jsonl, categories.jsonl, budgets.jsonl, recurring.jsonl
```

- 같은 초에 두 번 실행해도 기존 백업을 덮어쓰지 않습니다. 실패하면 반쯤 만든 zip은 지웁니다.

<details>
<summary><b>📷 백업 폴더, zip 내용, 복구 확인 화면 보기</b></summary>

![backup 명령 실행 화면](docs/images/07_backup_run.png)

![타임스탬프가 붙은 백업 zip 파일 목록](docs/images/08_backup_folder.png)

![백업 zip 안에 들어 있는 저장 파일 (반복 내역 기능 추가 전 화면이라 3개)](docs/images/09_backup_zip_inside.png)

![거래를 삭제한 뒤 백업으로 복구한 화면](docs/images/10_backup_restore.png)

</details>

### 7-2. 반복 내역

월급·월세 같은 반복 내역을 규칙으로 등록하고, 원하는 달에 한 번에 생성합니다.

```text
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
| `recurring list` | 규칙과 이미 생성한 달 확인 |
| `recurring apply --month YYYY-MM` | 그 달의 거래를 규칙대로 생성 |

- 31일처럼 없는 날짜는 **그 달의 마지막 날**로 생성합니다. (윤년 포함, 위 예시의 2월 29일)
- 이미 생성한 달은 다시 만들지 않습니다(중복 방지).

<details>
<summary><b>생성 규칙과 예외 처리</b></summary>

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

</details>

### 7-3. 출력 테이블 정렬

`list`, `search`, `update`, `recurring` 결과를 열이 맞춰진 표로 출력합니다. 한글은 터미널에서 두 칸을 차지하므로 `unicodedata.east_asian_width()`로 화면 너비를 계산하고, 금액은 오른쪽 정렬과 천 단위 쉼표를 넣습니다. 표를 만드는 코드는 `formatters.py`로 분리했습니다.

![열이 정렬된 list 실행 화면](docs/images/06_list_table.png)

### 7-4. 저장 원자성 강화

update, delete 등 파일을 다시 쓰는 작업은 임시 파일에 전부 쓴 뒤 `Path.replace()`(rename)로 원본과 한 번에 교체합니다. 저장 도중 일부러 오류를 냈을 때 **원본이 그대로 남고 임시 파일도 지워지는 것**을 확인했습니다.

<details>
<summary><b>검증 스크립트와 결과</b></summary>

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

</details>

---

## 8. 알려진 제한 사항

- **동시 실행:** 한 사용자가 한 번에 한 명령을 실행하는 것을 전제로 하며 파일 잠금은 없습니다. 두 터미널에서 동시에 쓰면 나중에 저장한 쪽만 남을 수 있습니다.
- **id 재사용:** id는 "가장 큰 번호 + 1"이라, 가장 마지막 번호를 삭제하면 그 번호가 다시 쓰일 수 있습니다. 저장된 거래끼리는 항상 유일합니다.
- **import 중복:** 같은 CSV를 두 번 가져오면 거래가 중복 추가됩니다.
- **파일 잠김(Windows):** 저장 파일이나 CSV를 엑셀 등으로 열어 두면 저장할 수 없다는 오류가 납니다. 파일을 닫고 다시 실행합니다.
- **반복 규칙의 카테고리:** 카테고리 삭제 시 거래에서 쓰는지만 확인하므로, 반복 규칙만 쓰는 카테고리는 삭제할 수 있습니다. 이 경우 apply에서 그 규칙을 건너뜁니다.