# ROADMAP — bakerydemo를 Wagtail 8.1 · Django 6.0 · Python 3.12로 올리는 단계별 계획

**결론:** 5단계로 나눠 올린다. 「한 번에 올린다」(사용자 결정)는 **한 번의 시도 안에서 단계마다 검증 지점을 둔다**는 뜻이다(중간 판을 거치지 않는다). 막히면 그 단계에서 멈추고 사용자에게 묻는다. 모든 단계는 **원본에서 만든 테스트 105개(기능 60개)와 원본 출력 스냅샷을 바꾸지 않은 채** 통과해야 다음으로 간다. 이 문서는 계획이며 **아직 아무것도 고치거나 설치하지 않았다.**

근거: `notes/gap.md`(막는 것) · `notes/problems.md`(PR-1~10) · `notes/FEATURE_CHECKLIST.md`(기능 60개) · `notes/FEATURE_MAP.md`(코드 ↔ 테스트) · `notes/TEST_STANDARD.md` · `notes/REFERENCES.md`(공식 문서) · `notes/decisions.md` · `CLAUDE.md`.

## 0. 최상위 목적 · 완료 조건 (두괄식)

**목적:** 2022년에 멈춘 사이트를 **유저가 쓰는 기능은 그대로 둔 채** Wagtail 8.1 · Django 6.0 · Python 3.12로 올린다.

| # | 완료 조건 | 정량 · 정성 | 확인 |
|---|---|---|---|
| 1 | 판 | Python 3.12 · Django 6.0.x · Wagtail 8.1 · Pillow 13 (`.venv312`), 원본 `.venv`는 `lock-2022.txt` 그대로 | `harness\check.py target` 「Python 3.12」 「Wagtail 8.1」 「Django 6」, `kituv.py pip check -p .venv312` |
| 2 | 기능 · 화면 | 기능 테스트 **105개 전부 통과**(수가 줄지 않음, 건너뜀 0), 🐞 quirk 테스트 포함, 30개 페이지 화면이 원본 스냅샷과 같음 | `manage.py test tests` → `Ran N tests … OK` |
| 3 | API · 데이터 | API 응답 전체가 원본 스냅샷과 같음, 페이지 31(API 30) · 이미지 37 · 문서 0 · 문의 1 · 검색어 3, 올린 실제 DB에서도 같음 | `tests.test_api` · `tests.test_data`, 올리기 전후 수 비교표 |
| 4 | 기준점 | 기준점(`baseline` 태그)과 단계별 결과가 커밋되어 있고 남은 변경이 없음 | `git log --oneline` · `git status` |
| 5 | 사람 확인 | ☰ 메뉴 열림 · 드롭다운 · 아이콘 · 화면 모양을 브라우저로 확인(`notes/keep.md` ☐) | 사용자 |

**보존해야 하는 기능:** `notes/FEATURE_CHECKLIST.md`의 F-MENU · BLOG · BREAD · LOCATION · SEARCH · CONTACT · API · DATA · COMMON 60개. 각 단계의 「참조 기능」에 영향받는 ID를 적었다. 특히 높은 위험 기능은 **메뉴(`self` 변수 · fontawesome) · 검색 · 데이터(본문 · 수)**(gap §6).

## 1. 현재 문제 · 근본 원인 · 영향 · 제약 (요약)

