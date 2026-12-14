# 전후 비교 보고 (report) — 완료 조건 5개 확인

**최종 결론(갱신):** 코드 · 의존성 · 마이그레이션 · 프런트 · **실제 DB까지 Wagtail 8.1 · Django 6.0 · Python 3.12로 올렸다.** 실제 DB를 올린 뒤 수 · 본문 · 화면 30개 · API 36개가 원본과 같고(스냅샷 차이 0), 테스트는 **105개 전부 통과**(`manage.py test tests` → `Ran 105 tests … OK`, `check.py target` 통과 20 · 실패 0). 남은 것은 완료 조건 5(☰ 메뉴 · 아이콘 · 모양의 **브라우저 확인**)뿐이다. 아래 §2~§4는 올리는 과정의 기록이다(처음에 실패했던 5개 테스트는 사용자 승인으로 「알려진 거짓 일치만 제외」하도록 고쳐 해소 — `harness/CONTRACT.md` v0.2, 기준점 `baseline-2`).

*(이하는 실제 DB를 올리기 전의 경과 기록이다.)* 코드 · 의존성 · 마이그레이션 · 프런트는 올렸고, **DB 복사본에서의 올리기 리허설은 원본과 같은 결과**였다. 테스트 실패 5개는 **원본 검색의 ID 충돌 버그를 새 판이 고친 결과**였다.

근거는 모두 이 대화에서 실행한 명령의 출력이다. 직접 확인하지 못한 것은 「추측」이라고 적었다.

## 1. 완료 조건 5개

| # | 완료 조건 | 결과 | 근거(명령 출력) |
|---|---|---|---|
| 1 | 판: Python 3.12 · Django 6 · Wagtail 8.1 | **충족** | `check.py target`: 「Python 3.12 — 3.12.16」 「Wagtail 8.1 — 8.1」 「Django 6 — 6.0.11」 통과. `kituv.py pip check -p .venv312` → `All installed packages are compatible`. 원본 `.venv` = `lock-2022.txt` 38개 일치(불변) |
| 2 | 기능 테스트 통과 · 화면이 원본과 같음 | **부분 충족**: 100/105 | `manage.py test tests`(`.venv312`) → `Ran 105 tests … FAILED (failures=6)`(실패 5개 테스트 · subTest 6건). 건너뜀 0. 🐞 원본 특성 테스트는 전부 통과. 화면은 아래 §3 |
| 3 | API · 데이터가 그대로 | **복사본에서 충족, 실제 DB 대기** | 아래 §4 |
| 4 | 기준점 · 결과가 커밋 | **충족** | 태그 `baseline` → `1f4cdf5`, 단계별 커밋 `554cee6` · `ce170bb` · `fad0c68`, `git status` 깨끗 |
| 5 | 사람 확인(☰ 메뉴 등) | **사용자 몫** | 서버 응답으로는 JS 열림 동작을 검증할 수 없다 |

## 2. 기능 테스트 — 실패 5개의 원인은 하나

| 실패한 테스트 | 기대(원본이 낸 값) | 새 판 | 원인 |
|---|---|---|---|
| `test_search_002` `bread` · `BREAD` · ` bread ` | 6건(Bread **Bagel** 포함) | 5건 | 같음 |
| `test_search_002` `breads` | 4건(Bread **Arepa** 포함) | 3건 | 같음 |
| `test_search_005` `bread&page=99` | 6건 | 5건 | 같음 |
| `test_api_004` `search=bread` | `total_count` 6 | 5 | 같음 |

**원인:** 원본(Wagtail 2.16)의 SQLite 검색은 **이미지**의 색인 항목(「Rye Bread」 pk 39, 「Misc Breads」 pk 37)을 **같은 pk의 빵 페이지**(Bagel pk 39, Arepa pk 37)로 돌려줬다(모델이 다른 색인 항목의 `object_id` 충돌). Bagel의 본문은 원본 DB에서도 `[]`(비어 있음)이고, 색인 항목 조회로 확인했다(`wagtailsearch_indexentry`의 같은 `object_id`: `wagtailimages.image` 39 「Rye Bread」 · `breads.breadpage` 39 「Bagel」). Wagtail 8.1은 모델별로 정확히 찾아 이 거짓 일치가 사라졌다. 실제로 본문 · 제목에 `bread`가 있는 5건(Black bread · 블로그 글 4개)은 그대로 나온다.

**사용자에게 달라진 점:** 검색 `bread`에서 Bagel, `breads`에서 Arepa가 더 이상 거짓으로 나오지 않는다. 의도한 기능(맞는 글 · 빵 · 매장 찾기)은 그대로다.

