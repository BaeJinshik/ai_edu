# 참조 정리 (2단계) — 워크플로우 단계별 공식 DOCS · MCP 추천

**결론:** 목표 판은 존재하고 설치 가능하다(Wagtail 8.1은 2026-11-02 배포 → 키트의 날짜 제한 2026-12-05 이전). 그러나 **① 공식 문서는 Wagtail을 한 판씩 올리라고 권하고 ② Python 3.10을 지원하는 판과 3.12 · Django 6을 지원하는 판이 2.16과 8.1 사이에 겹치지 않으며 ③ 의존성 `wagtailfontawesome`은 2020년 이후 갱신이 없다.** 「한 번에 올린다」 전제는 사용자가 다시 정해야 한다(아래 §1).

이 문서는 추천이다. **적용(MCP 설치 · `CLAUDE.md` 매핑 · 허용 목록)은 사용자가 읽고 지시한 뒤에만 한다.** 아직 아무것도 설치하거나 설정에 넣지 않았다.

표기: ✅ 공식 페이지에서 직접 확인 · 🔶 요약 · 검색 결과에서 얻어 직접 확인 못함 · ❓ 확인 못함. 출처 URL은 §4.

---

## 1. 확인된 사실 — 판단에 필요한 것만

| 항목 | 사실 | 표시 |
|---|---|---|
| Wagtail 8.1 | 2026-11-02 배포. Django 5.2 · 6.0 · 6.1, Python 3.11~3.15. Python 3.10 지원 제거. 최신 패치 8.1.1(`requires_python >=3.11`, `Django>=5.2`, `Pillow>=9.1.0`) | ✅ |
| Wagtail 2.16 (지금) | Django 3.2 · 4.0, Python 3.7~3.10 | ✅ |
| Django 6.0 | 2025-12-03. Python 3.12~3.14. **Python 3.12 미만 지원 중단.** `DEFAULT_AUTO_FIELD` 기본값이 `BigAutoField`로 바뀜(**이 저장소는 `settings/base.py:91`에 `AutoField`로 명시해 영향 없음 — `notes/gap.md` C14**). 이메일 API 변경. 5.0 · 5.1에서 deprecated된 기능이 제거됨 | ✅ |
| Django 6.1 | 2026-08-05. Python 3.12~3.15. 「Django 6」이 6.0인지 6.1인지 요청서에 정해져 있지 않다 | ✅ (최종판 여부는 🔶) |
| 겹침 없음 | Wagtail 2.16은 Python ≤3.10, Wagtail 8.1은 Python ≥3.11. 공식 표 기준으로 **두 판 사이에 한 번에 건널 수 있는 짝이 없다**. 중간 거점은 표에서 읽어 낸 **추측**: Wagtail 5.2 LTS(Python 3.8~3.12, Django 4.2 · 5.0) 같은 판이 Python 3.10과 3.12를 모두 지원해 다리 역할 | ✅ 표 / 추측 거점 |
| 공식 권고 | 「한 번에 한 feature release씩 올려라」「Django · Python 업그레이드는 Wagtail과 별도 단계로」. (LTS→LTS 권고는 페이지에 없음) | ✅ |
| 8.1 업그레이드 고려사항 | `ajax_template` 페이지가 `X-Requested-With`에 따라 달라짐 · 사이트맵이 모든 로케일 포함 · Python 3.10 제거 · **v2 API 폐지 예고**(우리 API는 `/api/v2/pages/`) · 내부 admin API 교체 | ✅ |
| 의존성 | 아래 표 | ✅ |

