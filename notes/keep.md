# 지킬 기능 체크리스트 (keep) — 올리는 동안 깨지면 안 되는 것

한 줄 = 「유저가 하는 일 → 보이는 결과」. 범위는 유저 화면과 외부 연동 API(`/admin/` 제외). 기대값은 태그 `legacy-start` + `.venv` 원본이 실제로 낸 결과다.
이 목록이 `notes/FEATURE_CHECKLIST.md`(기능 ID · 데이터 · 경계값)의 출발점이 된다. ID는 그 단계에서 붙인다.

**표기** ✔ 서버 응답으로 확인함(HTTP, 2026-12-14, 원본 서버) · ☐ 사람이 브라우저로 확인해야 함(JS · 화면 모양) · 🐞 원본의 이상한 동작이지만 지킨다(표시만 한다)
확인 방법: 읽기 요청은 원본 서버에 직접, 검색 · 문의 전송은 DB를 복사해 만든 임시 서버에서 했다(실제 DB는 바뀌지 않음).

## A. 요청의 여덟 줄 (`notes/request.md`)
1. **메뉴** — 홈과 위 메뉴로 모든 화면에 간다
   - ✔ 홈 `/` → 제목 "Welcome to the Wagtail Bakery!"
   - ✔ 위 메뉴 → Breads · Locations · Blog · Gallery · Contact Us · About (이 순서)
   - ☐ 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열린다 (jQuery 1.12.4 · bootstrap.js 의존: `templates/includes/header.html:8,23`)
   - ☐ 하위 페이지가 있는 메뉴 항목은 드롭다운 부메뉴가 열린다(`tags/top_menu.html`)
2. **블로그**
   - ✔ `/blog/` → 글 6개가 게시일 내림차순: The Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → The Joy of (Baking) Soda → The Greatest Thing Since Sliced Bread → Tracking Wild Yeast
   - ✔ 태그 단추 8개: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast
   - ✔ 태그 baking을 누르면 → "Viewing all blog posts by baking" + The Greatest Thing Since Sliced Bread 1개만
   - ✔ 글 `/blog/wild-yeast/` → 제목, 작성자(Roberta Johnson), 게시일, 태그 버튼(yeast · fermentation)
   - 🐞 태그 화면의 글 순서는 정렬이 없다(`blog/models.py:206-210`) — 순서를 기대값으로 삼을 때 주의
3. **빵**
   - ✔ `/breads/` → 빵 11개, 최근 게시순, 줄마다 이름 · Origin · Type (예: Bolani / Afghanistan / Flatbread · Black bread / Scandinavia / Rye bread · Bazin / Libya / Unleavened bread)
   - ✔ 원산지가 둘인 빵(Bhakri) → "India Pakistan"처럼 한 칸에 이어서 보인다
   - ✔ 상세 `/breads/anadama-bread/` → Origin "United States (New England)" · Type "Yeast bread" (재료 목록은 재료가 있는 빵에만 보임, 코드: `bread_page.html`)
   - ✔ 한 쪽 12개, 범위를 벗어난 `?page=` 값은 마지막 쪽을 보여 준다(`breads/models.py:195-204`)
   - 🐞 쪽 나누기 단추는 쪽 수가 아니라 항목 수가 1을 넘으면 나오고, 번호 링크가 `?page=&page=N` 꼴이다(`includes/pagination.html`)
4. **매장**
   - ✔ `/locations/` → 제목순 6곳: Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik, 각 주소 + Map 단추
   - ✔ 상세 `/locations/akranes/` → 영업시간: MON 9 a.m. - 6 p.m. · TUES 9 a.m. - 8 p.m. · WED 6 a.m. - 6 p.m. · THUR 9 a.m. - 10 p.m. · FRI 9 a.m. - 6 p.m. · SAT 9 a.m. - 1 p.m. · SUN Closed
   - ✔ 영업 상태 문구 → 「This location is currently open」 또는 「Sorry, this location is currently closed」. 서버의 현재 시각 · 요일로 정해진다(시간대 없는 `datetime.now()`, `locations/models.py:185-197`) — 테스트는 시각을 고정해야 한다
   - 🐞 제목과 주소가 다르다: Hof=`/locations/new-york/`, Vik=`/locations/london/`, Selfoss=`/locations/wellington/`
   - ☐ 지도(Google 지도 스크립트)가 보인다 — 외부 서비스라 서버 테스트 대상 아님
5. **검색** (`/search/?q=`)
   - ✔ `bread` → **원본 6건 / 새 판 5건**: Bread Black bread · Blog post: Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread. 원본의 6번째 「Bread Bagel」은 **원본 검색의 ID 충돌 거짓 일치**(이미지 「Rye Bread」 pk 39 → 빵 pk 39)였고 새 판에서 사라졌다(🐞22, `breads` → Arepa도 같음)
   - ✔ `yeast` → 1건 「Blog post: Tracking Wild Yeast」 · `Reykjavik` → 1건 「Location: Reykjavik」
   - ✔ 결과가 없으면 「No results found」 · 검색어가 비면 「You didn’t search for anything!」
   - ✔ 범위를 벗어난 쪽(`&page=99`)은 마지막 쪽(10건씩)
   - 🐞 결과 라벨이 블로그 「Blog post:」 · 매장 「Location:」 · 빵은 콜론 없이 「Bread」
   - 검색할 때마다 검색어 기록이 DB에 쌓인다(`search/views.py:38-41`, `Query.get().add_hit()`)