**판단 필요(`CLAUDE.md` 제약 2):** 재현할지 · 기대값을 바꿀지. 거짓 일치의 재현은 Wagtail 검색 내부를 되살려야 해 현실적이지 않다. **추천 변경안**(`tests/` 수정 — 사용자 승인 필요):
1. `tests/test_search.py`의 `BREAD_QUERY`에서 `("Bread", "Bagel")` 삭제, `breads (word form)` 기대에서 `("Bread", "Arepa")` 삭제
2. `tests/test_api.py`의 `("search=bread", 6, None)` → `5`
3. 같은 이유로 `FEATURE_CHECKLIST.md` · `keep.md`의 `bread` 검색 서술(6건 → 5건)과 새 🐞 항목(「원본 검색의 ID 충돌 거짓 일치」)을 갱신
4. `tests/`를 바꾸므로 기준점을 `baseline-2` 태그로 새로 달고(원래 `baseline`은 보존), 이 보고서에 변경 사유를 남긴다

## 3. 화면 — 원본 스냅샷과 비교

| 확인 | 결과 | 근거 |
|---|---|---|
| 공개 페이지 30개의 상태 · `<title>` · body 클래스 · 메뉴 · 경로 · main 글자 | **차이 0** | 테스트 DB(예제 데이터): `test_data_004`(화면 스냅샷) 통과. 복사본 DB(마이그레이션 후): `verify_upgraded_db.py` → `PAGES 항목 30개 중 스냅샷과 다른 것 0개` |
| 모든 유저 화면 응답 | 200 | 새 판 서버(`.venv312`, 복사본 DB)에서 `/` · `/blog/` · `/breads/` · `/locations/` · `/contact-us/` · `/about/` · `/gallery/` · `/api/v2/pages/` · `/sitemap.xml` 모두 200 |
| 정적 파일 | 정상 | `jquery-3.7.1` · `bootstrap-3.4.1` · `wagtailfontawesome/css·fonts` 200, 옛 `jquery-1.12.4`는 404, 홈 HTML에 IE8 shim 참조 없음 |
| ☰ 메뉴 열림 · 드롭다운 · 아이콘 · 모양 | ☐ **사용자가 브라우저로 확인**(`notes/keep.md` ☐) | 코드 근거: Bootstrap 3.4.1은 jQuery 1.9.1 이상 4 미만을 허용(헤더 · 버전 검사 코드 확인) — 원본 3.3.7은 jQuery 3을 거부해 함께 올림 |

## 4. 데이터 — 올리기 전 · 후

**실제 DB 결과(2026-12-14 실행, `verify_upgraded_db.py` 출력): 아래 표의 「실제 DB」 칸은 모두 복사본과 같다 ✔** — 페이지 31(live 30) · 이미지 37 · 문서 0 · 문의 1 · 검색어 chocolate/circus/london(복원 3개) · 본문 블록 paragraph 24 · image 9 · block_quote 1 · heading 3 · 화면 30개 · API 36개 스냅샷 차이 0 · `manage.py check` 이상 없음 · `makemigrations --check` 변경 없음 · 적용 안 된 마이그레이션 0. 올리기 전 DB는 백업과 SHA256까지 같음을 확인했고(`27652A47…A0E187`), 새 판 서버(8053)가 실제 DB로 모든 유저 화면 · API · 정적 파일에 200을 냈다.

| 항목 | 올리기 전(원본 백업) | 올린 뒤(복사본 DB, 리허설) | 실제 DB |
|---|---|---|---|
| 페이지(루트 포함) · live | 31 · 30 | 31 · 30 ✔ | 대기 |
| 이미지 · 문서 | 37 · 0 | 37 · 0 ✔ | 대기 |
| 문의 제출 | 1 | 1 ✔ | 대기 |
| 검색어 기록 | chocolate · london · circus (일별 횟수 3) | **마이그레이션 직후 0 → 복원 후 3개 · 횟수 3개 ✔** | 대기 |
| 본문 블록 사용량 | paragraph 24 · image 9 · quote 1 · heading 3 | 같음 ✔ | 대기 |
| 마이그레이션 | — | 적용 안 된 것 0 · `makemigrations --check` 변경 없음 ✔ | 대기 |
| 화면 30개 · API 36개 | 스냅샷 | 차이 0 ✔ | 대기 |

**발견:** ① StreamField는 SQLite에서 저장 형식 변환이 필요 없었다(본문 JSON 텍스트가 그대로 읽힘). ② 검색어 기록 3개는 Wagtail 마이그레이션 순서상 옛 테이블이 새 모델로 복사되기 전에 지워져 사라진다 → `notes/ops/restore_search_queries.py`로 백업 값 그대로 복원(리허설 검증). ③ 문의 제출 데이터는 Wagtail 마이그레이션이 JSON으로 변환했고 건수 · 내용이 같다(건수 확인, 내용은 `form_data` 객체로 읽힘).

## 5. 달라진 것 · 달라지지 않은 것 (유저가 보는 결과 기준)

