# FEATURE_CHECKLIST — 기능 중심 체크리스트 (테스트로 확장할 기준)

**결론:** 유저 화면과 외부 연동 API에서 **기능 60개**(9개 도메인)를 식별했다. 기능마다 ID · 입력 · 기대 결과 · 데이터 구조 · 경계값을 정했다. 기대값은 원본(태그 `legacy-start` + `.venv`)이 실제로 낸 출력이다. 원본의 이상한 동작 **22건**은 🐞로 표시해 그대로 지킨다(22번은 새 판이 고쳐서 재현하지 않음). 처음 ❓였던 14건 중 11건은 원본 서버 · DB 복사본으로 확인해 ✔로 바꿨고(§5), **아직 확인하지 못한 것은 3건**이다(브라우저 확인 · 새 데이터 필요). 이 단계에서는 테스트 데이터 · 테스트 코드 · 소스를 만들거나 바꾸지 않았다.

- 출발점: `notes/keep.md`(화면 확인) · `notes/gap.md` · `notes/problems.md`. 규칙: `CLAUDE.md` §5(ID) · §6(테스트 표준) · §7(매핑).
- 상태 표기: **✔** 원본 서버 응답 · 실제 DB로 확인 / **◇** 코드로만 확인(응답으로 못 봄) / **☐** 브라우저에서 사람이 확인 / **🐞** 원본의 이상한 동작(지킨다) / **❓** 확인 못함(추측 + 확인 방법)
- 케이스 번호(`c1`…)는 이 문서 안의 임시 이름이다. 공식 테스트 ID(`T-…`)는 5단계 테스트 구축에서 부여한다.

## 1. 식별 방법과 분류

식별 근거: ① 라우팅(`bakerydemo/urls.py`) ② 페이지 모델 10개(`base`/`blog`/`breads`/`locations` models) ③ 템플릿 36개 · 템플릿 태그 ④ `search/views.py` ⑤ `api.py` ⑥ 실제 DB 조회 ⑦ 원본 서버 응답.

| 화면 · 진입 | 사용자 역할 | 도메인 | 기능 ID |
|---|---|---|---|
| 모든 화면의 머리 · 푸터 · 경로 | 방문자 | MENU · COMMON | F-MENU-001~007, F-COMMON-006·008 |
| `/` 홈 | 방문자 | COMMON | F-COMMON-001~003 |
| `/blog/` · `/blog/tags/…` · 글 상세 | 방문자 | BLOG | F-BLOG-001~007 |
| `/breads/` · 빵 상세 | 방문자 | BREAD | F-BREAD-001~004 |
| `/locations/` · 매장 상세 | 방문자 | LOCATION | F-LOCATION-001~005 |
| `/search/?q=` · 머리의 검색 폼 | 방문자 | SEARCH | F-SEARCH-001~006 |
| `/contact-us/` (GET · POST) | 방문자 | CONTACT | F-CONTACT-001~005 |
| `/gallery/` · `/about/` | 방문자 | COMMON | F-COMMON-004~005 |
| 본문 블록 · 슬래시 이동 · 404 · 사이트맵 | 방문자 · 크롤러 | COMMON | F-COMMON-007·009~012 |
| `/api/v2/…` | 외부 시스템 | API | F-API-001~008 |
| DB 데이터 · 사이트 설정 | 시스템 | DATA | F-DATA-001~006 |

**범위 밖으로 둔 것(이유):** `/admin/` · `/django-admin/`(범위 밖) · Wagtail 사용자바(로그인한 편집자만) · `/documents/`(문서 0개) · `/__debug__/`(개발 전용) · 다국어 로케일 de/ar(데이터가 en뿐이고 `/de/` · `/ar/` · `/en/` · `/de/breads/`는 404 ✔) · `templates/tags/sidebar_menu.html`(어느 템플릿도 쓰지 않는 죽은 템플릿).

## 2. 공통 데이터 구축 흐름

**흐름:** ① 초기 상태(사이트 · 루트 · 홈) → ② 사전 데이터(인덱스 · 스니펫 · 이미지 컬렉션) → ③ 입력 데이터(기능별 페이지) → ④ 기대 결과.

| 세트 | 내용 | 용도 |
|---|---|---|
| **S0 원본 예제 데이터** | 픽스처 `base/fixtures/bakerydemo.json`(`load_initial_data`) = 페이지 31(루트 포함) · 이미지 37 · 스니펫(People 4 · FooterText 1 · Country 25 · BreadType 18 · BreadIngredient 5) · 문의 제출 1 · 검색어 3(chocolate · london · circus) | 모든 ✔ 기대값의 출처. 읽기 전용 회귀 |
| **S1 최소 사이트** | Site(기본) · 루트 · HomePage + 인덱스 6개(빵 · 매장 · 블로그 · 갤러리 · 문의 · About) 전부 `show_in_menus=True` | 구성이 필요한 기능의 바탕 |

**공통 Factory(재사용):** `make_site_tree()` · `make_person()` · `make_blog_post(tags, authors, date, body, live)` · `make_bread(origin, type, ingredients, published_at)` · `make_location(address, lat_long, hours)` · `make_form_page(fields)` · `make_image(collection)` · `make_collection()`. 공통 Fixture: 테스트 DB 준비(S0 또는 S1) · 메일 백엔드(outbox) · **현재 시각 고정**(LOCATION-004 · 정렬 동률).
**의존 관계:** Site ← Home ← 인덱스 ← 말단 페이지 / Person ← 작성자 연결 ← 글 / Country · BreadType · BreadIngredient ← 빵 / Collection ← Image ← 갤러리 / FormPage ← FormField ← 제출 / 검색어 ← 검색.
**제약:** 기대값에 이미지 URL · HTML 세부 · 점수 순서를 쓰지 않는다(`CLAUDE.md` §6.2). 시각 의존 값은 시각을 고정한다.

## 3. 기능 명세와 데이터 · 커버리지

각 도메인마다 (A) 기능 명세 표 (B) 데이터 · 커버리지 표다. (B)의 「유형」: 정상 · 경계 · 직전 · 직후 · 비정상 · 누락 · 상태(권한 · 데이터 상태).