| 패키지 | 현재 요구 | 후보 | 위험 |
|---|---|---|---|
| `wagtailfontawesome` | `>=1.1.3,<1.2` | 마지막 1.2.1(2020-01-20). Wagtail 6~8 지원 표시 없음. 후속 `wagtailfontawesomesvg`는 PyPI에 없음 | **높음** — 8.1에서 동작 여부를 테스트해야 알 수 있다 |
| `django-debug-toolbar` | `>=3.2,<4` | Django 6.0 선언은 6.2.0부터. 키트 날짜 제한 이전 최신은 **8.0.0**(2026-09-01, Django 5.2/6.0/6.1). 9.0.0은 2026-12-07이라 설치 불가 | 중간 |
| `django-dotenv` | `==1.4.1` | 마지막 1.4.2(2017). Django 상한 없음 | 낮음~중간(❓ 3.12 동작) |
| Pillow(Wagtail이 당김) | — | 13.0.0(2026-10-16), Python ≥3.11. Wagtail은 `>=9.1.0`만 요구 → 묶임 해소 | 낮음 |

**결정이 필요한 것 (사용자)**
1. **한 번에 vs 단계적.** 교안 접근(한 번에)은 공식 권고와 어긋나고 Python 짝이 안 겹친다. 안: ① 한 번에 시도하고 실패가 크면 단계적(교안 순서) ② 처음부터 단계적. 추천 ①(교안 챌린지 취지, 기준점 있음). 단 「한 번에」가 실제로는 Python과 Wagtail을 동시에 건너는 것이므로 설치 단계에서 막히면 바로 보고한다.
2. **Django 6.0 vs 6.1** — 추천 6.0(요청서의 「Django 6」에 가깝고, 8.1 · 디버그 툴바 모두 지원). 6.1이 필요하면 알려 달라.
3. **`wagtailfontawesome`** 처리(교체 · 제거 · 직접 유지)는 설치 실패가 확인된 뒤에 정한다.

---

## 2. 워크플로우 단계별 참조 (근거 3줄 이내)

### 체크리스트 설계
- **`bakerydemo/urls.py` · `api.py` · 앱별 `models.py` · `templates/` (코드 자체)** — 기능은 코드와 실행 결과가 근거다. 외부 문서보다 우선한다.
- **Wagtail API v2 설정 가이드** (A1) — `/api/v2/pages/`가 노출하는 필드(`api_fields`)를 체크리스트의 입력·기대 결과로 옮길 때 쓴다.
- **Wagtail 설정 레퍼런스** (A2) — 검색 · 이미지 · 사이트맵 설정이 기능에 미치는 영향을 확인한다.
- MCP: 필수 없음. 화면 둘러보기는 사람이 한다(교안 1부).

### 테스트 구축 기준 설계 (Fixture · Factory · Parameterized)
- **Django 테스트 개요 · 테스트 도구** (B1, B2) — `TestCase`, 테스트 DB, 테스트 클라이언트가 Fixture의 공식 기반이다.
- **Wagtail 테스트 문서** (A3) — `WagtailPageTestCase`로 페이지 트리를 만든다. (이 페이지에는 `WagtailTestUtils`가 없다 ✅)
- **Python `unittest` subTest** (C1) — Parameterized Testing의 표준 도구. 정답 한 행 = `subTest` 한 행.

### 실제 테스트 구축
- 위 B1 · B2 · A3 · C1을 그대로 따른다.
- **☰ 모바일 메뉴 테스트는 Django 테스트 클라이언트로 못 한다** — 메뉴 열림이 jQuery 1.12.4 · bootstrap.js에 기대어(브라우저 JS) 서버 응답만 보면 검증이 안 된다(추측 ✔ 구조상 자명). → **브라우저 자동화 필요**: **Playwright MCP**(D1) 또는 이 세션에 이미 있는 브라우저 도구(Claude in Chrome · 내장 브라우저). 서버 테스트는 「메뉴 마크업에 항목이 있다」까지만 고정하고, 열림 동작은 브라우저로 따로 확인.
- 시각 고정이 필요한 값은 테스트에서 시각을 고정한다(CLAUDE.md §6).

### 기능–코드–테스트 매핑
- **외부 문서 불필요** — `git diff` + 기능 ID 매핑 표(`notes/FEATURE_MAP.md`)는 저장소 안에서 끝난다.
- 선택: 커버리지로 매핑을 자동 생성(교안 「규모가 커지면」) — `coverage.py`는 **아직 조사하지 않았다** ❓. 필요하다고 판단되면 그때 조사한다.