| 구분 | 내용 |
|---|---|
| 달라진 것(의도) | 검색의 거짓 일치 2건 제거(위 §2). 관리 화면(`/admin/`)의 「Bread Categories」 · 「Bakery Misc」 메뉴 그룹 제거(`wagtail.contrib.modeladmin`이 6.0에서 제거됨 — 범위 밖, 스니펫은 Snippets에서 그대로 관리). 프런트 JS · 정적 파일 교체 |
| 달라지지 않은 것 | 메뉴 · 블로그 · 태그 · 빵 · 매장(영업 시간 · 상태 문구, 화 · 목요일 버그 포함) · 문의(오류 표시 방식 포함) · API 응답 · 사이트맵 · 본문 렌더링 · 🐞 원본 특성 21건 중 테스트로 고정한 것 전부 |
| 새 판이 고치지 않은 원본 특성 | 공백만 있는 검색어는 새 판에서도 500, 화 · 목요일 영업 상태 버그도 그대로(🐞 quirk 테스트 통과) |

## 6. 변경한 파일 요약

- 설정 · 요구: `requirements/base.txt`, `bakerydemo/settings/{base,dev,production}.py`, `.gitignore`
- 코드: `urls.py` · `base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `base/blocks.py` · `base/templatetags/navigation_tags.py` · `search/views.py` · `base/management/commands/load_initial_data.py` · `base/wagtail_hooks.py`(비움)
- 새 파일: `base/templatetags/wagtailfontawesome.py` · `static/wagtailfontawesome/`(FontAwesome 4.7.0) · 마이그레이션 `base/0007` · `blog/0004` · `static/js/jquery-3.7.1.min.js` · `static/js/bootstrap-3.4.1.min.js`
- 데이터: `base/fixtures/bakerydemo.json`(새 판 형식), 마이그레이션 8개(모듈 경로)
- 삭제: 옛 jQuery 1.12.4 · Bootstrap 3.3.7 JS · html5shiv · respond.js
- **바꾸지 않은 것(확인):** `git diff baseline -- tests harness/check.py` → 변경 없음, `tests/expected/` 불변, 원본 `.venv` 불변

## 7. 사용자가 판단 · 실행할 것

1. **검색 기대값 변경 승인**(§2의 추천 변경안). 승인하시면 제가 `tests/` 3곳과 문서를 고치고 `baseline-2` 태그를 달겠다.
2. **실제 DB 올리기 승인.** 순서(제가 실행, `migrate`는 확인 창이 뜬다):
   1. **먼저 `runserver 8040`이 도는 창에서 Ctrl+C로 서버를 끈다**(DB 파일을 잡고 있고, 옛 환경이라 새 스키마에서 오류가 난다)
   2. `.\.venv312\Scripts\python.exe manage.py migrate`
   3. `manage.py shell -c "exec(open(r'notes\ops\restore_search_queries.py', encoding='utf-8').read())"`
   4. `manage.py update_index`
   5. `manage.py shell -c "exec(open(r'notes\ops\verify_upgraded_db.py', encoding='utf-8').read())"` → 위 §4와 같은 수, 스냅샷 차이 0
   6. 막히면 `Copy-Item bakerydemodb.before bakerydemodb -Force`로 복원(백업은 `integrity_check ok`, 페이지 31 · 이미지 37 · 문의 1)
3. **브라우저 확인**: 새 서버(`.\.venv312\Scripts\python.exe manage.py runserver 8040`)에서 ☰ 메뉴 열림 · 아이콘 · 화면 모양을 원본과 비교.
4. **`wagtailfontawesome`**: 패키지가 Wagtail 8.1과 맞지 않아 같은 이름의 태그 · 정적 파일을 프로젝트에 두었다(「직접 유지」, `decisions.md`). 괜찮은지 확인.
5. **운영 배포 파일은 이번 범위 밖이라 옛 판 그대로다**(독립 리뷰 지적): `runtime.txt`(python-3.10.2) · `Dockerfile`(Python 3.9) · `requirements/production.txt`(`dj-database-url==0.4.1` · `whitenoise<5.1` · `psycopg2<3` · `elasticsearch==5.5.3` 등). Python 3.9 · 3.10에서는 Django 6.0이 돌지 않으므로 **운영 배포까지 올렸다고 말할 수 없다**. 별도 작업으로 다룬다. 또한 `/admin/`의 「Bread Categories」 · 「Bakery Misc」 메뉴 그룹이 사라졌다(`wagtail-modeladmin` 패키지로 되살릴 수 있음). `SECRET_KEY`는 원본처럼 코드에 고정되어 있다(변경 없음).
6. 참고: 사용자가 켜 둔 원본 서버는 제가 코드를 고치는 동안 자동 재시작되어 오류를 냈을 수 있다(옛 환경이 새 코드를 읽음). 실제 DB를 올리기 전에는 꺼 두는 것이 맞다.