6. **문의** (`/contact-us/`)
   - ✔ 폼 항목: Subject · Your Name · Your Email · Purpose(Comment / Question / Feedback) · Body — 모두 필수(*)
   - ✔ 전부 비워 보내면 → 폼이 다시 나오고 「This field is required.」
   - ✔ 모두 채워 보내면(Purpose=Question 등) → 감사 화면 「Thanks! We've received your message and will get back to you shortly.」
   - ✔ 이메일 형식이 틀린 값(`not-an-email`)을 보내면 거부되고 제출이 저장되지 않는다(폼이 다시 나옴. 오류 문구 자체는 확인 못함)
   - ✔ 목록에 없는 Purpose 값을 보내도 거부된다
   - 메일은 개발 설정에서 콘솔로 출력되고 외부로 나가지 않는다(`settings/dev.py`)
7. **외부 연동 API** (`/api/v2/…`)
   - ✔ `/api/v2/pages/` → `{"meta":{"total_count":30},"items":[…]}`, 항목은 `id` · `meta{type, detail_url, html_url, slug, first_published_at, locale}` · `title`
   - ✔ 한 번에 기본 20개, `?limit=20&offset=20`은 나머지 10개, `?limit=21` → 400 `{"message":"limit cannot be higher than 20"}`
   - ✔ 종류별 수: 홈 1 · 빵 색인 1 + 빵 11 · 매장 색인 1 + 매장 6 · 블로그 색인 1 + 글 6 · 갤러리 1 · 문의 1 · About 1
   - ✔ 상세 `/api/v2/pages/34/` → 키 `id, meta, title`; meta 키 `type, detail_url, html_url, slug, show_in_menus, seo_title, search_description, first_published_at, alias_of, parent, locale`
   - ✔ `?slug=anpan` → 1건(id 35) · `?search=bread` → 6건 · `?order=title&limit=3` → 첫 항목 About(id 76) · 없는 id `/api/v2/pages/9999/` → 404
   - ✔ `?type=breads.BreadPage&fields=origin` → 400 `{"message":"unknown fields: origin"}` (모델이 `api_fields`를 노출하지 않음 — 🐞 지킬 동작)
   - ✔ `/api/v2/images/` → 총 37개 · `/api/v2/documents/` → 총 0개(`items: []`)
   - 🐞 주소 값 `html_url` · `detail_url`은 Wagtail Site 설정의 호스트(`http://127.0.0.1:8000/…`)로 나온다 — 서버 포트와 무관하며 환경에 묶임
8. **데이터** — DB의 페이지와 이미지가 그대로다
   - ✔ 페이지 31(루트 포함) · API 30 · 이미지 37 · 문서 0 (`check_setup.py` 출력 + API)
   - ✔ `/sitemap.xml` → 주소 30개(전체 페이지 수와 같음)

## B. 요청에 없던 기능 (2부에서 더한다)
- ✔ 갤러리 `/gallery/` → 제목 "Gallery", 선택된 컬렉션의 이미지 목록 · ✔ About `/about/` → 제목 "About"
- ✔ 슬래시 없는 주소는 슬래시 있는 주소로 영구 이동한다: `/about` · `/search` · `/blog/tags/baking` → 301
- ✔ 태그가 없거나 없는 태그 주소: `/blog/tags/` · `/blog/tags/nosuchtag/` → 302 `/blog/` (없는 태그는 안내 메시지 「There are no blog posts tagged with "…"」, 메시지 표시는 ☐ 브라우저 확인)
- ✔ 없는 주소 → 404 (개발 설정에서는 Django 디버그 404 화면. 정식 `404.html`은 `DEBUG=False`일 때)
- ☐ 홈 본문: 히어로, 프로모, 추천 섹션 3개(자식 페이지 4/3/6개씩 — `base/home_page.html:48,82,100`), 본문 블록 · 푸터(`FooterText`) · 경로 표시(breadcrumbs) · FontAwesome 아이콘
- ☐ 본문 블록 5종: 제목(h2~h4) · 문단 · 이미지(캡션 · 출처) · 인용 · 영상 임베드

## C. 아직 확인하지 못한 것 (추측)
- ☐ 브라우저 JS 동작 전부(☰ 메뉴 열림 · 드롭다운) — 서버 응답으로는 검증 불가
- ☐ 화면의 시각적 모양(글꼴 · 아이콘 · 레이아웃)
- 이메일 형식 오류 응답, 재료가 있는 빵의 상세 재료 목록, 블로그 없는 태그 안내 메시지의 실제 표시
- 로그인 상태에서만 보이는 Wagtail 사용자바(userbar)

## D. 사람이 할 일
1. ☐ 줄을 브라우저에서 해 보고, 실제로 그렇게 되지 않는 줄은 지운다(이 파일 자체를 고쳐도 된다).
2. 빠진 기능이 있으면 B에 더한다.