### MENU — 메뉴 · 내비게이션
**(A)**
| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 상태 |
|---|---|---|---|---|---|---|
| F-MENU-001 | 위 메뉴 구성 | 모든 주요 화면으로 간다 | 홈의 자식 중 live · `show_in_menus` | 아무 화면을 연다 | 항목이 페이지 트리 순서로: Breads · Locations · Blog · Gallery · Contact Us · About. 비공개 · 메뉴 제외 페이지는 없음(`navigation_tags.py:43`) | ✔ |
| F-MENU-002 | 메뉴 링크 | 항목을 눌러 이동 | 위와 같음 | 항목을 누른다 | `/breads/` · `/locations/` · `/blog/` · `/gallery/` · `/contact-us/` · `/about/`가 200 | ✔ |
| F-MENU-003 | 현재 항목 강조 | 지금 위치 표시 | 현재 페이지 있음 | 하위 화면을 연다 | `url_path`가 항목의 `url_path`로 시작하면 그 항목에 `active`. 홈에서는 없음. `/breads/anadama-bread/` → breads, `/about/` → about, `/locations/akranes/` → locations가 active. **🐞 태그 필터 화면에서는 강조가 빠짐** | ✔ |
| F-MENU-004 | 하위 메뉴 | 하위 페이지 안내 | 메뉴 항목에 live · in_menu 자식 | 화면을 연다 | 해당 항목에 `has-submenu` + 드롭다운 목록. 자식이 없으면 일반 링크 | ✔ (DB 복사본에서 빵 Anadama의 `show_in_menus`를 켜 확인: `<li class="presentation breads has-submenu">` + 드롭다운 자식 링크 1개) |
| F-MENU-005 | ☰ 열림 · 닫힘 | 좁은 화면에서 메뉴 | 창 폭 좁음 | ☰ 누름 | 메뉴가 열리고 다시 누르면 닫힘. 드롭다운 열림 | ☐ (jQuery 1.12.4 · bootstrap.js, `header.html:8,23`) |
| F-MENU-006 | 로고 링크 | 홈으로 | — | 「The Wagtail Bakery」 누름 | `/`로 이동(`header.html:7`) | ◇ |
| F-MENU-007 | 경로 표시(breadcrumbs) | 위치 안내 | 페이지 `depth` | 홈 · 하위 화면을 연다 | 홈(`depth<=2`)에서는 없음. 그 밖에는 홈 아이콘 링크 + 조상 링크 + 현재(active). `/breads/anadama-bread/` → 「Home Breads Anadama」, `/about/` → 「Home About」, `/locations/akranes/` → 「Home Locations Akranes」, 홈 · 태그 필터 화면(🐞)은 없음 | ✔ |

**(B)**
| ID | 데이터(종류 · 구조 · 제약) | 케이스: 입력 → 기대 | 선정 근거 |
|---|---|---|---|
| 001 | S0 또는 S1. 항목 페이지 `show_in_menus`, `live`, 트리 순서 | 정상: S0 → 6개 이 순서 / 상태: 항목 1개 `live=False` → 목록에서 빠짐 / 상태: `show_in_menus=False` → 빠짐 / 누락: 홈에 자식 0개 → 항목 0개(빈 `ul`) / 경계: 항목 1개 | 노출 조건이 `live`와 `in_menu` 둘이라 각각 반례 필요 |
| 002 | 메뉴 항목 6개 | 정상: 항목마다 `href` = 페이지 URL, GET 200 (6행 Parameterized) | 링크 6개가 같은 구조 |
| 003 | 페이지 트리 깊이 2~4 | 정상: `/breads/anadama-bread/` → Breads만 active / 정상: `/about/` → About만 / 경계: 홈 → active 0개 / 직후: `/breads-extra/`(경로가 `/breads/` 접두사를 공유) → 접두사 비교라 Breads가 active가 될 수 있음 ❓ | `url_path.startswith`의 접두사 경계 |
| 004 | 메뉴 항목 + 자식 페이지 N개 | 정상: 자식 2개 → `has-submenu` + 2개 링크 / 경계: 자식 1개 · 0개 / 상태: 자식이 live가 아님 → 드롭다운 없음 | S0에 사례가 없어 **새 데이터가 필요** |
| 007 | 깊이 2(홈) · 3 · 4 페이지 | 경계: 홈(깊이 2) → 없음 / 직후: Breads(깊이 3) → Home + Breads(active) / 정상: Anadama(깊이 4) → Home › Breads › Anadama | 숨김 조건이 `depth <= 2` |

### BLOG — 블로그
**(A)**
| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 상태 |
|---|---|---|---|---|---|---|
| F-BLOG-001 | 글 목록 | 최신 글부터 본다 | 블로그 인덱스 + live 글 | `/blog/` | 글이 `date_published` 내림차순. 항목마다 이미지 · 제목 · 소개(15단어까지) · 「게시일 by 작성자, …」 (`blog/models.py:172-174`) | ✔ |
| F-BLOG-002 | 태그 단추 | 태그로 거른다 | 글에 태그 | `/blog/` | live 글에 붙은 태그의 정렬된 중복 제거 목록(글이 없는 태그는 안 나옴). 각 단추의 링크 `/blog/tags/<slug>` (`get_child_tags`) | ✔ |
| F-BLOG-003 | 태그 필터 | 한 태그의 글만 본다 | 태그에 글 | `/blog/tags/<slug>/` | 「Viewing all blog posts by <태그>」 + 그 태그의 글만 | ✔ |
| F-BLOG-004 | 없는 태그 · 빈 태그 처리 | 길을 잃지 않게 | — | `/blog/tags/`, `/blog/tags/없는태그/`, 글 없는 태그 | 없는 태그(또는 slug 없음) → 302 `/blog/`. 없는 태그는 안내 메시지 「There are no blog posts tagged with "…"」. 글 없는 태그는 필터 화면 + 「Oh, snap…」 문구 | ✔ (`/blog/tags/bike/` → 200 + 「Viewing all blog posts by bike」 + 「Oh, snap…」. 안내 메시지는 이동 직후 `/blog/`에 한 번만 보이고 다음 요청에서는 사라짐) |
| F-BLOG-005 | 슬래시 없는 태그 주소 | 링크 호환 | — | `/blog/tags/baking` | 301 → `/blog/tags/baking/` | ✔ |
| F-BLOG-006 | 글 상세 | 글을 읽는다 | live 글 | `/blog/<slug>/` | 제목 · 소개 · 작성자(이름 · 사진) · 게시일 · 본문 블록 · 「Tagged with:」 태그 버튼(링크 `/blog/tags/<slug>`) | ✔ 일부 |
| F-BLOG-007 | 글 없는 인덱스 문구 | 빈 상태 안내 | 글 0개 | `/blog/` | 「Oh, snap. Looks like we were too busy baking to write any blog posts. Sorry.」 | ◇ |

**(B)**
| ID | 데이터 | 케이스: 입력 → 기대 | 선정 근거 |
|---|---|---|---|
| 001 | S0 글 6개: icelandic-baking(2019-03-21) · desserts-benefits(02-24) · bread-circuses(02-14) · joy-baking-soda(02-08) · sliced-bread(02-02) · wild-yeast(01-12) | 정상: S0 → 위 순서 / 경계: `date_published`가 같은 글 2개 → 순서 미정 🐞 ❓ / 누락: `date_published` 없음 → 날짜 · 「by」 생략(작성자만) / 누락: 작성자 없음 / 정상: 작성자 2명 → "Lightnin' Hopkins, Roberta Johnson"(joy-baking-soda) 순서 유지 | 정렬 키가 날짜 하나. 작성자 · 날짜가 선택 필드 |
| 002 | 태그 13개 중 글에 붙은 8개: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast. 붙은 글이 없는 5개: bike · economics · europe · pie · pineapple | 정상: S0 → 8개 정렬 / 상태: 글이 없는 태그는 나오지 않음 / 경계: 글 0개 → 목록 영역 없음 | 판정이 「live 글의 태그」 |
| 003 | 태그별 글 수: yeast 3 · fermentation 2 · grain 2 · baking · dessert · fire · sandwich · soda 각 1 | Parameterized(8행): 태그 → 안내 문구 + 글 집합 / 🐞 이 화면의 글 순서는 정렬 없음 → 기대값은 **집합**으로 | 태그마다 같은 흐름. 순서는 원본이 보장하지 않음 |
| 004 | 태그 `bike`(글 없음) · 없는 slug · slug 없음 | 비정상: `/blog/tags/nosuchtag/` → 302 `/blog/` + 메시지 / 누락: `/blog/tags/` → 302 `/blog/`(메시지 없음) / 상태: `/blog/tags/bike/` → 200, 글 0개 문구 ◇ | 분기가 3갈래(`blog/models.py:183-198`) |
| 006 | 글 `wild-yeast`: 작성자 Roberta Johnson, 태그 yeast · fermentation, 본문 paragraph · image | 정상: S0 / 누락: 태그 없음 → 「Tagged with」 영역 없음 / 누락: 소개 없음 → 소개 단락 없음 | 선택 요소별 분기 |

