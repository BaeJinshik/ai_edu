# 풀 문제 (problems) — 올리기를 막는 줄과 기능을 깨뜨릴 수 있는 줄만

`notes/gap.md`에서 고른 초안이다. 사용자가 읽고 고른다. 문제마다 **무엇이 막나 · 근거 · 완료 상태 · 확인 방법** 네 가지다.
순서는 의존 관계다: **PR-1 → PR-2 → PR-3 → (PR-4 ~ PR-8) → PR-9**, PR-10(테스트)은 처음부터 필요하다. 앞의 셋은 서로 얽혀 있어 따로 풀 수 없다(설치가 안 되면 import를 못 고치고, import를 못 고치면 서버가 안 켜지고, 서버가 안 켜지면 데이터 전환을 못 본다).

**한 번에 올리되 막히면 사용자에게 문의한다**(`notes/decisions.md`). 아래 PR-1~PR-3 중 어디서 막히는지가 판을 나눌지 정하는 신호다.

확인 방법의 `check.py target`은 `py -3.12 harness\check.py target`이다. 「기능 중심 테스트」는 4부에서 `notes/keep.md`로 만든다(아직 없음).

## PR-1 판 짝 설치 — Python 3.12 · Django 6.0 · Wagtail 8.1
- **무엇이 막나:** 요구 파일의 상한이 새 판을 배제하고, 원본 Python 3.10은 Wagtail 8.1(≥3.11) · Django 6.0(≥3.12)을 못 쓴다.
- **근거:** `requirements/base.txt:1,3,4,5`(Django `<4.1` · wagtail `<2.17` · wagtailfontawesome `<1.2` · django-debug-toolbar `<4`), gap P1~P5 · P7 · P8, 풀이 시험(성공, 42개).
- **완료 상태:** `.venv312`에 Python 3.12 · Django 6.0.x · Wagtail 8.1 · Pillow 13이 깔려 있고 `pip check`에 충돌이 없다. 원본 `.venv`는 `lock-2022.txt`와 같다.
- **확인 방법:** `check.py target`의 「Python 3.12」 「Wagtail 8.1」 「Django 6」 줄이 통과, `py -3.12 ..\setup\kituv.py pip check -p .venv312`가 깨끗, `check.py`의 「원본 .venv = lock-2022.txt」 통과.
- **사용자 결정:** 새 요구 파일은 어디에 둘지(기존 `requirements/base.txt`를 고칠지 새 파일). 설치 명령은 매번 묻는다.

## PR-2 제거된 Wagtail 모듈 · API 이전 — 서버가 켜지도록
- **무엇이 막나:** `wagtail.core.*`(5.0 제거) · `edit_handlers`와 `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`(5.0 제거) · `wagtail.contrib.modeladmin`(6.0 제거) · `wagtail.search.models.Query`(6.0 제거). 마이그레이션 8개도 `wagtail.core.blocks/fields`를 import한다.
- **근거:** gap C1(`urls.py:9`, `base/models.py:16-17` 외 9개 파일), C2(모델 4개 파일 전체), C4(`settings/base.py:57`, `base/wagtail_hooks.py:1-72`), C5(`search/views.py:6,38-41`), D5.
- **완료 상태:** `manage.py check`가 오류 없이 끝나고, 서버가 켜져 `/` 응답이 200이다. `makemigrations --check --dry-run`이 새 마이그레이션을 요구하지 않거나, 요구하는 변경이 PR-3의 StreamField 전환뿐이다. 코드에 `wagtail.core` · `edit_handlers` import가 남지 않았다.
- **확인 방법:** `.venv312`로 `manage.py check` · `manage.py makemigrations --check --dry-run` · 서버 기동 후 `/` 응답, 코드 검색(`wagtail.core` · `edit_handlers` 0건).
- **사용자 결정:** `modeladmin`(gap §7-1) — 외부 패키지 `wagtail-modeladmin` vs 관리 메뉴 등록 제거. `/admin/`은 범위 밖이다.