| 문제 | 근본 원인 | 근거(`파일:줄`) | 영향 기능 |
|---|---|---|---|
| 새 판이 설치되지 않음 | 요구 파일 상한 · Python 3.10(8.1은 ≥3.11, Django 6.0은 ≥3.12) | `requirements/base.txt:1-5` (PR-1) | 전체 |
| 서버가 켜지지 않음 | 5.0 · 6.0에서 제거된 `wagtail.core` · `edit_handlers` · `modeladmin` · `Query` 위치 | `urls.py:9`, `base/models.py:8-21`, `blog/models.py:13-18`, `breads/models.py:7-14`, `locations/models.py:9-13`, `base/blocks.py:3`, `base/wagtail_hooks.py:1`, `settings/base.py:57`, `search/views.py:5-6`, 마이그레이션 8개 (PR-2) | 전체 |
| 본문 데이터 위험 | StreamField 7개가 텍스트 저장(5.0부터 JSON 필수) | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` (PR-3) | F-DATA-004, 본문 화면 전체 |
| 화면 전반 위험 | `self` 템플릿 변수 · `wagtailfontawesome`(2020 이후 갱신 없음) | `templates/base.html:7,12`, `includes/head.html:16-31`, `header.html:27`, `navigation_tags.py:81` (PR-4) | F-MENU · F-COMMON-008 · 전 화면 |
| 검색 · 문의 · API 변경 가능성 | `Query` 이동 · `AbstractEmailForm` · v2 API 폐지 예고 | `search/views.py:38-41`, `base/models.py:330-367`, `api.py` (PR-5~8) | F-SEARCH · F-CONTACT · F-API |
| 지원 끝난 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | `base.html:42-43`, `header.html:8,23`, `head.html:43-47` (PR-9) | F-MENU-005 |

**기술적 제약:** Bootstrap 3.3.7 JS는 jQuery 3을 거부한다(jQuery ≥ 3이면 오류) → jQuery 3로 올리면 Bootstrap 3.4.x JS도 함께 올려야 한다(추측, 단계 5에서 확인). 키트의 날짜 제한(2026-12-05)으로 설치되는 Wagtail은 8.1(8.1.1 아님). 이 PC에 Node가 있으나 MCP는 설치하지 않는다(`decisions.md`).

## 2. 변경하는 것 · 하지 않는 것

| 구분 | 대상 |
|---|---|
| **바꾼다**(앱 코드) | `bakerydemo/**/*.py`(models · blocks · views · urls · templatetags · wagtail_hooks · settings), `bakerydemo/*/migrations/*.py`, `bakerydemo/templates/**`, `bakerydemo/static/js/*`, `requirements/base.txt` |
| **새로 만든다** | `.venv312/`(git 무시), 새 마이그레이션(StreamField 정의가 바뀌는 앱), 갱신한 정적 파일(jQuery · Bootstrap JS) |
| **기록한다** | `notes/`(분석 · 결정 · 리뷰 · 보고서) |
| **바꾸지 않는다** | `tests/`(전부) · `tests/expected/` · `harness/check.py` · `harness/CONTRACT.md`(변경 이력만) · 원본 `.venv` · 태그 `legacy-start` · `bakerydemodb`(승인된 단계 3 이전) · `/admin/` 화면 · `requirements/production.txt` |
| **판단이 필요하면 멈춘다** | 테스트 실패 · 새 판이 원본 버그를 고친 경우(화·목요일 영업 상태 · 공백 검색어 500) · 범위 밖 파일 수정 필요 |

**사용자 결정(미정 — 추천안으로 진행하고 기록, 바꾸려면 알려 달라):** ① `modeladmin`: **관리 메뉴 등록 제거**(`/admin/` 범위 밖, 외부 패키지 호환은 미확인) ② 프런트: **jQuery 3 + Bootstrap 3.4.x 유지**(화면 불변에 안전, Bootstrap 5 이관은 템플릿 전체 영향) ③ `wagtailfontawesome`: **먼저 그대로 시도, 실패하면 멈추고 문의**.

## 3. 선행 조건 (단계 1 전에)

| # | 조건 | 상태 |
|---|---|---|
| A | 원본 출력 기록 `tests/expected/`(s0_api.json · s0_pages.json) + 테스트 수 기록 → 테스트 105개 전부 통과 | **대기: 사용자가 `settings.json`의 deny 줄을 빼는 절차(`harness/CONTRACT.md` 6절)** |
| B | 기준점 태그 `baseline`(사용자가 단다) | 대기 |
| C | DB 백업 `..\bakerydemodb.before` | 단계 3 직전(이미 있으면 확인) |
| D | 서버가 켜져 있지 않을 것(Windows는 쓰는 파일이 잠긴다) | 매 설치 전 |

## 4. 단계

공통 규칙: 단계마다 ① 작업 전 `git diff` · `git status` 확인 ② 작업 후 영향 범위 테스트 → 전체 → `check.py target` ③ 실패하면 원인을 추적하고 앱 코드만 고친다(테스트 · 기대값 금지) ④ `review-diff`로 리뷰해 `notes/REVIEW_LOG.md`에 이어 적고 **필수 수정이 없고 완료 조건을 채워야** 다음 단계 ⑤ 커밋은 사용자가 요청할 때(확인 창).

### 단계 1 — 환경 · 의존성 (PR-1)
| 항목 | 내용 |
|---|---|
| 목적 | 목표 판을 새 가상환경에 설치할 수 있게 한다 |
| 선행 조건 | 선행 A · B · D |
| 해결 대상 | gap P1~P8 |
| 변경 범위 | `requirements/base.txt`: `Django>=6.0,<6.1` · `wagtail>=8.1,<8.2` · `wagtailfontawesome>=1.2.1` · `django-debug-toolbar>=8.0,<9`(`django-dotenv`는 그대로). `.venv312/` 생성 |
| 작업 방법 | ① `& (…cpython-3.12.16-*\python.exe) -m venv .venv312`(묻고 실행) ② `py -3.12 ..\setup\kituv.py pip install -p .venv312 -r requirements\base.txt`(묻고 실행, 키트 날짜 제한 자동 적용) ③ 판 확인 |
| 예상 결과 | 설치 성공: Django 6.0.11 · Wagtail 8.1 · Pillow 13.0.0 · django-debug-toolbar 8.0.0 · wagtailfontawesome 1.2.1 (`gap.md` 풀이 시험과 같음) |
| 완료 조건 | `kituv.py pip check -p .venv312` 충돌 없음 · `check.py target`의 판 3줄 통과 · 원본 `.venv` 불변(`check.py`의 「원본 .venv = lock-2022.txt」) |
| 참조 기능 · 코드 · 테스트 | 기능 전체(아직 실행 불가). 코드: `requirements/base.txt`. 문서: Wagtail 업그레이드 · 8.1 노트 |
| 막히면 | 설치 실패(판 조합 · 날짜 제한 · `wagtailfontawesome`) → 에러 원문과 선택지를 사용자에게 문의(판을 나눌지) |

### 단계 2 — 코드 이관: 제거된 import · 패널 · 앱 (PR-2)
| 항목 | 내용 |
|---|---|
| 목적 | 새 판에서 서버가 켜지고 테스트가 import되게 한다 |
| 선행 조건 | 단계 1 완료 |
| 해결 대상 | gap C1 · C2 · C4 · C5, D5 |
| 변경 범위 | `wagtail.core.*` → `wagtail.*`(`wagtail.models` 등): `urls.py` · 모델 4개 · `blocks.py` · `navigation_tags.py` · `search/views.py` · `load_initial_data.py` · 마이그레이션 8개(`wagtail updatemodulepaths` 활용 가능). `FieldPanel`/`MultiFieldPanel`/`InlinePanel`/`FieldRowPanel`/`PageChooserPanel` → `wagtail.admin.panels`, `StreamFieldPanel`/`ImageChooserPanel`/`SnippetChooserPanel` → `FieldPanel`. `Query` → `wagtail.contrib.search_promotions.models`. `settings/base.py`에서 `wagtail.contrib.modeladmin` 제거, `base/wagtail_hooks.py` 관리 메뉴 등록 제거(결정 ①) |
| 작업 방법 | 모듈 경로 변경 → 패널 변경 → `modeladmin` 제거 → `Query` 이동. 한 종류씩 바꿔 `manage.py check`로 확인 |
| 예상 결과 | `manage.py check` 통과. 마이그레이션은 아직 StreamField 때문에 어긋날 수 있음 |
| 완료 조건 | `.venv312`로 `manage.py check` 오류 0 · 코드에 `wagtail.core` · `edit_handlers` import 0건(검색) · `tests` 패키지가 import됨(`manage.py test tests.test_ids`) |
| 참조 기능 · 테스트 | 전체 기능의 전제. 먼저 `tests.test_ids`(import · ID 검사) |
| 막히면 | `updatemodulepaths`가 마이그레이션을 못 고침 · 외부 패키지가 필요한 항목 → 문의 |

### 단계 3 — 데이터 전환: StreamField · 마이그레이션 (PR-3)
| 항목 | 내용 |
|---|---|
| 목적 | 텍스트로 저장된 본문 7개를 새 판이 읽게 하고 DB를 올린다 |
| 선행 조건 | 단계 2 완료 · DB 백업(선행 C) |
| 해결 대상 | gap C3 · D1 · D2 · D4 |
| 변경 범위 | 7개 `StreamField` 정의(필요하면 `use_json_field` 제거 후 새 마이그레이션), 새 마이그레이션 파일(앱별), 픽스처 로드 확인 |
| 작업 방법 | ① **DB 복사본**(`bakerydemodb`를 임시 폴더에 복사)으로 `migrate` 시험 → 전환 결과(본문이 그대로 읽히는지) 확인 ② `makemigrations`로 앱 마이그레이션 생성 ③ 테스트 DB에서 S0 픽스처 로드 ④ 통과하면 **사용자 승인 뒤** 실제 DB 마이그레이션(`migrate` 는 확인 창) + `update_index` |
| 예상 결과 | SQLite에서는 TextField → JSONField가 저장 형식을 바꾸지 않을 가능성이 높다(**추측** — 복사본으로 확인) |
| 완료 조건 | 복사본 · 실제 DB에서 페이지 31 · 이미지 37 · 문서 0 · 문의 1 · 검색어 3 동일, `tests.test_data` 통과(본문 렌더링 스냅샷 포함), `makemigrations --check --dry-run` 변경 없음 |
| 참조 기능 · 테스트 | F-DATA-001~006 · F-COMMON-003 · 본문을 쓰는 모든 화면 — `tests.test_data` · `tests.test_common` |
| 막히면 | 본문이 손상되면 즉시 복사본 폐기 · 원인 보고 · 백업으로 복원(`Copy-Item ..\bakerydemodb.before bakerydemodb -Force`) |

### 단계 4 — 화면 · 기능 안정화 (PR-4 ~ PR-8)
| 항목 | 내용 |
|---|---|
| 목적 | 105개 테스트를 모두 통과시킨다 |
| 선행 조건 | 단계 3 완료 |
| 해결 대상 | gap C5~C12 · T1~T6 (메뉴 · `self` 변수 · fontawesome · 검색 · 문의 · API · 태그) |
| 변경 범위 | 실패한 테스트가 가리키는 앱 코드 · 템플릿만(원인에 직접 관련된 일반적인 수정). `settings/base.py`의 설정 변경(`INDEX`→`INDEX_PREFIX` 등) |
| 작업 방법 | `manage.py test tests`를 돌려 실패를 도메인별로 모은다 → 도메인마다 `analyze-cause`로 원인 · 범위 → `fix-issue`로 수정 → 영향 범위 테스트 → 전체. 새 판이 🐞 원본 특성(화 · 목요일 영업 상태 · 공백 검색어 500 · 문의 오류 표시)을 고쳐 테스트가 실패하면 **멈추고 사용자에게 재현 여부를 묻는다** |
| 완료 조건 | `manage.py test tests` → `Ran 105 tests … OK`(건너뜀 0) · `check.py target` 실패 0 · quirk 테스트 전부 통과(`--tag quirk`) |
| 참조 기능 · 테스트 | 도메인별 — MENU(`tests.test_menu`) · BLOG · BREAD · LOCATION · SEARCH · CONTACT · API · COMMON. 공용 코드(`base.html` · `head.html` · `header.html` · `navigation_tags.py` · `settings`)는 매핑의 「공용」이라 전체 실행 |
| 막히면 | `wagtailfontawesome` 동작 실패 → 교체 · 제거 · 직접 유지 선택을 문의 |

### 단계 5 — 프런트 교체와 최종 검증 (PR-9)
| 항목 | 내용 |
|---|---|
| 목적 | 지원 끝난 JS를 올리고 전체를 검증한다 |
| 선행 조건 | 단계 4 완료 |
| 해결 대상 | gap F1 · F2 · F4 |
| 변경 범위 | `static/js/jquery-1.12.4.min.js` → jQuery 3.x, `static/js/bootstrap.min.js` → Bootstrap 3.4.x JS, `templates/base.html:42-43` 참조, `includes/head.html:43-47`(IE8용 html5shiv · respond 제거), 사용하지 않는 정적 파일 정리 |
| 작업 방법 | 공식 배포본을 내려받아(출처 URL · 버전 기록) 교체. 서버 테스트로 열림 동작은 검증할 수 없으므로 정적 참조 · 파일 존재 · 응답 200을 테스트하고, 열림 동작은 **사용자가 브라우저로 확인** |
| 완료 조건 | 완료 조건 1~4 충족, 전후 비교 보고서 `notes/report.md`(판 · 테스트 · 화면 · 데이터 · 커밋 5항목, 줄마다 명령 출력 근거), ☰ 메뉴 확인 요청 |
| 참조 기능 · 테스트 | F-MENU-005(브라우저), F-COMMON-008 · 전체 회귀 |
| 막히면 | 배포본 내려받기 · 호환 문제 → 문의 |

## 5. 영향 범위 선별 · 전체 회귀 규칙

- 수정 전후에 `git diff --name-only`로 바뀐 파일을 구하고 `notes/FEATURE_MAP.md` 코드 칸에서 기능 → 테스트를 찾아 `manage.py test --tag F-…`로 먼저 돌린다.
- 공용 코드이거나 표에 없거나 영향 범위를 확정할 수 없으면 전체(`manage.py test tests`). 단계 완료 시 · 커밋 전에는 늘 전체.
- 코드가 바뀌면 같은 작업에서 `FEATURE_MAP.md`를 갱신한다(`tests/test_ids.py`가 테스트 칸을 검사).

## 6. 기록 양식

**단계 실행 · 검증 기록** (단계마다 이 표를 복사해 `notes/REVIEW_LOG.md`에 채운다)
| 항목 | 값 |
|---|---|
| 단계 · 날짜 | |
| 바뀐 파일(`git diff --stat`) | |
| 실행한 명령과 요약 줄 | `manage.py test …` → `Ran N … OK/FAILED` / `check.py target` 마지막 줄 |
| 통과 · 실패 · 미실행 | |
| 변경 사유 | |
| 기능 보존 여부(기능 ID · 🐞 포함) | |
| 잔여 위험 | |
| 사용자 결정이 필요한 것 | |

**리뷰 기록** (`review-diff` 결과를 한 파일에 누적, 필수 수정이 없고 완료 조건을 채운 뒤에만 다음 단계)
| 구분 | 확인 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 승인한 파일만 · 테스트 · 기대값 · `.venv` 불변 | | `git diff`의 `파일:줄` |
| 기능 보존 | 테스트 수 · quirk · 건너뜀 0 | | 테스트 출력 |
| 완료 조건 | 단계의 완료 조건 | | 검사 출력 |
| 지적 | 필수 수정 / 참고 | | `파일:줄` · 고칠 방법 |

## 7. 사용자가 판단할 것
1. **선행 A · B**: 원본 출력 기록을 위해 `settings.json`의 deny 줄 `Edit(/tests/expected/**)`을 **사용자가** 잠시 빼고 알려 달라(직접 하시거나 「내가 빼도 된다」고 명시). 기록 · 테스트 수 기록 · 커밋 뒤 deny를 되돌리고 `baseline` 태그를 달아 달라.
2. **결정 ① ② ③**(§2)을 추천안으로 진행해도 되는지.
3. 단계 3의 **실제 DB 마이그레이션**은 복사본 시험이 통과하면 승인을 요청한다.
4. 이 계획의 단계 수 · 순서에 고칠 곳이 있는지.