### BREAD — 빵
**(A)**
| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 상태 |
|---|---|---|---|---|---|---|
| F-BREAD-001 | 빵 목록 | 빵을 둘러본다 | 빵 인덱스 + live 빵 | `/breads/` | `first_published_at` 내림차순(`breads/models.py:182-184`). S0의 11개는 모두 같은 날(2019-02-10)이지만 시각이 밀리초 단위로 달라 순서가 확정적이다(동률은 합성 데이터에서만 생김). 관찰된 순서: Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama | ✔ |
| F-BREAD-002 | 목록 항목 내용 | 원산지 · 종류 | 빵에 `origin` · `bread_type` | `/breads/` | 항목마다 이미지 · 이름 · 「Origin …」 · 「Type …」. 값이 없으면 그 줄이 빠짐. 원산지에 줄바꿈이 있으면 한 줄로 이어 보임(Bhakri → 「India Pakistan」) | ✔ |
| F-BREAD-003 | 쪽 나누기 | 12개씩 | 빵 N개 | `/breads/?page=…` | 한 쪽 12개. 숫자가 아니면 1쪽, 범위를 넘으면 마지막 쪽(`breads/models.py:195-204`). 현재 11개라 1쪽 | ✔ |
| F-BREAD-004 | 빵 상세 | 빵 정보 | live 빵 | `/breads/<slug>/` | 제목 · 소개 · 본문 · 이미지 · Origin · Type · Ingredients 목록(재료가 있을 때만) | ✔ 일부(재료 목록 ◇) |

**(B)**
| ID | 데이터 | 케이스 | 선정 근거 |
|---|---|---|---|
| 001 | S0 빵 11개(전부 `ingredients` 비어 있음) | 정상: S0 → 위 순서 / 경계: `first_published_at`이 같은 빵 → 동률 순서 미정 🐞 ❓ / 정상: 시각이 다른 빵 → 최신 먼저 | S0는 동률이라 정렬 검증이 안 됨 → 시각이 다른 새 데이터 필요 |
| 002 | 빵 + Country(25) + BreadType(18) | 정상: Bolani → Afghanistan / Flatbread / 누락: 원산지 없음 → Origin 줄 없음 / 누락: 종류 없음 / 정상: Bhakri · Appam처럼 원산지 이름에 줄바꿈 → 한 줄 표시(「India Pakistan」 · 「India (Kerala) Sri Lanka」). Bagel은 줄바꿈이 아니라 실제 `/`(「Polish/Ashkenazi Jewish」) | S0에 줄바꿈 사례 2개(Bhakri · Appam) |
| 003 | 빵 11 · 12 · 13개를 만들 수 있는 Factory | 직전: 11개 → 1쪽 / 경계: 12개 → 1쪽 / 직후: 13개 → 2쪽, 2쪽에 1개 / 비정상: `?page=abc` → 1쪽 / 비정상: `?page=99` → 마지막 쪽 / 🐞: 쪽 번호 링크가 `?page=&page=N` 꼴, 단추는 쪽 수가 아니라 항목 수가 1을 넘으면 나옴(`includes/pagination.html`, `breads_index_page.html:41`) | 한도 12의 양쪽 + 잘못된 쪽 값 |
| 004 | 재료가 있는 빵(S0 없음 → 새 데이터) | 정상: 재료 2개 → 「Ingredients」 + 2줄 / 누락: 재료 0개 → 항목 없음(S0 Anadama) | S0에 재료 사례가 없음 |

### LOCATION — 매장
**(A)**
| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 상태 |
|---|---|---|---|---|---|---|
| F-LOCATION-001 | 매장 목록 | 매장을 찾는다 | 매장 인덱스 + live 매장 | `/locations/` | 제목순: Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik. 항목마다 이미지 · 제목 · 주소 · 「Map」 링크 `https://google.com/maps/?q=<lat_long>` | ✔ |
| F-LOCATION-002 | 매장 상세 정보 | 주소 · 소개 | live 매장 | `/locations/<slug>/` | 제목 · 소개 · 주소(줄바꿈 처리) · 본문 · 지도 영역 | ✔ 일부 |
| F-LOCATION-003 | 영업시간 표 | 요일별 시간 | 시간 행 | 상세를 연다 | 요일 순서대로 「MON 9 a.m. - 6 p.m.」 형식. 휴무 행은 「Closed」. 행이 없으면 「Opening hours」 영역이 없음 | ✔ |
| F-LOCATION-004 | 영업 상태 문구 | 지금 열었는지 | 서버의 현재 시각 · 요일 | 상세를 연다 | 열었으면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」 (`locations/models.py:185-197`) | ✔ 일부 🐞 |
| F-LOCATION-005 | 지도 좌표 | 지도 표시 | `lat_long` | 상세를 연다 | `lat_long`을 쉼표로 나눈 두 값이 지도 스크립트에 전달 | ◇ ☐ |

**(B)**
| ID | 데이터 | 케이스 | 선정 근거 |
|---|---|---|---|
| 001 | S0 매장 6곳(제목-slug: Hof-new-york · Vik-london · Selfoss-wellington) | 정상: S0 → 제목순 6개 / 🐞 제목과 slug가 다름: 링크는 slug 기준 / 상태: live가 아닌 매장은 목록에서 빠짐 | slug는 데이터가 정함 |
| 003 | 시간 행: Akranes MON 09:00-18:00 · TUES 09:00-20:00 · WED 06:00-18:00 · THUR 09:00-22:00 · FRI 09:00-18:00 · SAT 09:00-13:00 · SUN 휴무(시간 `None`) | 정상: Akranes → 위 7줄 / 상태: 휴무 행 → 「Closed」 / 누락: 행 0개 → 영역 없음 / 정상: Vik FRI 휴무(요일이 가운데) | 휴무 요일이 매장마다 다름(Selfoss 화 · 일, Hof 토 · 일, Vik 금) |
| 004 | 시각을 고정할 수 있어야 함. Akranes MON 09:00-18:00 | 직전: MON 08:59:59 → closed / 경계: MON 09:00:00 → open(`__lte`, 포함) / 경계: MON 18:00:00 → open(`__gte`, 포함) / 직후: MON 18:00:00.000001 → closed / 상태: SUN(휴무) → closed / **🐞 TUES · THUR는 낮에도 항상 closed**: 코드가 `strftime('%a').upper()`(= `TUE` · `THU`)와 저장값(`TUES` · `THUR`)을 비교해 절대 일치하지 않음(`locations/models.py:188-195`, `choices.py`) / 🐞 서버 로컬 시각 사용(시간대 없음) | 양 끝이 포함이라 경계 4곳. 요일 버그는 `TUES`/`THUR` 행으로 재현 |
| 005 | `lat_long` `64.144018, -21.950953`(공백 있음) · `64.3214253,-22.0674947`(공백 없음) | 정상: 두 형식 모두 두 값으로 나뉨 / ❓ 공백이 있는 값이 지도 스크립트에서 어떻게 쓰이는지 | 입력 형식이 두 가지 |

