# 테스트 구축 기준 (TEST_STANDARD) — Fixture · Factory · Parameterized 공통 설계

**결론:** 이 프로젝트의 테스트는 **한 벌로 원본(`.venv`: Python 3.10 · Django 4.0 · Wagtail 2.16)과 목표(`.venv312`: Python 3.12 · Django 6.0 · Wagtail 8.1) 양쪽에서 돌아야** 한다. 그래서 기준의 핵심은 ① 버전 호환 계층(`compat`) ② 사용자가 보는 결과만 검증하는 공통 검증 도구(`helpers`) ③ Factory로 만드는 작은 데이터 + 원본 예제 데이터 스냅샷 ④ `subTest` 기반 케이스 표 ⑤ 기능 ID 태그로 하는 선별 실행이다. 이 문서는 기준이며, **테스트 코드는 아직 만들지 않았다**(5단계, 사용자 승인 뒤).

근거: `CLAUDE.md` §5 · §6 · §7, `notes/FEATURE_CHECKLIST.md`(기능 60개 · 데이터 · 케이스), `notes/gap.md`, 공식 문서 — Django 테스트 [개요](https://docs.djangoproject.com/en/6.0/topics/testing/overview/) · [도구](https://docs.djangoproject.com/en/6.0/topics/testing/tools/), [Wagtail 테스트](https://docs.wagtail.org/en/stable/advanced_topics/testing.html), [unittest subTest](https://docs.python.org/3/library/unittest.html#distinguishing-test-iterations-using-subtests).

## 1. 기술 스택과 기존 테스트 구조

| 항목 | 현재 | 기준 |
|---|---|---|
| 기존 테스트 | 0개(`find`로 확인) | 새로 만든다. 저장소 맨 위 `tests/` |
| 테스트 러너 | Django `manage.py test` | `manage.py test tests`(라벨 · `--tag` 로 선별). pytest 등 새 의존성을 추가하지 않는다 |
| 사용 가능한 도구 | 양쪽 venv에 모두 있는 것만: `django.test` · `unittest` · `unittest.mock` · `beautifulsoup4`(Wagtail 의존성, 2.16 · 8.1 모두 포함) | 새 패키지 설치 금지(`.venv` 불변). 시각 고정은 `unittest.mock`으로 한다(freezegun 불필요) |
| Python 문법 | 3.10 이상 | 3.11+ 전용 문법 · 표준 라이브러리 기능을 쓰지 않는다(원본 3.10에서도 돌아야 함) |
| 설정 | `bakerydemo.settings.dev` | 테스트가 별도 DB를 만들므로 `bakerydemodb`는 바뀌지 않는다. 검색은 `database` 백엔드 |

## 2. 디렉터리 구조 (제안)

```
tests/
├── __init__.py
├── compat.py        # 버전 호환 import: wagtail.core.* ↔ wagtail.* · edit_handlers 등
├── factories.py     # Factory: 도메인별 데이터 생성(기본값 · 속성 재정의 · 의존 관계)
├── base.py          # 공통 Fixture: S0/S1 TestCase 기반 클래스, 시각 고정, 메일, 색인
├── helpers.py       # 공통 검증 로직: HTML 파서 · 정규화 · 단언 도우미
├── cases/           # Parameterized 데이터(케이스 표) — 입력 · 기대 · 테스트 ID
├── expected/        # 원본이 낸 출력(JSON). 베이스라인 때 한 번 기록, 이후 불변
├── snapshots.py     # 화면 · API 스냅샷: 기록(capture)과 비교가 같은 함수를 쓴다
├── mapping.py       # `@covers`를 ast로 읽는 매핑 도구(순수 파이썬) — test_ids · 매핑 생성이 사용
├── capture_expected.py   # 원본(.venv)에서 expected/ 를 만드는 스크립트(베이스라인 때 한 번만 실행)
├── test_menu.py · test_blog.py · test_bread.py · test_location.py · test_search.py
├── test_contact.py · test_api.py · test_data.py · test_common.py
└── test_ids.py      # 하네스: ID 형식 · 중복 · 끊어진 참조 · 매핑 일치 검사(테스트로 구현)
```
도메인 하나 = 파일 하나(`CLAUDE.md` §5 DOMAIN과 같음). 파일 이름이 선별 실행 라벨이 된다(`manage.py test tests.test_blog`).

## 3. 공통 설계 기준 (Fixture · Factory · Parameterized)

### 3-1. 버전 호환 계층 `compat.py` (가장 중요)
- 테스트 코드는 **`wagtail.core.*` · `wagtail.models.*`를 직접 import하지 않는다.** `compat.py`가 `try`로 새 경로를 먼저, 실패하면 옛 경로를 가져와 `Page` · `Site` · `Collection` · `Image` 같은 이름을 내보낸다. 테스트 · Factory는 `from tests.compat import Page, Site`만 쓴다.
- 이유: 올리는 작업이 import 경로를 바꾸는 것이므로(gap C1) 테스트를 같이 고치면 「테스트를 고치지 않는다」 원칙을 깬다. 호환 계층은 **양쪽 모두에서 통과해야 하는 테스트를 한 벌로 유지하는 장치**다.
- StreamField 본문은 JSON 문자열(`json.dumps([...])`)로 넣는다. 2.16(텍스트)과 8.1(JSON) 양쪽에서 받아들여지는 형태다. 그 밖에 판마다 다른 API는 `compat.py` 안에서만 분기한다.
- `compat.py`는 테스트 코드의 일부다. 베이스라인 뒤 이 파일을 고치지 않는다(다른 판에서 안 돌면 사용자에게 보고).

### 3-2. Fixture (환경 설정 · 초기화 · 정리)
| Fixture | 내용 | 독립성 · 재현성 |
|---|---|---|
| `S1TestCase` | 최소 사이트: 사이트 + 루트 + 홈 + 인덱스 6개(모두 메뉴 노출). `setUpTestData`에서 한 번 만들고 읽기 전용으로 쓴다 | `TestCase`(트랜잭션 롤백)라 테스트 사이에 상태가 새지 않는다. 쓰기가 필요한 테스트는 자기 데이터를 Factory로 만든다 |
| `S0TestCase` | 원본 예제 데이터: 픽스처 `bakerydemo/base/fixtures/bakerydemo.json`을 `loaddata`(페이지 31 · 이미지 37). 읽기 전용 회귀용 | 기대값은 `expected/`의 원본 출력. 8.1에서 이 픽스처가 안 올라오면 PR-3의 문제로 보고(테스트를 바꾸지 않음) |
| `frozen_now(dt)` | `bakerydemo.locations.models.datetime`을 고정 시각으로 바꾸는 컨텍스트 매니저(`mock`) | 시각 의존 값(FEATURE_CHECKLIST LOCATION-004)을 재현 가능하게 |
| 메일 | Django `mail.outbox`(테스트 러너가 메일 백엔드를 자동으로 바꿈) | 실제 발송 없음 |
| 검색 색인 | Factory가 페이지를 만든 뒤 `update_index`를 호출하는 헬퍼 `reindex()` | 색인 상태가 결과에 영향을 주므로 명시적으로 갱신 |
- 테스트는 **서로 순서에 의존하지 않는다.** 시각 · 난수 · 네트워크(지도 · 외부 URL)에 의존하지 않는다.

### 3-3. Factory (도메인별 데이터 생성 공통화)
- 위치: `tests/factories.py`. 도메인마다 함수 하나: `make_site_tree` · `make_person` · `make_blog_post(index, title, date, tags, authors, body, live)` · `make_bread(index, title, origin, bread_type, ingredients, published_at)` · `make_location(index, title, lat_long, address, hours)` · `make_form_page(index, fields)` · `make_image(collection)` · `make_collection`.
- 모든 인자에 **기본값**을 두고 필요한 것만 **재정의**한다(`make_bread(index, origin=None)`처럼). 의존 데이터(인덱스 · Country · BreadType · Person)는 인자가 없으면 Factory가 만든다. 같은 객체를 두 번 만들지 않게 `get_or_create` 성격으로 쓴다(중복 생성 방지).
- 반환값은 호출한 테스트가 단언에 쓸 수 있는 모델 객체. 시각은 인자로 받고, 기본값은 고정 시각이다(`now()` 금지).
- 새 테스트를 쓸 때는 **기존 Factory를 먼저 재사용**하고, 같은 일을 하는 새 도우미를 만들지 않는다(리뷰 · 하네스 점검 항목).

### 3-3b. 공통 검증 도구 `helpers.py` (검증 로직 공통화)
- `get_soup(client, url)` → 응답 상태 + `BeautifulSoup`(`html.parser`). HTML을 문자열로 비교하지 않는다.
- 도메인별 추출 함수(한 번만 정의): `menu_items(soup)`(이름 · 링크 · active · 하위 메뉴), `blog_list(soup)`, `breadcrumb(soup)`, `search_results(soup)`(라벨 · 제목 · 링크), `bread_list(soup)`, `location_hours(soup)`, `form_errors(soup)`, `page_title(soup)`, `body_class(soup)`.
- 정규화 `norm(text)`: 공백 접기, 이미지 URL · 렌디션 경로 제거, 사이트 호스트(`http://127.0.0.1:8000` 등)를 `{SITE}`로 바꾸기. 비교 대상은 **사용자가 읽는 글자 · 순서 · 링크 · 개수**다(`CLAUDE.md` §6.2).
- 집합 비교가 맞는 곳(순서 미정 🐞 · 검색 점수 순서)에는 `assertCountEqual`을 쓴다.

### 3-4. Parameterized Testing
- **한 테스트 메서드 안에서 `self.subTest(case_id=…)`로 케이스 행을 돈다.** 케이스 표는 `tests/cases/<domain>.py`에 `CASES = [ {"id": …, "given": …, "when": …, "then": …}, … ]`처럼 한 형태로 둔다. 케이스를 늘릴 때는 행만 더한다.
- 행의 필수 키: `id`(예 `BLOG-003/yeast`), `given`(Factory 인자 · 요청 값), `then`(기대 결과), 선택 `note`(🐞 · ❓ 표시). 한 메서드는 하나의 실행 · 검증 흐름만 가진다(흐름이 다르면 메서드를 나눈다).
- 유형 표시: 경계값 케이스는 직전 · 경계 · 직후를 **같은 표 안에 인접한 행**으로 둔다(예 빵 11 · 12 · 13개).

### 3-5. Given–When–Then 구조
```python
@covers("F-BLOG-003", test_id="T-BLOG-003-FUNC-001")
def test_blog_003_tag_filter(self):
    for case in CASES:                          # Parameterized: 표의 한 행 = subTest 한 행
        with self.subTest(case["id"]):
            # Given: Factory로 데이터 준비
            # When: 요청 보내기
            # Then: 사용자가 보는 결과만 확인
```
(코드 예시일 뿐이며, 실제 테스트는 5단계에서 쓴다.) 주석은 `# Given:` · `# When:` · `# Then:` 세 줄로 구조를 드러낸다.

## 4. ID · 태그 · 선별 실행

| 항목 | 기준 |
|---|---|
| 기능 ID · 테스트 ID | `CLAUDE.md` §5: `F-{DOMAIN}-{NNN}` · `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`. 도메인 9개(MENU · BLOG · BREAD · LOCATION · SEARCH · CONTACT · API · DATA · COMMON) |
| 표시 방법 | **데코레이터 `covers(기능ID…, test_id=…)`**: Django `tag`로 기능 ID · 테스트 ID를 태그로 붙이고 기계가 읽을 수 있게 한다. `CLAUDE.md` §5의 주석 예시를 대체한다(주석은 선택). → **`CLAUDE.md` §5 수정 필요 — 사용자 승인 대기** |
| 특성 표시 | 🐞 원본 특성 테스트: `@tag("quirk")`와 이름에 `_quirk_`. 새 판에서 `manage.py test --tag quirk`로 달라진 특성만 따로 볼 수 있다. 브라우저 필요(☐)는 테스트로 만들지 않고 `notes/keep.md`에 남긴다 |
| 하나의 테스트가 여러 기능을 검증 | `covers("F-A-001", "F-B-002", …)`로 다대다. `notes/FEATURE_MAP.md`에도 같이 적는다(§7) |
| 선별 실행 | `manage.py test --tag F-BLOG-003`(기능 하나) · `manage.py test tests.test_blog`(도메인) · 매핑이 「공용」이거나 영향 범위를 못 정하면 전체(`manage.py test tests`) · 커밋(병합) 전에는 늘 전체 회귀 |
| ID 자동 검사 | `tests/test_ids.py`가 ① 태그된 ID의 형식 · 도메인 ② 중복 ③ 기능 ID가 `FEATURE_CHECKLIST.md`에 존재 ④ 체크리스트의 모든 기능에 테스트가 1개 이상 ⑤ 매핑 파일과 일치 — 를 검사한다. 하네스 .py 대신 테스트로 구현 |

## 5. 기대값 규칙

1. **기대값은 원본(`.venv`, 태그 `legacy-start`)이 실제로 낸 출력이다**(`CLAUDE.md` 제약 3). 옳은 동작이 아니라 지금 동작을 지킨다.
2. 기대값의 출처는 두 가지다: ⓐ `notes/FEATURE_CHECKLIST.md`의 ✔ 값(이미 원본에서 확인) ⓑ `tests/capture_expected.py`가 원본을 돌려 저장하는 `expected/*.json`(S0 화면 · API · 개수). 둘 다 **베이스라인 때 한 번만** 기록한다.
3. `expected/` · `capture_expected.py` · `compat.py`는 베이스라인 뒤 불변이다(`harness/check.py`가 `git diff <baseline>`으로 확인). 쓰기 절차: `harness/CONTRACT.md` 6절(사용자가 deny 한 줄을 잠시 뺌).
4. 일부러 버그를 넣어(뮤테이션) 테스트가 실패하는지 확인한다. 한 번에 하나만 넣고 `git restore`로 되돌린다.
5. 테스트 수는 베이스라인 때 `tests/expected/test_count.txt`에 기록하고, 이후 줄어들면 실패로 본다(`check.py target`).

## 6. 리뷰 · 하네스 검증 항목

| 점검 | 방법 | 자동 |
|---|---|---|
| 기능 ID · 테스트 ID 규칙 위반 · 중복 · 끊어진 참조 | `tests/test_ids.py` | ✔ |
| 체크리스트의 모든 기능에 테스트가 있는가 | `test_ids.py`(④) | ✔ |
| 같은 일을 하는 도우미를 새로 만들지 않았나 | 리뷰: `tests/`의 함수 정의에서 `helpers.py` · `factories.py` 중복 검색 | 리뷰 |
| 직접 `wagtail.core` · `wagtail.models` import | 리뷰/검색: `tests/`에서 `compat.py` 밖의 import | 리뷰(검색 한 줄) |
| 구현 세부(쿼리 수 · 함수 이름 · HTML 구조) 단언 | 리뷰 | 리뷰 |
| 시각 · 네트워크 · 순서 의존 | 리뷰 + 같은 테스트를 두 번 · 역순으로 실행해도 통과 | 부분 |
| 케이스 확장이 표 행 추가로만 되는가(Parameterized) | 리뷰 | 리뷰 |
| 양쪽 venv에서 통과(원본 · 목표) | 원본은 지금, 목표는 4부 | `check.py` |

## 7. 기능–코드–테스트 매핑(`notes/FEATURE_MAP.md`) 연결

- 파일은 5단계에서 처음 만든다. 형식: 기능 ID 한 행에 코드 칸(파일:함수) · 테스트 칸(테스트 ID · 메서드). `CLAUDE.md` §7 형식과 같다.
- 코드 칸 후보는 이미 `FEATURE_CHECKLIST.md`의 근거(파일:줄)에서 뽑을 수 있다. 「공용」(템플릿 `base.html` · `head.html` · `header.html` · `navigation_tags.py` · `settings/base.py` 등 여러 기능이 지나가는 파일)은 모든 기능을 영향 범위로 본다.
- 테스트 칸은 `covers(...)`의 기능 ID와 반드시 같아야 한다(`test_ids.py`가 확인).

## 8. 사용자가 판단할 것
1. **구조 · 도구**: `tests/` 위치, `bs4` 사용, 새 패키지 없음, `compat.py`로 양쪽 버전 호환 — 괜찮은지.
2. **`covers(...)` 데코레이터**로 ID를 표시하고 `CLAUDE.md` §5의 주석 예시를 대체해도 되는지(§5 수정 승인 필요).
3. **S0 픽스처를 테스트에서 `loaddata`로 쓰는 것** — 8.1에서 로드가 안 되면 PR-3 문제로 보고하고 그 테스트만 실패시키는 방식.
4. 5단계(테스트 구축)의 계획은 다음 장에 있다.