### 안전한 이관을 위한 단계별 수정 워크플로우
- **Wagtail 업그레이드 가이드** (A4) — 판 짝 표 · 「한 판씩」 권고 · 업그레이드 절차. **가장 먼저, 매 단계마다 다시 연다.**
- **Wagtail 8.1 릴리스 노트** (A5) + 거치는 판의 노트(아래 URL 패턴) — 「Upgrade considerations」 절이 고칠 곳을 알려 준다. 8.1은 v2 API 폐지 예고가 우리 외부 연동 API에 직접 걸린다.
- **Django 6.0 릴리스 노트 · 폐지 일정** (B3, B4) — `DEFAULT_AUTO_FIELD` 변경이 마이그레이션 변화를 만들 수 있다(`makemigrations --check`로 확인). 5.0 · 5.1 폐지 기능 제거 목록을 코드 검색의 근거로 쓴다.
- **Python 3.12 What's New** (E1) — 제거된 모듈(`distutils` · `imp` · `asyncore` · `asynchat` · `smtpd` 등, 3.12 페이지 확인). 앱 코드 · 의존성 검색에 쓴다. (3.11 쪽 제거 목록은 요약이라 신뢰도 낮음 🔶 — 쓰기 전에 직접 열어 확인)
- **PyPI · 변경 기록** (F1~F3) — 패키지별 판 · 날짜 · 호환 확인.
- **jQuery 3 업그레이드 가이드 · jquery-migrate · Bootstrap 5 마이그레이션** (G1~G3) — 프런트 교체 근거. Bootstrap 3→4 공식 이관 문서는 확인 못함 ❓ (5 문서는 v4→v5만 다룸 ✅).
- **로컬 스킬 `upgrade-wagtail`** (`..\optional-skills\`) — 유용하나 **Wagtail 7.3 기준으로 쓰인 고정본**이라(참조 URL에 7.3 노트) 현재 8.1과 어긋날 수 있다. 쓰기 전에 사용자 승인 필요(CLAUDE.md §10).
- MCP: **Context7**(D2)로 버전별 문서를 끌어올 수 있으나 필수는 아니다. 공식 URL을 직접 열면 같은 근거를 얻고 노이즈가 적다.

### 코드 리뷰 설계
- **Django · Wagtail 릴리스 노트의 「removed / deprecated」 절** — 리뷰 체크 항목의 근거(`-Wa`로 지원 중단 경고를 켜서 확인).
- **로컬 리뷰 스킬** (`code-review` · `requesting-code-review` · `review-diff`) — 교안 기준(범위 · 기능 보존 · 완료 조건, 「필수 수정」/「참고」).
- MCP: 필수 없음. 리뷰 결과는 가설이므로 사용자가 먼저 확인(교안).

---

## 3. MCP 후보 평가

| MCP | 용도 | 설치(출처 명시된 것) | 주의 | 추천 |
|---|---|---|---|---|
| **Playwright MCP** (microsoft/playwright-mcp) | ☰ 메뉴 열림, 화면 스크린샷 비교(원본 8040 vs 새 판) | `claude mcp add playwright npx @playwright/mcp@latest` · Node.js 20+ | README가 「보안 경계가 아니다」라고 한다. `browser_run_code_unsafe`가 임의 JS를 실행한다. 이 PC의 Node 설치 여부는 ❓ | **검토 가치 높음**(JS 동작 테스트가 달리 불가). 이 세션의 브라우저 도구로 대체 가능한지 먼저 보자 |
| **Context7** (upstash/context7) | 버전별 라이브러리 문서 주입 | `npx ctx7 setup` · Node.js 22.13+ | 커뮤니티 기여 문서라 정확성 · 보안 보장 없음(README). 검색에서 「사용자 지정 규칙」 악용 보고가 있었음 🔶 | 선택 — 공식 URL 직접 읽기로 충분 |
| `wagtail-mcp` (PyPI) | Wagtail v3 API 조작 | — | 검색 결과: Wagtail 8.0+ 의 **v3 API 미리보기용 초기 프로토타입** 🔶. PyPI 페이지는 접근 차단되어 확인 못함 ❓. 우리는 v2 API를 지켜야 하고 CMS를 조작하지도 않는다 | **비추천** |
| Django 문서 MCP | — | — | 공식 서버는 포럼 제안 단계였고 출시 여부 ❓ | 해당 없음 |

---

## 4. 출처 (이 문서가 가리키는 URL — 직접 읽은 것)

| ID | URL |
|---|---|
| A1 | https://docs.wagtail.org/en/stable/advanced_topics/api/v2/configuration.html |
| A2 | https://docs.wagtail.org/en/stable/reference/settings.html |
| A3 | https://docs.wagtail.org/en/stable/advanced_topics/testing.html |
| A4 | https://docs.wagtail.org/en/stable/releases/upgrading.html |
| A5 | https://docs.wagtail.org/en/stable/releases/8.1.html |
| — | 거치는 판 노트 패턴: `https://docs.wagtail.org/en/stable/releases/{M}.{m}.html` (예: 3.0 · 4.0 · 5.2 · 6.0 · 7.0 · 8.0) |
| B1 | https://docs.djangoproject.com/en/6.0/topics/testing/overview/ |
| B2 | https://docs.djangoproject.com/en/6.0/topics/testing/tools/ |
| B3 | https://docs.djangoproject.com/en/6.0/releases/6.0/ (6.1: .../en/6.1/releases/6.1/) |
| B4 | https://docs.djangoproject.com/en/6.0/internals/deprecation/ |
| C1 | https://docs.python.org/3/library/unittest.html#distinguishing-test-iterations-using-subtests |
| E1 | https://docs.python.org/3.12/whatsnew/3.12.html |
| F1~F3 | https://pypi.org/pypi/{wagtail, wagtailfontawesome, django-debug-toolbar, django-dotenv, Pillow}/json · https://django-debug-toolbar.readthedocs.io/en/latest/changes.html |
| G1 | https://jquery.com/upgrade-guide/3.0/ |
| G2 | https://github.com/jquery/jquery-migrate |
| G3 | https://getbootstrap.com/docs/5.3/migration/ |
| D1 | https://github.com/microsoft/playwright-mcp |
| D2 | https://github.com/upstash/context7 |
| — | 로컬: `..\optional-skills\upgrade-wagtail\SKILL.md`(7.3 기준) · 로컬 스킬 `code-review` · `requesting-code-review` · `review-diff` |

## 5. 확인하지 못한 것 (추측으로 남김)
- 중간 판(3.0 · 4.0 · 5.2 · 6.0 · 7.0 · 8.0)의 배포일과 각 노트 내용 — 단계적으로 갈 때 그때 연다.
- Wagtail 릴리스 일정 위키(지원 기간), `wagtail-mcp` 실제 요건, Bootstrap 3→4 이관 문서, `coverage.py`.
- `wagtailfontawesome`의 Wagtail 8 동작, `django-dotenv`의 Python 3.12 동작 — 설치해서 테스트해야 안다.
- 이 PC에 Node.js가 있는지(MCP 설치 전제).

## 6. 사용자가 판단할 것
1. §1의 **결정 3개**(한 번에 vs 단계적 · Django 6.0 vs 6.1 · `wagtailfontawesome`은 나중).
2. 각 단계의 참조 목록(§2)에서 **빼거나 더할 것**. 적용을 지시하면 `CLAUDE.md`에 「워크플로우 참조」 항목으로 URL을 매핑한다.
3. MCP: **Playwright MCP를 설치할지**(아니면 세션의 브라우저 도구로 대체할지). 그 외 MCP는 설치하지 않는 것을 추천한다.
4. 웹 허용 목록: 위 도메인(`docs.wagtail.org` · `docs.djangoproject.com` · `docs.python.org` · `pypi.org` 등)을 `settings`에 허용할지.