### SEARCH — 검색
**(A)**
| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 상태 |
|---|---|---|---|---|---|---|
| F-SEARCH-001 | 머리의 검색 폼 | 어디서나 검색 | — | 입력창에 입력 후 제출 | `GET /search?q=<값>` → 301 `/search/?q=…` | ✔ |
| F-SEARCH-002 | 검색 결과 | 글 · 빵 · 매장 찾기 | live 페이지 | `/search/?q=bread` 등 | 블로그 · 빵 · 매장만 대상(About · 홈 등 제외, `search/views.py:26-36`). S0: `bread` 원본 6건 → **새 판 5건**(원본의 거짓 일치 Bagel 제외, 🐞22), `yeast` 1건, `Reykjavik` 1건 | ✔ |
| F-SEARCH-003 | 결과 항목 표시 | 종류 구분 | 결과 있음 | 결과를 본다 | 줄마다 「Blog post:」 / 「Location:」 / 「Bread」(🐞 콜론 없음) + 제목 링크 + 검색 설명(있을 때) | ✔ |
| F-SEARCH-004 | 안내 문구 | 빈 상태 | — | 결과 없음 · 검색어 없음 | `zzzzzz` → 「No results found」, `q` 비움 · 없음 → 「You didn’t search for anything!」. **🐞 공백만 있는 검색어(`?q=%20` · 탭 · `+`)는 500 오류**(`search/views.py:27`, Wagtail SQLite 검색 백엔드 안에서 발생) | ✔ |
| F-SEARCH-005 | 쪽 나누기 | 10개씩 | 결과 N건 | `&page=…` | 한 쪽 10건. 숫자가 아니면 1쪽, 범위를 넘으면 마지막 쪽 | ✔ 범위 / ❓ 10건 경계 |
| F-SEARCH-006 | 검색어 기록 | 검색 통계 | 비어 있지 않은 검색어 | 검색한다 | 검색어(앞뒤 공백 제거 · 소문자 정규화)가 한 행으로 기록되고 **오늘 날짜의 횟수가 요청마다 늘어남**(쪽 이동 요청 포함, `Query.get(q).add_hit()`) | ✔ (DB 복사본: `bread` · `BREAD` · ` bread ` → 한 행, `bread` 오늘 5회) |

**(B)**
| ID | 데이터 | 케이스 | 선정 근거 |
|---|---|---|---|
| 002 | S0 | 정상: `yeast` → Blog post: Tracking Wild Yeast 1건 / 정상: `Reykjavik` → Location: Reykjavik 1건 / 정상: `bread` → 6건 = 빵 Bagel · Black bread + 글 Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread / 정상: 대소문자 무시(`BREAD` · `YEAST` 같은 결과 ✔) / 정상: 앞뒤 공백(` bread `) 무시 ✔ / 경계: 부분 일치 없음(`bre` → 0건 ✔, `breads` → 4건: Arepa · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread ✔) / 정상: `Iceland` → 매장 6곳 + 글 1건(7건 ✔) / 정상: `Anadama` → Bread Anadama 1건 ✔ / 상태: live가 아닌 글을 비공개로 바꾸면 `yeast` → 0건 ✔ / 비정상: 공백만 → 500 🐞 / 🐞 결과 **순서**는 판 · 백엔드마다 다를 수 있어 **집합 + 개수**로 비교 | 일치 필드가 제목 · 본문 · 주소 |
| 004 | — | 정상: `zzzzzz` → No results / 누락: `?q=`(빈) → You didn’t search / 누락: `q` 파라미터 없음 → 같은 문구 ✔ / 경계: 공백만 `?q=%20` → **500** 🐞 ✔(탭 · `+` · 공백 2개도 같음) | 분기 3개 + 공백 경계 |
| 005 | 결과가 9 · 10 · 11건이 되는 데이터(새 데이터) | 직전: 9건 → 1쪽 / 경계: 10건 → 1쪽 / 직후: 11건 → 2쪽 / 비정상: `page=abc` → 1쪽 / `page=99` → 마지막 쪽(✔ S0 `bread&page=99` → 200) | 한도 10 |
| 006 | S0 검색어 3개(chocolate · london · circus) | 정상: 새 검색 `bread` → 검색어 행 +1(S0 3개 → 4개) / 정상: 같은 검색 반복 → 새 행이 아니라 오늘의 횟수만 증가 ✔ / 누락: 빈 검색어 → 기록 안 함 / 정상: 대소문자 · 앞뒤 공백이 다른 같은 검색어 → 같은 행 ✔ / 비정상: 공백만 → 500이라 기록 없음 ✔ | DB를 쓰는 기능이라 테스트 DB 필수 |

### CONTACT — 문의
**(A)**
| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 상태 |
|---|---|---|---|---|---|---|
| F-CONTACT-001 | 폼 표시 | 문의 작성 | FormPage + 필드 5개 | `/contact-us/` | 필드: Subject · Your Name · Your Email(기본값 you@example.com) · Purpose(Comment · Question · Feedback) · Body. 모두 필수(*) | ✔ |
| F-CONTACT-002 | 필수 항목 검증 | 빈 값 막기 | — | 항목을 비우고 제출 | 폼이 다시 나오고 저장 안 됨. **🐞 오류 문구(「This field is required.」)는 Subject를 비웠을 때만 화면에 나온다** — 템플릿이 `form.subject.errors`만 그린다(`form_page.html:29-35`). 나머지 4개 항목을 비우면 문구 없이 폼만 다시 나옴 | ✔ |
| F-CONTACT-003 | 형식 · 선택값 검증 | 잘못된 값 막기 | — | 잘못된 이메일 · 목록에 없는 Purpose | 폼이 다시 나오고 저장 안 됨. 오류 문구는 화면에 나오지 않음(위 🐞) | ✔ |
| F-CONTACT-004 | 정상 제출 | 문의를 보낸다 | 모두 채움 | 제출 | 감사 화면 「Thanks! We've received your message and will get back to you shortly.」 + 제출 1건 저장 + 메일 1통(받는 사람 us@example.com, 보내는 사람 you@example.com, 제목 「Contact message from Wagtail Demo site」, 본문 「Subject: … Your Name: … Your Email: … Purpose: … Body: …」 5줄) | ✔ |
| F-CONTACT-005 | CSRF | 위조 요청 차단 | — | 토큰 없이 POST | 403(「CSRF verification failed」) | ✔ |

