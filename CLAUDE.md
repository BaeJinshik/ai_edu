# bakerydemo 현대화 — Claude 작업 규칙 (초안 v0.1)

> 초안이다. 사용자가 읽고 고친 뒤에 확정한다. `[결정 필요]`는 사용자가 정할 자리다.
> 모호하거나 지시가 충돌하면 추측하지 말고 **사용자에게 먼저 되묻는다.**

## 0. 자원 맥락
| 항목 | 값 |
|---|---|
| OS · 셸 | Windows 11 Pro (10.0.26300) · PowerShell(주) · Git Bash(보조) |
| CPU · RAM | i7-11800H 8코어 · 31.7GB |
| GPU | NVIDIA RTX 3060 Laptop (이 작업은 GPU를 쓰지 않는다) |
| 키트 Python | `..\.tools\python\cpython-3.10.22-*` (원본), `cpython-3.12.16-*` (목표) — PATH에 없다 |
| 원본 가상환경 | `.venv` (Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10) — **읽기 전용 기준** |
| 목표 가상환경 | `.venv312` (Python 3.12.16 · Django 6.0.11 · Wagtail 8.1) — **현재 기본 환경** |
| DB | `bakerydemodb`(SQLite, git 무시) — **2026-12-14에 Wagtail 8.1 스키마로 올림.** 올리기 전 백업 `bakerydemodb.before`(저장소 안, git 무시, 원본 스키마) |
| 서버 | `.\.venv312\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ (원본 `.venv`로는 이 코드와 올린 DB를 읽을 수 없다) |

- 가상환경은 활성화하지 않고 경로로 부른다. 예: `.\.venv\Scripts\python.exe manage.py test`
- 명령은 한 줄에 하나씩. `;` · `&&`로 잇거나 `cd`를 앞에 붙이지 않는다(셸은 이미 이 폴더에 있다).
- 답과 보고는 한국어로 쓴다.

## 1. 현황 · 문제 · 목표
**현황** — Wagtail 공식 예제 사이트 bakerydemo(64a1021, 2022-04-11)가 2022년 판 그대로 멈춰 있다. 태그 `legacy-start`가 기준점이다.
| 구성 | 지금 | 목표 |
|---|---|---|
| Python | 3.10.22 | 3.12 |
| Django | 4.0.10 | 6 |
| Wagtail | 2.16.3 | 8.1 |
| 화면 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond → **jQuery 3.7.1 · bootstrap.js 3.4.1로 교체됨**(IE8용 제거, 단계 5) | 지원되는 판 |

**문제** — ① 알려진 취약점 100건 이상(절반이 Pillow) ② 묶인 의존성(Wagtail 2.16이 Pillow<10을 묶고, Pillow 9.5는 Python 3.12용 설치 파일이 없다) ③ 지원 끝난 프런트(☰ 메뉴가 jQuery 1.12.4 · bootstrap.js에 기댄다) ④ 테스트 0개. 넷은 이어져 있어 하나씩 따로 올릴 수 없다.

**목표** — Wagtail 8.1 · Django 6 · Python 3.12에서 돌고, 유저 기능은 그대로.
범위는 유저 화면(`/`, `/blog/`, `/breads/`, `/locations/`, `/search/?q=`, `/contact-us/`)과 외부 연동 API(`/api/v2/pages/`)뿐이다. **`/admin/`은 범위 밖.**

**완료 조건 (넷 모두 참)**
1. 설치된 판이 Wagtail 8.1 · Django 6 · Python 3.12 (`.venv312\Scripts\python.exe -m pip show wagtail django`)
2. 기능 중심 테스트가 모두 통과하고 테스트 수가 줄지 않았으며, 화면이 원본과 같다
3. API 응답과 DB의 페이지 · 이미지 수가 올리기 전과 같다
4. 기준점과 올린 결과가 커밋되어 있다 (`git log --oneline` · `git status`)

**접근** — ① 기능을 먼저 테스트로 고정 ② 새 가상환경에 목표 판으로 한 번에 올림 ③ 돌아갈 기준점(테스트 커밋 + DB 복사) 남김. 막히면 기준점으로 돌아가 Wagtail 지원 표 순서로 판을 나눠 올린다.

## 2. 진행 방식 · 보고 체계
**워크플로우** (각 단계 산출물을 사용자가 읽고 승인해야 다음 단계로 간다)
1. 하네스(이 파일 · 권한 · 스킬 · 검증 기준) → 2. 참조 정리(`notes/REFERENCES.md`) → 3. 기능 체크리스트(`notes/FEATURE_CHECKLIST.md`) → 4. 테스트 구축 기준 → 5. 테스트 구축 + 기능–코드–테스트 매핑(`notes/FEATURE_MAP.md`) → 6. 코드 리뷰 스킬 → 7. `notes/ROADMAP.md` → 8. 단계적 수정 · 리뷰
- 단계마다 **먼저 묻거나 계획을 보이고**, 사용자가 승인한 뒤 실행한다. 분석과 근거 기반 추천까지가 내 몫이고 적용 판단은 사용자가 한다.
- 각 단계의 초안과 보고서는 사용자가 읽고 고친다. 고친 내용이 최종이다.

**보고 형식** (모든 보고 공통)
1. 결론 한 줄
2. 표: 구분 | 항목 | 결과 | 근거(`파일:줄` 또는 명령 출력)
3. 읽을 곳: 이번에 만들거나 바꾼 파일과 그 안의 절
4. 사용자가 판단할 것 1~3줄
- 테스트 결과는 검사 명령의 출력에서만 옮긴다. 직접 확인하지 못한 것은 **「추측」** 이라고 쓴다.

**md 파일 작성 체계**
- 두괄식(결론 먼저), 표 우선, 명료한 어휘. 사용자가 읽고 바로 판단할 수 있게 쓴다.
- 근거는 파일:줄, 명령 출력, 공식 문서 URL로 단다.
- 기록 위치는 `notes/`(아래 구조도). 판단과 그 까닭은 `notes/decisions.md`에 한 줄씩.

## 3. 프로젝트 구조도 · 폴더 권한
```
bakerydemo/                  ← 저장소 맨 위 (앱 코드는 안쪽 bakerydemo/)
├── CLAUDE.md                ← 이 파일
├── .claude/                 ← agents · skills · settings(.local).json — 쓸 때마다 확인
├── bakerydemo/              ← 앱 코드(base · blog · breads · locations · search · settings · templates · static)
├── requirements/            ← 의존성 파일 — 고치기 전에 묻는다
├── notes/                   ← 요청 · 체크리스트 · 매핑 · 차이 분석 · 리뷰 · 결정 — 묻지 않고 쓴다
├── harness/                 ← 검증 기준(CONTRACT.md) · 검사 명령 — 만든 뒤 .py는 고치지 않는다
├── tests/                   ← 기능 중심 테스트 · tests/expected/ 기대값(베이스라인 뒤 고치지 않는다)
├── .venv/                   ← 원본 가상환경 — 읽기 전용, 바꾸지 않는다
├── .venv312/                ← 목표 가상환경(4부)
└── bakerydemodb             ← 실제 DB — 테스트 통과 · 백업 · 사용자 승인 전에는 올리지 않는다
```
| 폴더 · 파일 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| 앱 코드 `bakerydemo/` | 고칠 때마다 묻는다. 수정 단계에서 승인된 「바꿀 파일」만 고친다 |
| `requirements/` · `.claude/` | 고치기 전에 묻는다 |
| `tests/` · `tests/expected/` | 테스트 스킬로 만들 때만 쓴다. 베이스라인 뒤에는 고치지 않는다 |
| `.venv/` · 태그 `legacy-start` · `bakerydemodb` | 건드리지 않는다 (DB는 승인된 올리기 단계만) |
| 셋업 산출물(`.venv*/` · `..\.tools\`) | 커밋에 끼지 않는다 |

## 4. 제약 · 공통 기준
1. **한 번에 올린다**: 목표(Wagtail 8.1 · **Django 6.0** · Python 3.12)는 새 가상환경에 설치해 한 번에 올린다. 설치나 테스트에서 막히면 **멈추고 막힌 지점 · 해 본 것 · 선택지를 사용자에게 문의한다.** 판을 나눠 올릴지는 사용자가 정한다(공식 문서는 한 판씩을 권하고, Wagtail 2.16과 8.1은 지원 Python이 겹치지 않아 막힐 가능성이 크다 — `notes/REFERENCES.md` §1).
2. **테스트와 기대값은 고치지 않는다.** 통과시키려고 기능 명세나 기대 결과를 바꾸지 않는다. 테스트가 실패하면 멈추고 원인을 먼저 보고한다. 새 판이 원본 버그를 고쳐 결과가 달라지면 재현할지 기대값을 바꿀지 사용자에게 묻는다.
3. **기대값은 원본이 실제로 낸 출력이다** (태그 `legacy-start` + `.venv`). "옳은 동작"이 아니라 "지금 동작"을 지킨다. 원본의 버그도 지키고 표시만 한다.
4. **커밋은 사용자가 요청할 때만 하고, 할 때마다 확인 창에서 사용자가 승인한다**(`git commit`은 ask). 커밋은 `modernize` 브랜치에 단계별로 한다(`main`은 원본 그대로). 태그 · push · `reset --hard` · `clean`은 하지 않는다(deny) — 태그(`baseline` 등)와 push는 사용자가 한다. 커밋 메시지는 한국어로 쓰고 끝에 공동 작성자 줄을 붙인다.
5. 파일은 편집 도구로만 고친다. 셸이나 스크립트로 파일을 쓰지 않는다.
6. 확정한 「바꿀 파일」 밖은 읽기만 한다. 원인에 직접 관련된 코드만, 어떤 입력에도 맞는 일반적인 코드로 고친다. 테스트 데이터에 맞춘 분기나 상수는 테스트를 속이는 것이다.
7. 분석 단계(차이 분석 · 체크리스트 · 로드맵)에서는 코드를 고치거나 설치하지 않는다.
8. 서브에이전트는 사용자에게 묻지 못한다. 판단할 수 없으면 중단하고 보고한다. 병렬은 읽기 · 분석 · 테스트 작성 · 리뷰까지만, **앱 코드 수정은 순차**.
9. 참조는 아래 §10에 매핑된 공식 문서 · MCP를 기준으로 삼는다(근거 · 설명은 `notes/REFERENCES.md`). 매핑에 없는 문서를 임의로 탐색하지 말고 사용자에게 묻는다. MCP는 설치하지 않는다(결정 기록 `notes/decisions.md`).
10. 사용자의 판단은 `notes/decisions.md`에 까닭과 함께 한 줄씩 기록한다.
11. **「됐다」는 `harness/check.py`의 출력으로만 말한다**(완료 기준은 `harness/CONTRACT.md`). 작업이 끝날 때마다 `py -3.12 harness\check.py`를 돌려 `실패 0`을 확인하고 그 요약 줄을 보고에 붙인다.
12. 기대값은 베이스라인 때 **한 번만** 쓴다. 절차는 `harness/CONTRACT.md` 6절 — 사용자가 `settings.json`의 deny `Edit(/tests/expected/**)`를 잠시 빼고, 쓴 뒤 되돌리고 커밋 · 태그 `baseline`을 단다. 내가 deny를 풀거나 `.claude/`의 권한 줄을 지우는 편집을 요청하지 않는다.

## 5. ID 컨벤션
- 기능 ID `F-{DOMAIN}-{NNN}`, 테스트 ID `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` — 대문자 영문 + 고정 3자리 숫자.
- DOMAIN: `MENU`(메뉴·내비) · `BLOG` · `BREAD` · `LOCATION` · `SEARCH` · `CONTACT` · `API` · `DATA` · `COMMON`(업무 도메인이 없는 공통 — 화면 열림 등). 목록에 없는 도메인은 사용자 승인 뒤에만 추가한다.
- TYPE: `FUNC`(지킬 기능) · `INT`(여러 화면 연계) · `REG`(회귀) · `PERF`(측정)
- 저장소 안에서 고유하고, 리팩터링 · 파일 이동 · 함수명 변경에도 유지하며, 삭제된 ID는 재사용하지 않는다.
- 모든 테스트는 검증 대상 기능 ID를 명시한다. 하나의 테스트가 여러 기능을 검증하면 다대다로 `notes/FEATURE_MAP.md`에 기록한다.
- 표시 방법: 테스트 메서드에 데코레이터 `@covers("F-기능ID", test_id="T-…")`(`tests/base.py`)를 붙인다. Django `tag`로 기능 ID · 테스트 ID가 태그가 되어 `manage.py test --tag F-BLOG-002`로 선별 실행하고, `tests/test_ids.py`가 기계로 검사한다. 하나의 테스트가 여러 기능이면 `@covers("F-A-001", "F-B-002", test_id=…)`. 🐞 원본 특성은 `quirk=True`를 더한다. (이전의 「주석 한 줄」 표시를 대체한다 — 사용자 승인 2026-12-14)
- 예시(규칙만 적으면 실행마다 다르게 읽으므로 둔다):
  - 체크리스트 줄: `- F-BLOG-002 블로그에서 태그를 누르면 그 태그의 글만 남는다`
  - 테스트: `@covers("F-BLOG-003", test_id="T-BLOG-003-FUNC-001")` 위에 `def test_blog_003_tag_filter(self):`
- ID 중복 · 형식 위반 · 누락 · 끊어진 참조는 하네스가 자동 검증한다(검증용 테스트로 구현, 5단계).

## 6. 테스트 표준
1. 모든 기능 중심 테스트는 **Given(데이터) → When(실행) → Then(결과)** 주석으로 나눈다.
2. 내부 구현이 아니라 **외부에서 관측되는 결과**(화면 글자 · 순서 · 링크 · API 응답의 항목 이름과 값 · DB의 페이지 · 이미지 수)만 검증한다. HTML 세부나 내부 부품이 바뀌어도 깨지지 않게.
3. 테스트 데이터 생성 · 환경 설정 · 검증 로직은 공통 Fixture · Factory로 모으고 중복 구현을 만들지 않는다. 새 테스트는 기존 것을 먼저 재사용한다.
4. 같은 기능의 케이스 확장은 Parameterized Testing(`subTest`)으로 한다. 입력 · 기대 결과 · 테스트 ID를 한 행으로 둔다.
5. 정상값 · 경계값(직전 · 직후) · 비정상값 · 누락값을 둔다. 틀린 코드에서 FAIL이 나야 의미가 있다 — 완성 후 뮤테이션(일부러 버그 넣기)으로 확인한다.
6. 시각에 따라 바뀌는 값은 시각을 고정한다. 테스트 DB에는 원본과 같은 예제 데이터를 넣는다.
7. 영향 범위만 선별 실행하고, 영향 범위를 확정할 수 없으면 전체를 실행한다. 병합(커밋) 전에는 전체 회귀를 돌린다.

## 7. 기능–코드–테스트 매핑 (`notes/FEATURE_MAP.md`)
- 기능 ID ↔ 소스코드(직·간접 의존) ↔ 테스트 ID를 다대다로 기록한다. 기계가 조회할 수 있는 표 형식으로 유지한다.
- 기능 · 코드 · 테스트가 추가 · 변경 · 삭제되면 **같은 작업에서 매핑도 함께 갱신**한다. 누락을 발견하면 보고하고 확장한다.
- 선별 규칙: `git diff`로 바뀐 파일 → 매핑에서 연결된 기능 → 그 기능의 테스트만 먼저. 매핑에 없거나 「공용」이면 전체. 끝에는 늘 전체 회귀.
- 공유 파일(매핑)은 서브에이전트가 쓰지 않고 메인 대화가 일괄 기록한다.

## 8. 스킬 구축 표준
(`lab\module\app\CLAUDE.md`의 「스킬 규칙」을 이 프로젝트에 맞춘 것)
- 위치 `.claude/skills/<이름>/SKILL.md`. 머리말에 `name`(폴더 이름과 같게) · `description`(한 문장).
- 모델 · 추론 강도: 전부 `model: inherit` · `effort: medium`으로 고정한다(난도별 자동 라우팅은 하지 않는다). 더 강한 추론이 필요해 보이면 스킬을 바꾸지 말고 사용자에게 제안한다.
- 사람이 부르는 스킬은 `disable-model-invocation: true`.
- 프로젝트 고유 내용(파일 이름 · 숫자)은 스킬에 적지 않고 부를 때 `$ARGUMENTS`로 받는다. 이 파일의 규칙은 스킬에 다시 옮기지 않고 「CLAUDE.md의 …을 따른다」고 가리킨다.
- 오픈 소스 스킬(`..\optional-skills\`: upgrade-wagtail · tdd · diagnosing-bugs · code-review …)은 본문을 그대로 가져오고 동작은 이 파일 · 프롬프트로 조정한다. 가져오기 전에 출처 · 라이선스 · 이 파일과의 충돌을 점검한다.
- 만들 스킬(예정): 원인 분석 · 기능 중심 테스트 · 수정 · 코드 리뷰(리뷰는 `context: fork`).

## 9. 실행 명령
| 하는 일 | 명령 (PowerShell, 저장소 맨 위에서) |
|---|---|
| **하네스 점검 · 「됐다」 판정** | `py -3.12 harness\check.py` (목표 판까지는 `py -3.12 harness\check.py target`) — 끝줄 `실패 0`이어야 한다. 검증 기준은 `harness/CONTRACT.md` |
| 서버 | `.\.venv312\Scripts\python.exe manage.py runserver 8040` |
| Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` |
| 테스트 | `.\.venv312\Scripts\python.exe manage.py test tests` (기능 ID 선별: `--tag F-BLOG-003`) |
| 경고 포함 테스트 | `.\.venv312\Scripts\python.exe -Wa manage.py test tests` |
| 빠진 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| 원본 `.venv`의 판 목록 (pip 없음) | `py -3.12 ..\setup\kituv.py pip list -p .venv` |
| 의존성 충돌 확인 | `py -3.12 ..\setup\kituv.py pip check -p .venv312` |
| 새 가상환경 만들기 (묻고 실행) | `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312` |
| 목표 판 설치 (묻고 실행) | `py -3.12 ..\setup\kituv.py pip install -p .venv312 <패키지>` |
| 설치된 판 확인 | `py -3.12 ..\setup\kituv.py pip list -p .venv312` 또는 `.\.venv312\Scripts\python.exe -m pip show wagtail django` |
| 셋업 점검 (`lab` 폴더에서) | `py check_setup.py --app modernize` |
| DB 백업 / 복원 | `Copy-Item bakerydemodb ..\bakerydemodb.before` / `Copy-Item ..\bakerydemodb.before bakerydemodb -Force` |
- 패키지 설치는 `setup\kituv.py`로만 한다. 키트 캐시와 `UV_EXCLUDE_NEWER=2026-12-05`(`setup\kit.json`)가 자동 적용되어 재현된다. 이 날짜 이후에 나온 판은 설치되지 않는다 — 목표 판이 안 깔리면 원인을 먼저 보고한다.
- 올린 뒤라 위 명령은 `.venv312` 기준으로 고쳤다. 원본 환경(`.venv`)은 기준 기록용이고, 이 브랜치의 코드는 새 Wagtail 전용이라 원본 환경으로는 돌지 않는다(원본 확인이 필요하면 `baseline` 커밋의 임시 작업 폴더에서).
- 서버를 끈 뒤에 설치한다(Windows는 쓰는 파일이 잠긴다). git은 가상환경과 DB를 되돌리지 않는다.
- 키트 밖(시스템 Python 설치, `claude update`, 전역 설정, PATH, 레지스트리)은 바꾸지 않는다. 필요하면 사용자가 직접 한다.

## 10. 워크플로우 참조 (이 URL들을 기준으로 설계한다 — 상세 근거는 `notes/REFERENCES.md`)
| 단계 | 참조 |
|---|---|
| 체크리스트 설계 | 코드(`bakerydemo/urls.py` · `api.py` · 앱별 `models.py` · `templates/`) · [Wagtail API v2 설정](https://docs.wagtail.org/en/stable/advanced_topics/api/v2/configuration.html) · [Wagtail 설정](https://docs.wagtail.org/en/stable/reference/settings.html) |
| 테스트 구축 기준 · 테스트 구축 | [Django 테스트 개요](https://docs.djangoproject.com/en/6.0/topics/testing/overview/) · [Django 테스트 도구](https://docs.djangoproject.com/en/6.0/topics/testing/tools/) · [Wagtail 테스트](https://docs.wagtail.org/en/stable/advanced_topics/testing.html) · [unittest subTest](https://docs.python.org/3/library/unittest.html#distinguishing-test-iterations-using-subtests) |
| ☰ 메뉴 등 브라우저 JS 동작 확인 | 이 세션의 브라우저 도구(Claude in Chrome · 내장 브라우저). 서버 테스트로는 열림 동작을 검증하지 못한다. Playwright MCP는 부족할 때만 사용자와 상의 |
| 기능–코드–테스트 매핑 | 저장소 안(`git diff` · `notes/FEATURE_MAP.md`). 외부 문서 불필요 |
| 단계별 수정 (Wagtail · Django · Python) | [Wagtail 업그레이드](https://docs.wagtail.org/en/stable/releases/upgrading.html) · [Wagtail 8.1 노트](https://docs.wagtail.org/en/stable/releases/8.1.html) · 거치는 판 노트 `https://docs.wagtail.org/en/stable/releases/{M}.{m}.html` · [Django 6.0 노트](https://docs.djangoproject.com/en/6.0/releases/6.0/) · [Django 폐지 일정](https://docs.djangoproject.com/en/6.0/internals/deprecation/) · [Python 3.12 What's New](https://docs.python.org/3.12/whatsnew/3.12.html) |
| 의존성 확인 | `https://pypi.org/pypi/<패키지>/json` · [django-debug-toolbar 변경 기록](https://django-debug-toolbar.readthedocs.io/en/latest/changes.html) |
| 프런트 교체 | [jQuery 3 업그레이드](https://jquery.com/upgrade-guide/3.0/) · [Bootstrap 5 마이그레이션](https://getbootstrap.com/docs/5.3/migration/) |
| 코드 리뷰 | 위 릴리스 노트의 removed · deprecated 절 · `-Wa`(지원 중단 경고) · 로컬 리뷰 스킬 |
- 이 URL들은 `.claude/settings.json`에서 웹 읽기가 허용되어 있다(`docs.wagtail.org` · `docs.djangoproject.com` · `docs.python.org` · `pypi.org` · `django-debug-toolbar.readthedocs.io` · `getbootstrap.com` · `jquery.com`).
- 알려진 위험: `wagtailfontawesome`(2020년 이후 갱신 없음 — 설치 · 테스트에서 막히면 사용자에게 문의), Wagtail 8.1의 v2 API 폐지 예고(`/api/v2/pages/` 유지가 완료 조건). (Django 6.0의 `DEFAULT_AUTO_FIELD` 기본값 변경은 이 저장소가 `AutoField`로 명시해 영향 없음 — `notes/gap.md` C14. 대신 StreamField 텍스트→JSON 전환 · 제거된 `wagtail.core` / `edit_handlers` / `modeladmin` import가 주된 위험 — `notes/gap.md`.)
- 키트의 날짜 제한(2026-12-05) 이전 판만 설치된다. `django-debug-toolbar`는 8.0.0이 그 안의 최신이다.

## 11. 오픈 소스 스킬 사용 시 주의 (`..\optional-skills\SOURCE.md`)
- **이 파일의 규칙이 스킬 본문보다 우선한다.** 충돌하면 멈추고 사용자에게 묻는다.
- `upgrade-wagtail`: "브랜치를 만들고 단계마다 커밋하라"는 지시는 따르지 않는다(커밋은 사용자). 커밋할 때가 되면 멈추고 알린다. "동작이 바뀌었으면 테스트를 고치라"는 지시도 따르지 않는다(테스트 · 기대값 불변). 릴리스 노트 WebFetch는 `docs.wagtail.org` · GitHub `wagtail/wagtail`만 허용한다.
- mattpocock 스킬(`tdd` · `diagnosing-bugs` · `code-review` …): 용어집 · 설계 결정 기록 · 이슈 트래커는 없으니 만들지 말고 건너뛴다. `diagnosing-bugs`의 디버그 로그 삽입은 분석 단계의 "코드 고치지 않음"과 충돌하니 승인된 수정 단계에서만 쓴다.
- 설치는 복사 명령으로 `.claude/skills/<이름>/`에만 하고 고정본 내용은 바꾸지 않는다. 커밋은 하지 않는다. 쓸지는 사용자가 정한다.
- 스킬을 썼다는 사실이 결과가 옳다는 근거는 아니다. 판단은 테스트와 화면 비교로 한다.