## PR-3 StreamField 7개 JSON 전환과 데이터 보존
- **무엇이 막나:** `StreamField(use_json_field=…)` 없이 텍스트로 저장된 본문이 5.0부터 미지원, 6.0에서 인자 제거. 기존 DB의 본문을 새 판이 읽도록 전환해야 한다.
- **근거:** gap C3(`base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`), D1, D4. 전환 방법은 공식 노트에 명령이 없다 — 실제로 돌려 봐야 안다(추측).
- **완료 상태:** 올린 DB에서 페이지 31 · 이미지 37이 그대로고(루트 포함 / API 30), 홈 · About · 블로그 글 · 빵 · 매장 · 갤러리의 본문이 원본과 같은 글자로 렌더링된다. 본문 데이터의 손실이 없다. 백업(`..\bakerydemodb.before`)이 있고 복원해 볼 수 있다.
- **확인 방법:** 올리기 전후의 페이지 · 이미지 수 비교(`check_setup.py`와 같은 질의), 기능 중심 테스트의 본문 렌더링 줄(홈 · About · 블로그 · 빵 · 매장), 사람이 브라우저로 원본 서버와 새 서버의 같은 주소를 나란히 비교.
- **주의:** 실제 DB는 테스트가 통과하고 백업한 뒤 사용자 승인에만 올린다(`CLAUDE.md` §3). 픽스처 `base/fixtures/bakerydemo.json`이 새 판에서 로드되는지도 같은 문제다(D4).

## PR-4 모든 화면의 `<head>` · 메뉴 — `self` 변수와 `wagtailfontawesome`
- **무엇이 막나/깨지나:** `{% load wagtailfontawesome %}`가 맞지 않으면 모든 화면이 `TemplateSyntaxError`. 또 제목 · 메타 설명 · body 클래스 · 메뉴 active · 경로 표시가 `self` 템플릿 변수에 의존한다(공식 노트에서 제거 · 폐지는 못 찾음 — 추측).
- **근거:** gap P4, T1(`base.html:7,12`, `includes/head.html:16-23`, `includes/header.html:27`, `base/gallery_page.html:5`, `blog/blog_page.html:6`, `navigation_tags.py:81`), T2(`includes/head.html:30-31`), F3.
- **완료 상태:** `/` · `/blog/` · `/breads/` · `/locations/` · `/gallery/` · `/about/` · `/contact-us/`가 모두 200이고, `<title>`이 원본과 같으며(예: 홈은 "Welcome to the Wagtail Bakery!" 계열 제목), 위 메뉴 6개가 같은 순서로 보이고 현재 페이지 항목이 active이며 하위 화면에 경로(breadcrumbs)가 나온다. 푸터 아이콘이 보인다.
- **확인 방법:** 기능 중심 테스트(메뉴 · 제목 · active · 경로), 사람이 브라우저로 푸터 아이콘 확인.
- **사용자 결정:** `wagtailfontawesome`이 설치 · 기동에서 실패하면 교체 · 제거 · 직접 유지(gap §7-3).

## PR-5 검색과 색인
- **무엇이 깨지나:** 검색 결과의 개수 · 집합, 검색어 기록, 검색 색인(올린 뒤 재생성 필요).
- **근거:** gap C5 · C6 · C7(`search/views.py:26-36`), D2 · D3.
- **완료 상태:** `?q=bread` 6건 · `yeast` 1건 · `Reykjavik` 1건 · `zzzzzz`는 「No results found」 · 빈 검색어는 「You didn’t search for anything!」, `&page=99`는 마지막 쪽, 결과 라벨(Blog post: / Location: / Bread)이 같다. 순서는 기대값으로 못 박지 않고 집합 + 개수로 비교한다(판마다 점수 · 순서가 다를 수 있음).
- **확인 방법:** 기능 중심 테스트(검색), `update_index` 실행 후 같은 검색을 다시, 사람이 브라우저로 검색.

## PR-6 문의 폼
- **무엇이 깨지나:** 폼 필드 · 필수 검증 · 감사 화면 · 저장(문의 데이터가 JSONField로 바뀜).
- **근거:** gap C9(`base/models.py:18,330-367`, `base/migrations/0005_formfield_clean_name.py`), T6.
- **완료 상태:** `/contact-us/`에 Subject · Your Name · Your Email · Purpose(Comment/Question/Feedback) · Body 5개 필수 항목이 보이고, 모두 비우면 「This field is required.」, 모두 채우면 「Thanks! We've received your message and will get back to you shortly.」가 뜬다. 이메일 형식 오류의 동작은 원본과 같게 맞춘다(원본 동작은 아직 확인 못함).
- **확인 방법:** 기능 중심 테스트(문의), 이메일 오류 동작은 원본 서버에서 먼저 확인.

## PR-7 외부 연동 API와 사이트맵
- **무엇이 깨지나:** 응답의 항목 이름과 값, 오류 응답, 사이트맵 주소 수.
- **근거:** gap C11(`bakerydemo/api.py:1-15`), C12(`urls.py:8,22`). 8.1 노트: v2 API 폐지 예고(아직 사용 가능).
- **완료 상태:** `keep.md` A-7의 API 줄이 같다 — 항목 키(`id` · `meta{type, detail_url, html_url, slug, first_published_at, locale}` · `title`), `total_count` 30, `limit` 21 이상은 400 `limit cannot be higher than 20`, `fields=origin`은 400 `unknown fields: origin`, 없는 id는 404, 이미지 37 · 문서 0, 사이트맵 30개. `html_url` 호스트 값이 환경에 묶임에 주의.
- **확인 방법:** 원본 응답을 저장해 두고(기대값) 새 판의 같은 호출과 비교하는 기능 중심 테스트.