**(B)**
| ID | 데이터 | 케이스 | 선정 근거 |
|---|---|---|---|
| 002 | 필드 5개 모두 필수 | Parameterized(5행): 한 항목만 비움 → 200 + 폼 다시 나옴 + 제출 수 그대로 / **Subject만 오류 문구(「This field is required.」)가 보이고 나머지 4항목은 문구 없음 🐞** ✔ / 누락: 5개 모두 비움 → 폼 다시 나옴 ✔ | 항목마다 같은 흐름이고 오류 표시 여부가 항목마다 다름 |
| 003 | 이메일 · 드롭다운 필드 | 비정상: `not-an-email` → 거부(✔ 저장 0 증가) / 비정상: Purpose=`Verification` → 거부(✔) / 정상: Purpose = Comment · Question · Feedback 3행 | 형식 검증 2종 |
| 004 | S0 제출 1건(2019-02-15 Scot Hacker, Feedback) | 정상: 5값 → 감사 화면 + 제출 2건 + 메일 1통 / 경계: 이메일 기본값을 그대로 둔 채 제출 → 허용 | 저장은 JSON(`form_data`)이라 키 5개 확인 |

### API — 외부 연동 API (`/api/v2/`)
**(A)**
| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 상태 |
|---|---|---|---|---|---|---|
| F-API-001 | 페이지 목록 | 페이지를 JSON으로 읽는다 | live 페이지 | `GET /api/v2/pages/` | `{"meta":{"total_count":30},"items":[…]}`, 항목은 `id` · `meta{type, detail_url, html_url, slug, first_published_at, locale}` · `title`. 기본 20개 | ✔ |
| F-API-002 | 페이징 | 나눠 읽기 | — | `?limit=` · `?offset=` | `limit=20&offset=20` → 나머지 10개. `limit=21` 이상 → 400 `{"message":"limit cannot be higher than 20"}`. `limit=0` → 200 + 빈 목록, `limit=-1` · `limit=abc` → 400 `{"message":"limit must be a positive integer"}`, `offset=abc` → 400 `{"message":"offset must be a positive integer"}`, `offset=30` 이상 → 200 + 빈 목록(`total_count` 30 유지) | ✔ |
| F-API-003 | 페이지 상세 | 한 페이지 | id | `/api/v2/pages/34/` | 키 `id, meta, title`; meta 키 `type, detail_url, html_url, slug, show_in_menus, seo_title, search_description, first_published_at, alias_of, parent, locale` | ✔ |
| F-API-004 | 조회 조건 | 거르기 · 정렬 | — | `?slug=` · `?search=` · `?order=` · `?type=` | `slug=anpan` → 1건(id 35), `search=bread` → 6건, `order=title&limit=3` → 첫 항목 About. 정의되지 않은 필드(`fields=origin`) → 400 `{"message":"unknown fields: origin"}`. 추가 확인: `type=breads.BreadPage` → 11건, `child_of=61` → 6건, `slug=nope` → 0건, `order=-title&limit=2` → 「Welcome to the Wagtail Bakery!」 · 「Vik」, `locale=en` → 30건, `locale=de` → 404 `{"message":"No Locale matches the given query."}`, `fields=title` → 기본 키와 같음. 목록의 기본 순서는 페이지 트리 순서 | ✔ |
| F-API-005 | 오류 응답 | 없는 리소스 | — | `/api/v2/pages/9999/` · `/api/v2/documents/1/` · `/api/v2/` | 404. 본문 `{"message":"No Page matches the given query."}` · `{"message":"No Document matches the given query."}`. `/api/v2/`(루트)는 JSON이 아닌 HTML 404 페이지 | ✔ |
| F-API-006 | 이미지 목록 · 상세 | 그림 데이터 | 이미지 37 | `/api/v2/images/` | 총 37개, 항목에 `download_url`(예: `/media/original_images/…`) 등 | ✔ 일부 |
| F-API-007 | 문서 목록 | 문서 데이터 | 문서 0 | `/api/v2/documents/` | `{"meta":{"total_count":0},"items":[]}` | ✔ |
| F-API-008 | 주소 값 | 응답 안의 URL | Site 설정 | 아무 응답 | `html_url` · `detail_url`이 `http://127.0.0.1:8000/…`(Site의 호스트 · 포트). 서버 포트와 무관 | ✔ 🐞 환경 의존 |

**(B)**
| ID | 데이터 | 케이스 | 선정 근거 |
|---|---|---|---|
| 001 | S0 페이지 30(API 노출) = 홈 1 · 빵 인덱스 1 + 빵 11 · 매장 인덱스 1 + 매장 6 · 블로그 인덱스 1 + 글 6 · 갤러리 1 · 문의 1 · About 1 | 정상: 총 30, 첫 쪽 20개 / 상태: 비공개 페이지는 안 나옴 / 정상: 키 집합이 정확히 위와 같음(여분 키 없음) | 완료 조건이 「항목 이름과 값이 그대로」 |
| 002 | 같음 | 직전: `limit=19` → 19 / 경계: `limit=20` → 20 / 직후: `limit=21` → 400 / 경계: `offset=29` → 1건(About) ✔ / 직후: `offset=30` · `31` → 0건 ✔ / 경계: `limit=0` → 0건 ✔ / 비정상: `limit=abc` · `limit=-1` → 400 ✔ | 한도 20의 양쪽 |
| 004 | S0 | 정상: `slug=anpan` 1건 · `slug=nope` 0건 ✔ / 정상: `type=breads.BreadPage` → 11건 ✔ / 비정상: 정의되지 않은 필드 → 400 ✔ / 정상: `order=-title` ✔ / 비정상: 없는 로케일 → 404 ✔ | 지원 조건이 여러 개 |
| 008 | Site `127.0.0.1:8000` | 상태: Site 호스트가 다르면 URL의 호스트가 따라 바뀜(테스트 환경에서는 Site를 고정하거나 호스트를 정규화해 비교) | 환경 의존 값 |

### DATA — 데이터 보존
**(A)**
| ID | 기능 | 기대 결과 | 상태 |
|---|---|---|---|
| F-DATA-001 | 페이지 구성 | 페이지 31(루트 포함, API 30). 종류별: HomePage 1 · BreadsIndexPage 1 · BreadPage 11 · LocationsIndexPage 1 · LocationPage 6 · BlogIndexPage 1 · BlogPage 6 · GalleryPage 1 · FormPage 1 · StandardPage 1 | ✔ |
| F-DATA-002 | 이미지 · 문서 | 이미지 37(컬렉션: Root 6 · Bakeries 11 · BreadPage Images 13 · Other 7), 문서 0 | ✔ |
| F-DATA-003 | 스니펫 | People 4(Roberta Johnson · Olivia Ava · Lightnin' Hopkins · Muddy Waters) · FooterText 1 · Country 25 · BreadType 18 · BreadIngredient 5 | ✔ |
| F-DATA-004 | 본문(StreamField) 보존 | 7개 필드(홈 · About · 갤러리 · 문의 · 블로그 · 빵 · 매장)의 본문이 같은 글자로 렌더링. S0의 블록 사용량: paragraph 24 · image 9 · quote 1 · heading(h3) 3 | ✔ 개수 / ☐ 렌더링 |
| F-DATA-005 | 사용자 · 기록 데이터 | 문의 제출 1건(2019-02-15) · 검색어 3개(chocolate · london · circus) | ✔ |
| F-DATA-006 | 사이트 설정 | Site: 호스트 `127.0.0.1` · 포트 8000 · 이름 「Wagtail Bakery」 · 기본 사이트 · 루트 = 홈 | ✔ |

**(B)** DATA는 입력 없는 상태 비교다. 케이스: 정상(올리기 전 = 올린 뒤) · 상태(올리기 직후 `update_index` 전후의 검색 결과). 경계는 숫자가 정확히 같아야 한다(31 · 30 · 37 · 0). 데이터: S0의 질의 결과를 `tests/expected/`(베이스라인 때 한 번 기록)에 저장. 선정 근거: 완료 조건 3(「페이지와 이미지의 수」 · API 응답 · DB 그대로).

### COMMON — 홈 · 공통 화면 · 사이트 전체
**(A)**
| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 상태 |
|---|---|---|---|---|---|---|
| F-COMMON-001 | 홈 히어로 · 프로모 | 첫인상 | 홈 페이지 | `/` | 제목 「Welcome to the Wagtail Bakery!」, 히어로 문구, 버튼 「Learn more about Wagtail」 → About, 프로모(제목 「Our most excellent bread」 + 문단). 링크 대상이 없으면 버튼 문구만 | ✔ |
| F-COMMON-002 | 홈 추천 섹션 | 대표 콘텐츠 | 추천 섹션 3개 | `/` | 섹션 1 「Breads」: 자식 처음 **4개**, 섹션 2 「Locations」: **3개**(소개 15단어), 섹션 3 「Blog」: **6개** (`home_page.html:48,82,100`). 자식은 live만 | ✔ |
| F-COMMON-003 | 홈 본문 | 추가 문단 | 본문 있음 | `/` | 본문이 있으면 문단 렌더링, 없으면 영역 자체가 없음 | ◇ |
| F-COMMON-004 | About | 소개 | 표준 페이지 | `/about/` | 제목 「About」 + 본문(「Welcome to the Wagtail Demo Site! …」). **소개(introduction) 칸은 화면에 나오지 않는다**(표준 페이지 템플릿이 그리지 않음) | ✔ |
| F-COMMON-005 | 갤러리 | 이미지 모음 | 컬렉션 선택 | `/gallery/` | 선택된 컬렉션(「Bakeries」)의 이미지 11개와 캡션(제목). 컬렉션이 없으면 비어 있음 | ✔ 개수 |
| F-COMMON-006 | 푸터 | 저작권 · 링크 | FooterText | 아무 화면 | 소셜 링크 3개(GitHub · Twitter · wagtail.org) + FooterText 내용(「Copyright The Wagtail Bakery, 2019…」). FooterText가 없으면 빈 문구 | ✔ 문구 / ☐ 아이콘 |
| F-COMMON-007 | 본문 블록 5종 | 본문 표현 | StreamField | 본문이 있는 화면 | 제목: 크기(h2~h4)에 맞는 태그, 크기 비어 있으면 **아무것도 안 나옴**(🐞 `heading_block.html`). 문단 · 이미지(figure + 「캡션 - 출처」) · 인용(`blockquote`: 본문 + 출처) · 영상 임베드 | ✔ 일부 |
| F-COMMON-008 | `<head>` · body 클래스 | 제목 · 설명 | 페이지 | 아무 화면 | `<title>` = 「Wagtail demo bakery 」+ (`seo_title` 또는 제목). 메타 설명 = `search_description`. `<body class="template-<모델 이름>">`. 검색 · 태그 필터 · 404 화면은 페이지 객체(`self`)가 없어 제목이 「Wagtail demo bakery」뿐이고 body 클래스가 `template-`(🐞, 검색 템플릿의 `block title`은 포함된 템플릿이라 적용 안 됨). 예: 홈 → 「Wagtail demo bakery Home」(`seo_title` 우선) · `template-home-page`, 글 상세 → 「Wagtail demo bakery Tracking Wild Yeast」 · `template-blog-page`, 문의 → `template-form-page`, 갤러리 → `template-gallery-page`, About → `template-standard-page`, 빵 인덱스 → `template-breads-index-page`, 매장 상세 → `template-location-page`. 메타 설명은 모든 화면에서 빈 값 | ✔ |
| F-COMMON-009 | 슬래시 이동 | 주소 호환 | — | `/about` · `/search` | 301 → 슬래시 있는 주소 | ✔ |
| F-COMMON-010 | 404 | 없는 주소 | — | `/no-such-page/` | 404. `DEBUG=True`이면 Django 디버그 화면, `DEBUG=False`이면 `404.html`: 일반 레이아웃(메뉴 · 푸터) 안에 「Page not found / Sorry, this page could not be found.」, `<title>` 「Wagtail demo bakery」. `DEBUG=False`에서는 `/test404/` · `/test500/`도 404 | ✔ DEBUG · 정식 404 (정식 500은 ❓) |
| F-COMMON-011 | 사이트맵 | 크롤러 | — | `/sitemap.xml` | `<loc>` 30개(live 페이지 전체) | ✔ |
| F-COMMON-012 | 개발용 서빙 | 정적 · 미디어 · 파비콘 | `DEBUG=True` | `/static/…` · `/media/…` · `/favicon.ico` | 파일 응답, 파비콘은 `img/bread-favicon.ico`로 리다이렉트 | ◇ |

**(B)**
| ID | 데이터 | 케이스 | 선정 근거 |
|---|---|---|---|
| 001 | 홈 `hero_cta_link` = About | 정상: S0 / 누락: 링크 없음 → 버튼이 아니라 문구만 / 누락: 프로모 이미지 · 제목 · 문단 모두 없음 → 프로모 영역 안 보임 | 조건 분기(`home_page.html:21-29,31-38`) |
| 002 | 추천 섹션 3개 → Breads(11) · Locations(6) · Blog(6) | 직전: 섹션 1 자식 3개 → 3개 / 경계: 4개 → 4개 / 직후: 5개 → **4개만**(섹션 1) / 경계: 섹션 2 → 3개, 섹션 3 → 6개 / 상태: 자식이 live가 아님 → 제외 / 누락: 섹션 미지정 → 섹션 영역 없음 | 한도가 섹션마다 다름(4 · 3 · 6) |
| 005 | 컬렉션 Bakeries(11) | 정상: 11개 / 누락: 컬렉션 없음 → 0개 / 경계: 이미지 1개 | 개수가 컬렉션에 종속 |
| 007 | 블록: heading h2 · h3 · h4 · 크기 비어 있음, paragraph, image(캡션 있음 · 없음), quote, embed | 정상: h3(S0에 3개) / 정상: h2 · h4 / **🐞 크기 없음 → 빈 출력** / 누락: 캡션 · 출처 없음 → 「 - 」만 나옴 / 정상: 인용(sliced-bread에 1개) / ❓ embed(S0에 사용 사례 없음 → 새 데이터) | S0에 h3만 있어 나머지는 새 데이터 필요 |
| 008 | 페이지 몇 개 | 정상: 홈 → 제목 / 정상: `seo_title` 있는 페이지 → `seo_title` 우선 / 누락: `search_description` 없음 → 빈 메타 / 🐞 검색 화면 제목 | 제목 규칙이 분기 |
| 009 | — | Parameterized: `/about` · `/search` · `/blog/tags/baking` → 301 + 대상 | 슬래시 규칙이 하나 |
| 011 | S0 30 live | 정상: `<loc>` 30개 / 상태: live가 아닌 페이지 → 빠짐 / ❓ 로케일 de · ar 페이지가 생기면(8.1 노트: 모든 로케일 포함) | 8.1에서 바뀌는 항목 |

## 4. 연계 동작 · 데이터 정합성 (테스트 TYPE=INT 후보)

| # | 시나리오 | 관련 기능 | 정합 조건 | 근거 |
|---|---|---|---|---|
| I-01 | 태그 단추와 태그 필터 | F-BLOG-002 · 003 · 006 | 단추에 보이는 태그마다 필터 화면에 최소 1개 글. 글 상세의 태그 링크 = 단추의 링크 | `blog/models.py:213-219`, 태그 5개(bike…)는 단추 없음 |
| I-02 | 메뉴와 페이지 상태 | F-MENU-001 · 002 · COMMON-011 | 비공개 처리 → 메뉴 · 목록 · 검색 · API · 사이트맵에서 모두 사라짐 | `.live()` 사용처 전반 |
| I-03 | 홈 추천 섹션과 인덱스 | F-COMMON-002 · BREAD-001 · LOCATION-001 · BLOG-001 | ✔ **섹션과 목록은 같은 순서가 아니다**: 홈 Breads 섹션 = Anadama · Anpan · Appam · Arepa(트리 순서), 빵 목록 = Bolani · Black bread · …(최신순) / 홈 Locations 섹션 = Hof · Reykjavik · Vik(트리 순서), 목록 = 제목순 / 홈 Blog 섹션 6개 = Tracking Wild Yeast · Bread and Circuses · The Great Icelandic Baking Show · …(트리 순서), 목록 = 날짜 내림차순. 홈의 섹션은 `children()`의 트리 순서를 쓴다 | `breads/models.py:189-190` vs `:182-184`, 응답 확인 |
| I-04 | 검색 · 기록 · 색인 | F-SEARCH-002 · 006 | 검색할 때마다 기록 +1. 페이지 게시 상태 변경 뒤 색인이 반영되어야 결과가 바뀜(`update_index`) | `load_initial_data.py`가 색인을 갱신 |
| I-05 | 문의 제출과 저장 · 메일 | F-CONTACT-004 · DATA-005 | 제출 1회 = 저장 +1 = 메일 1통 = 감사 화면 | `base/models.py:330-367` |
| I-06 | API · 사이트맵 · DB 수 | F-API-001 · COMMON-011 · DATA-001 | `total_count` 30 = `<loc>` 30 = live 페이지 수 | 실제 응답 |
| I-07 | 경로 표시와 페이지 트리 | F-MENU-007 · 003 | 경로의 조상 = 트리의 조상. 깊이 3 이하에서 active 항목 = 경로의 둘째 항목 | `navigation_tags.py:79-92` |
| I-08 | 갤러리와 이미지 API | F-COMMON-005 · API-006 · DATA-002 | 갤러리 이미지 11 ≤ API 이미지 37. 컬렉션별 합 = 37 | 실제 응답 |
| I-09 | 매장 영업 상태와 시각 | F-LOCATION-003 · 004 | 표의 시간과 상태 문구가 같은 시각 기준으로 일관(요일 버그로 TUES · THUR는 어긋남 🐞) | `locations/models.py` |

## 5. 확인되지 않은 동작 · 의심 버그

**🐞 원본 특성(그대로 지킨다 — 표시만 한다)**
1. 화 · 목요일에는 영업 중인 매장도 「closed」(`TUES`/`THUR` ↔ `TUE`/`THU`, `locations/models.py:188`)
2. 영업 상태가 시간대 없는 서버 로컬 시각(`datetime.now()`)
3. 영업 상태가 휴무 표시(`closed`)가 아니라 시간 값 유무로만 결정됨(휴무 행은 시간이 `None`이라 우연히 closed)
4. 같은 요일 행이 둘이면 `MultipleObjectsReturned` 오류(잡는 곳이 `DoesNotExist`뿐)
5. 태그 필터 화면의 글 순서에 정렬이 없음(`get_posts`)
6. 빵 쪽 나누기: 번호 링크가 `?page=&page=N`, 단추가 쪽 수가 아니라 항목 수로 판단됨
7. 검색 결과 라벨: 빵만 콜론 없이 「Bread」
8. 검색 화면의 `<title>`이 「Wagtail demo bakery」뿐(포함된 템플릿의 블록 오버라이드가 무시됨)
9. 매장 제목과 URL 불일치(Hof=new-york · Vik=london · Selfoss=wellington)
10. API `html_url` · `detail_url`이 Site 설정 호스트(`127.0.0.1:8000`)로 고정됨
11. 모델의 사용자 정의 필드가 API에 노출 안 됨(`fields=origin` → 400)
12. 제목 블록에서 크기가 비어 있으면 아무것도 출력되지 않음
13. 이미지 블록의 캡션 · 출처가 비면 「 - 」가 출력됨
14. 홈 프로모 문단이 `|safe`로 그대로 출력됨(내부 형식 그대로)
15. `get_footer_text`가 `FooterText.objects.first()`를 두 번 조회
16. 홈 추천 섹션 3개의 표시 개수가 4 · 3 · 6으로 서로 다름
17. 빵 상세의 `Origin` 줄바꿈이 HTML에서 한 줄로 합쳐짐
18. 공백만 있는 검색어(`?q=%20` · 탭 · `+` · 공백 2개)가 500 오류(`search/views.py:27`, Wagtail SQLite 검색 백엔드 안). 새 판에서 달라지면 「재현할지 기대값을 바꿀지」 사용자에게 묻는다
19. 태그 필터 화면(`/blog/tags/<태그>/`)에서 메뉴 강조 · 경로 표시 · `<title>`의 제목 부분 · body 클래스가 빠짐(`render(request, …)`에 페이지 객체를 넘기지 않음, `blog/models.py:198`) — `self` 변수에 기대는 전 화면 로직과 같은 뿌리(gap T1)
20. 문의 폼은 Subject의 오류만 표시(`form_page.html:29-35`); 다른 4개 항목의 오류는 문구 없이 폼만 다시 나옴
21. 홈 추천 섹션 3개가 트리 순서를 쓰므로 각 목록 화면의 순서와 다름(I-03)
22. **원본 검색의 ID 충돌 거짓 일치**: 원본(Wagtail 2.16) SQLite 검색은 이미지 색인 항목(「Rye Bread」 pk 39 · 「Misc Breads」 pk 37)을 같은 pk의 빵 페이지(Bagel · Arepa)로 잘못 돌려줬다(`bread` → Bagel, `breads` → Arepa, API `search=bread` 6건). Bagel의 본문은 원래 `[]`이다. **Wagtail 8.1은 이를 고쳐 거짓 일치가 사라졌다**(5건). 이 🐞는 재현하지 않고, 테스트는 이 알려진 거짓 일치(`ORIGINAL_FALSE_MATCHES`)만 제외하고 비교해 원본 · 새 판 양쪽에서 통과한다(사용자 승인 2026-12-14, `harness/CONTRACT.md` v0.2)

**❓ 확인 결과 (처음 14건 → 확인 3건 남음: U-7의 500.html · U-9의 접두사 경계 · U-11 브라우저)**
| # | 항목 | 결과 |
|---|---|---|
| U-1 | `/blog/tags/bike/`(글 없는 태그) 화면 | ✔ 200 + 「Viewing all blog posts by bike」 + 「Oh, snap…」 |
| U-2 | 없는 태그 안내 메시지의 실제 표시 | ✔ 이동 직후 `/blog/`에 「There are no blog posts tagged with "nosuchtag"」가 한 번 보이고 다음 요청에서 사라짐 |
| U-3 | 검색 결과 6건 · 대소문자 · 공백 · `q` 누락 | ✔ F-SEARCH-002 · 004 (공백만 → 500 🐞18) |
| U-4 | 같은 검색의 반복 기록 방식 | ✔ 같은 행, 오늘 날짜 횟수 증가 (F-SEARCH-006) |
| U-5 | 문의 오류 문구 · CSRF | ✔ Subject만 문구 표시 🐞20, CSRF 403 |
| U-6 | 메일 내용 | ✔ 제목 · 보내는 사람 · 받는 사람 · 본문 5줄 (F-CONTACT-004) |
| U-7 | 정식 `404.html` · `500.html` | ✔ 404.html 확인. **500.html은 ❓ 남음**(500을 일으키는 화면(`?q=%20`)이 있으나 `DEBUG=False`에서의 출력은 확인 안 함) |
| U-8 | API 경계 · 비정상 값 · 404 본문 | ✔ F-API-002 · 004 · 005 |
| U-9 | 메뉴 active의 접두사 경계 · `has-submenu` | ✔ `has-submenu` · 드롭다운 확인. **접두사 경계(`/breads-extra/` 같은 경로)는 ❓ 남음**(새 데이터가 필요) |
| U-10 | 홈 추천 섹션과 목록의 관계 | ✔ 순서가 다름(I-03, 🐞21) |
| U-11 | ☰ 메뉴 · 드롭다운 열림 · 지도 · 아이콘 · 화면 모양 | ☐ **사람이 브라우저로 — 남음** |
| U-12 | 매장 `lat_long` 공백 형식 | ✔ 코드 확인: `lat`/`long`이 따옴표 없는 JS 숫자 리터럴(`location_page.html:93-94,101-102`)이라 공백이 있어도 유효. 지도 렌더링 자체는 ☐ U-11 |
| U-13 | 로케일 접두사 · 다국어 라우팅 | ✔ `/de/` · `/ar/` · `/en/` · `/de/breads/` 모두 404 |
| U-14 | 리다이렉트 설정 | ✔ 0건(`Redirect` 테이블 비어 있음) |

**추가로 확인한 상태 변화(I-02 근거, DB 복사본에서 블로그 글 wild-yeast와 About을 비공개로 바꾼 뒤):** 메뉴에서 About 사라짐 · `/blog/` 목록 5개 · 홈 Blog 섹션 5개 · `/about/` · `/blog/wild-yeast/` · API 상세(id 62)가 404 · 검색 `yeast` 0건 · API `total_count` 28 · 사이트맵 `<loc>` 28 · 태그 단추는 8개 그대로(다른 글에 붙어 있어서) · 태그 yeast → 2개, fermentation → 1개. 즉 「비공개 → 메뉴 · 목록 · 검색 · API · 사이트맵에서 모두 빠짐」이 확인됨.

## 6. 최종 검토

| 점검 | 결과 | 근거 |
|---|---|---|
| 기능 누락 | 라우팅 12개(`urls.py`)와 페이지 모델 10개 · 템플릿 태그 5개를 모두 기능이나 범위 밖(§1)으로 분류함 | §1 표 |
| 중복 | 같은 동작을 두 번 정의한 기능 없음(검색 폼은 SEARCH-001, 메뉴 링크는 MENU-002로 한 곳만) | 자체 점검 |
| ID 규칙 | `F-{DOMAIN}-{NNN}` · 대문자 · 3자리 · 도메인 목록 내 · 도메인별 연번 · 중복 없음(스크립트로 확인) | §7 |
| 데이터 구축 가능성 | S0로 만들 수 없는 사례(재료 있는 빵 · 하위 메뉴 · 글 12~13개 · 검색 결과 10~11건 · 줄바꿈 없는 원산지 · embed 블록 · 시각이 다른 빵)는 Factory로 새로 만든다고 표시함 | (B) 표의 「새 데이터」 |
| 커버리지 | 숫자 한도(12 · 10 · 20 · 4/3/6)는 직전 · 경계 · 직후, 선택 필드는 누락, 노출 조건은 상태를 둠 | (B) 표 |
| 권한 | 이 앱의 유저 화면에는 로그인 · 권한 분기가 없어 권한 케이스는 없음(사용자바 · admin은 범위 밖) | §1 |

**사용자가 판단할 것**
1. **도메인 추가 제안**: 홈 · About · 갤러리 · 푸터 · 404 · 사이트맵이 `COMMON`에 몰려 있다(12개). `HOME` · `GALLERY`로 나누려면 `CLAUDE.md` §5 도메인 목록에 승인이 필요하다. 지금은 `COMMON`으로 두었다.
2. **원본 버그 21건**을 지키는 방식(기대값으로 고정하고 표시) — `CLAUDE.md` 제약 3번 그대로 적용했다. 특히 **화 · 목요일 영업 상태**와 **공백 검색어의 500 오류**는 새 판에서 우연히 달라질 수 있어, 그때 「재현할지 기대값을 바꿀지」를 사용자에게 물어야 한다(500 오류를 그대로 재현하는 것은 비현실적이므로 새 판에서 정상 처리되면 기대값 변경을 제안한다).
3. **남은 ❓ 3건**: 500.html(`DEBUG=False`의 500 화면) · 메뉴 접두사 경계(새 데이터) · ☰ 메뉴 등 브라우저 동작(U-11)이다. 앞의 둘은 테스트 구축 단계에서 해소할 수 있다.
4. ☐ 브라우저 확인 항목(U-11 · U-12)은 사람이 해 주셔야 한다.

## 7. ID 목록(자동 점검 대상)
F-MENU-001 … F-MENU-007 · F-BLOG-001 … F-BLOG-007 · F-BREAD-001 … F-BREAD-004 · F-LOCATION-001 … F-LOCATION-005 · F-SEARCH-001 … F-SEARCH-006 · F-CONTACT-001 … F-CONTACT-005 · F-API-001 … F-API-008 · F-DATA-001 … F-DATA-006 · F-COMMON-001 … F-COMMON-012