## PR-8 블로그 태그 (taggit)
- **무엇이 깨지나:** `ClusterTaggableManager` · `TaggedItemBase`가 django-taggit 6.1과 호환되는지.
- **근거:** gap C10(`blog/models.py:7,10,42-48,74`).
- **완료 상태:** 태그 단추 8개(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast), `baking` 태그는 1개 글, 글 상세의 태그 버튼, 없는 태그 주소는 302 `/blog/`, 슬래시 없는 태그 주소는 301.
- **확인 방법:** 기능 중심 테스트(블로그 태그).

## PR-9 지원이 끝난 프런트 교체 (jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond)
- **무엇이 문제인가:** 고친 판이 더 나오지 않는 JS에 ☰ 메뉴 · 드롭다운이 기댄다. 정적 파일이라 판 올리기 자체를 막지는 않는다(문제 정의상 풀 대상).
- **근거:** gap F1 · F2 · F4(`base.html:42-43`, `includes/header.html:8,23`, `tags/top_menu.html:7`, `includes/head.html:43-47`).
- **완료 상태:** 사용자가 정한 범위대로 교체되고, ☰ 단추를 누르면 메뉴가 열리고 닫히며 드롭다운이 열리고, 화면이 원본과 같다.
- **확인 방법:** 사람이 브라우저로 원본과 새 서버를 비교(서버 테스트로는 열림 동작을 검증 못 함). 브라우저 도구로 확인할 수 있으면 그것을 쓴다.
- **사용자 결정(필수):** ① jQuery만 3.x로 올리고 Bootstrap 3 유지 ② Bootstrap 5로 이관. 「화면이 원본과 같다」에는 ①이 안전하다.

## PR-10 테스트 0개
- **무엇이 문제인가:** 올리다 깨져도 알려 줄 것이 없다.
- **근거:** gap D6(`find`로 테스트 파일 0개).
- **완료 상태:** `keep.md`의 줄마다 기능 중심 테스트가 있고, 원본(`.venv`)에서 모두 통과하며, 일부러 버그를 넣으면 실패한다. 기대값은 원본이 낸 출력. 베이스라인 태그가 달려 있다.
- **확인 방법:** `check.py`의 「기대값 불변」 「테스트 · 검사 도구 불변」 줄이 「통과」로 바뀐다. 뮤테이션 확인 결과.
- **선행 조건:** 위 PR-1~PR-9는 이 테스트를 **먼저** 만든 뒤에 시작한다.

## 올리지 않은 줄 (gap에서 뺀 것과 이유)
| gap 줄 | 뺀 이유 |
|---|---|
| P6 `django-dotenv` | 의존성 없음 · 풀이 성공. PR-1에서 설치 때 함께 확인 |
| P9 운영 검색 백엔드(`production.py:54`) | 운영 설정은 이 챌린지 범위(개발 설정으로 도는 유저 화면 · API) 밖 |
| C8 `RoutablePageMixin` · `get_context` 시그니처 | 폐지 언급 없음. PR-8 · PR-5 테스트가 간접 확인 |
| C13 `USE_L10N` · C15 `unicode_literals` | 새 판에서 무해(설정 무시 · Python 3에서 무효). 정리는 선택 |
| C14 `DEFAULT_AUTO_FIELD` | 명시돼 있어 영향 없음 |
| C16 디버그 툴바 | PR-1의 판 선택(8.0.0)과 PR-2의 기동 확인에 포함 |
| T3 `{% image %}` · T4 userbar · T5 블록 렌더링 · T6 | 별도 문제가 아니라 PR-3 · PR-4 테스트(본문 렌더링 · 화면 열림)에 포함 |
| F3 FontAwesome 4 아이콘 | PR-4에 포함 |

## 사용자가 판단할 것
1. PR-1 ~ PR-10 중 **빼거나 더할 것**과 순서.
2. 결정 세 가지: **modeladmin**(PR-2), **프런트 교체 범위**(PR-9), **wagtailfontawesome**(PR-4, 막혔을 때).
3. 모두 정해지면 다음은 교안 3부(하네스는 이미 만든 상태)의 마무리와 4부(기능 고정 → 올리기)이고, Notion 워크플로우의 3번 `FEATURE_CHECKLIST.md`(기능 ID 부여 · 데이터)부터 이어 간다.
