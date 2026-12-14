# 차이 분석 (gap) — 올리기를 막는 것과 깨질 수 있는 기능

**결론:** 판 짝(Wagtail 8.1 · Django 6.0 · Python 3.12 · Pillow 13)은 설치 가능하게 풀린다. 막는 것은 **① 요구 파일의 상한 ② 5.0 · 6.0에서 제거된 Wagtail 모듈을 쓰는 코드 · 마이그레이션 ③ 텍스트로 저장된 StreamField 7개의 JSON 전환 ④ 2020년 이후 갱신 없는 `wagtailfontawesome`** 이다. 코드를 고치기 전에는 서버가 켜지지도 않는다(`modeladmin` · `wagtail.core` 제거). 기능이 깨질 위험이 가장 큰 곳은 **StreamField 데이터 전환 · 모든 화면의 `<head>`/메뉴(`self` 변수 · fontawesome 태그) · 검색 · 문의**다.

이 문서는 찾기만 한 결과다. 아무것도 고치거나 설치하지 않았다. 풀 문제 고르기는 `notes/problems.md`(다음).

표기: ✔ 파일:줄 · 명령 출력 · 공식 문서로 확인 / **추측** 확인하지 못함(확인 방법을 적음). 공식 문서 출처는 `notes/REFERENCES.md` §4와 아래 「출처」.

## 1. 패키지 — 어느 패키지가 어느 범위를 요구하나
| # | 항목 | 지금 → 요구 | 막나 | 근거 |
|---|---|---|---|---|
| P1 | Python | 키트 원본 3.10.22 → Wagtail 8.1은 ≥3.11, Django 6.0은 ≥3.12 | 막음 | ✔ Wagtail 8.1 `requires_python >=3.11`(PyPI), Django 6.0 노트 「Dropped support for Python < 3.12」. 새 가상환경 `.venv312`(키트 3.12.16) 필요 |
| P2 | `Django` | `>=4.0,<4.1` → 6.0.x | 막음 | ✔ `requirements/base.txt:1`(상한이 6을 배제) |
| P3 | `wagtail` | `>=2.16,<2.17` → 8.1 | 막음 | ✔ `requirements/base.txt:3` |
| P4 | `wagtailfontawesome` | `>=1.1.3,<1.2` → 풀린 판 1.2.1(2020-01-20) | 막음(상한 `<1.2`이 1.2.1을 배제) + 동작 미확인 | ✔ `requirements/base.txt:4`, PyPI 메타(Wagtail 6~8 지원 표시 없음, 후속 패키지 없음). **추측**: Wagtail 8.1에서 동작 여부 — 설치 뒤 서버를 켜서 확인 |
| P5 | `django-debug-toolbar` | `>=3.2,<4` → 8.0.0 (Django 6.0 선언은 6.2.0부터, 키트 날짜 제한 안의 최신이 8.0.0) | 막음 | ✔ `requirements/base.txt:5`, PyPI 메타 |
| P6 | `django-dotenv` | `==1.4.1` → 1.4.2도 가능 | 안 막음 | ✔ 의존성 없음, 풀이 성공. **추측**: 1.4.1을 그대로 써도 동작(Python 3.12 확인 못함) |
| P7 | Pillow(Wagtail이 당김) | 9.5(Python 3.12 설치 파일 없음) → 13.0.0 | 안 막음 | ✔ 풀이 결과 `pillow==13.0.0`, Wagtail 8.1은 `Pillow>=9.1.0`만 요구 → 묶임 해소 |
| P8 | Wagtail 8.1이 새로 끄는 의존성 | — → django-ninja 1.8.0 · django-tasks 0.12.0 · django-filter 26.2 · djangorestframework 3.18.3 · laces 0.1.2 · modelsearch 1.3.2 · willow 1.12.0 · django-modelcluster 6.5.1 · django-taggit 6.1.0 | 막지 않음 | ✔ 풀이 출력(아래). **추측**: 이 중 `INSTALLED_APPS` 등록이 필요한 앱이 있는지는 공식 업그레이드 노트(2.16→8.1 사이)를 단계별로 읽어야 확인됨 |
| P9 | 검색 백엔드(운영 설정) | `elasticsearch5` → ES 5 · 6 지원 중단 | 운영 설정만 | ✔ `bakerydemo/settings/production.py:54`, 6.0 노트 「Elasticsearch 7 or 8」. 개발 설정은 `database` 백엔드라 영향 없음(`settings/base.py:181`) |

**풀이 시험 결과** — `py -3.12 ..\setup\kituv.py pip compile <요구 파일> --python-version 3.12` (키트 날짜 제한 2026-12-05 적용, **설치하지 않음**): 성공, 42개 패키지. `django==6.0.11` · `wagtail==8.1`(8.1.1은 날짜 제한 뒤라 안 잡힘) · `django-debug-toolbar==8.0.0` · `wagtailfontawesome==1.2.1` · `pillow==13.0.0`. 즉 **판 충돌은 없고, 걸림돌은 요구 파일의 상한과 코드다.** (시험에 쓴 요구 파일은 내 임시 파일이며 저장소 파일은 바꾸지 않았다.)

## 2. 코드(Python)
| # | 항목 | 막나 / 깨짐 | 근거(파일:줄) |
|---|---|---|---|
| C1 | `wagtail.core.*` import → `wagtail.models` 등. **5.0에서 제거** | 막음(서버가 안 켜짐) | ✔ `bakerydemo/urls.py:9`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8` + 마이그레이션 8개(`base/0001,0002`, `blog/0001,0003`, `breads/0001,0003`, `locations/0001,0003`이 `wagtail.core.blocks/fields` import). 공식 3.0/5.0 노트. 자동 변환 `wagtail updatemodulepaths` 있음(**추측**: 마이그레이션 파일까지 처리하는지는 실행해 봐야 함) |
| C2 | `wagtail.admin.edit_handlers` · `wagtail.images.edit_handlers` · `wagtail.snippets.edit_handlers` 와 `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` → `FieldPanel`. **5.0에서 제거** | 막음 | ✔ import: `base/models.py:8-15,19`, `blog/models.py:13,16,18`, `breads/models.py:7-9,14`, `locations/models.py:10,13`. 사용: `StreamFieldPanel` `base/models.py:129,265,320,357`, `blog/models.py:83`, `breads/models.py:128`, `locations/models.py:170`; `ImageChooserPanel` `base/models.py:60,130,253,261,321,356`, `blog/models.py:82,156`, `breads/models.py:127,174`, `locations/models.py:123,169`; `SnippetChooserPanel` `blog/models.py:38`. (`FieldPanel` · `MultiFieldPanel` · `InlinePanel` · `FieldRowPanel` · `PageChooserPanel`은 `wagtail.admin.panels`로 이동) |
| C3 | `StreamField`에 `use_json_field` 없음. **5.0부터 필수, 6.0에서 인자 제거, 텍스트 저장은 5.0부터 미지원** | 막음 + **데이터 전환 필요** | ✔ 7곳: `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. 공식 3.0/5.0/6.0 노트. 전환 방법: 3.0 노트는 「마이그레이션을 만들어 실행」만 적고 명령 이름이 없다 — **추측**: 8.1에서 `makemigrations`가 TextField→JSONField `AlterField`를 만들고 기존 JSON 텍스트가 변환되는지는 실제로 돌려 봐야 안다 |
| C4 | `wagtail.contrib.modeladmin` 제거(6.0) → 외부 패키지 `wagtail-modeladmin` | 막음(`INSTALLED_APPS`의 앱 import 실패) | ✔ `settings/base.py:57`, `base/wagtail_hooks.py:1-72`(모두 관리 화면 메뉴용). 6.0 노트. **추측**: 외부 패키지의 Wagtail 8.1 호환 · 키트 날짜 제한 안에 있는지 확인 못함. 대안: 관리 화면 메뉴 등록을 빼기(범위 밖 화면이지만 파일 변경) — 사용자 결정 |
| C5 | `wagtail.search.models.Query` → `wagtail.contrib.search_promotions.models.Query` (5.2 경고 → **6.0 제거**) | 깨짐: 검색 화면 | ✔ `search/views.py:6,38-41`(`Query.get().add_hit()`), `settings/base.py:44`에 앱은 이미 등록. 6.0 노트. **추측**: `Query.get()` · `add_hit()`이 새 위치에도 있는지는 공식 노트에 안 나옴 — 확인 방법: 이전 import 변경 뒤 검색을 실제로 호출 |
| C6 | 검색 설정 `WAGTAILSEARCH_BACKENDS[...]['INDEX']` → `INDEX_PREFIX` (8.0 제거) | 안 막을 가능성 | ✔ `settings/base.py:182`, 8.0 노트. database 백엔드에서는 값이 쓰이지 않을 수 있음(**추측**) |
| C7 | 검색 결과의 동일성: 모델별 `.live().search()` 후 ID 합치기 | 깨질 수 있음: 결과 개수 · 순서 | ✔ `search/views.py:26-36`. 5.0 노트에 `partial_match` 지원 중단(이 코드는 안 씀), 7.4에서 modelsearch 1.3. **추측**: database 백엔드의 점수 · 순서가 판마다 다를 수 있음 → 기대값을 순서 포함으로 고정하지 말고 집합 + 개수로 |
| C8 | `RoutablePageMixin` · `@route` · `get_context(self, request)` 시그니처 | 낮음 | ✔ `blog/models.py:170,181-182`, `breads/models.py:208`, `locations/models.py:114,201`. 3.0 · 4.0 · 5.0 노트에서 폐지 언급 없음(`route`는 `re_path`로 대체 가능하지만 제거 계획 없음). **추측**: 새 판의 `Page.get_context` 호출 방식 변경 여부 |
| C9 | `wagtail.contrib.forms`: `AbstractEmailForm` · `AbstractFormField` | 깨짐 가능: 문의 | ✔ `base/models.py:18,330-367`. 3.0 노트: `AbstractFormSubmission.form_data`가 JSONField, `clean_name` 방식 변경, `forms.edit_handlers`→`forms.panels`(5.0 제거). `base/migrations/0005_formfield_clean_name.py`가 이미 있음. **추측**: 기존 문의 저장 데이터 · 폼 처리 동작 — 확인 방법: 올린 뒤 문의 전송 테스트 |
| C10 | `django-taggit` ≥3.0(4.0 노트) → 6.1.0 풀림 | 낮음~중간 | ✔ `blog/models.py:7,10,42-48,74`(`ClusterTaggableManager`, `TaggedItemBase`), 4.0 노트. **추측**: taggit 6.x와 기존 `BlogPageTag` 호환 — 확인 방법: 태그 화면 테스트 |
| C11 | API v2: `PagesAPIViewSet` · `ImagesAPIViewSet` · `DocumentsAPIViewSet` · `WagtailAPIRouter` | 깨짐 가능: 응답 모양 | ✔ `bakerydemo/api.py:1-15`. 8.1 노트 「Upcoming deprecation of the v2 API」(아직 사용 가능), 8.0은 v3 미리보기만. **추측**: 기본 응답 필드 · 오류 메시지가 판마다 다를 수 있음 → 완료 조건(응답 항목 이름과 값 동일)은 원본 응답을 저장해 비교 |
| C12 | `/sitemap.xml` | 깨짐 가능: 주소 수 | ✔ `urls.py:8,22`, 8.1 노트 「Sitemaps include pages from all locales」. 지금 30개(`WAGTAIL_I18N_ENABLED=True`, 로케일 en/de/ar — `settings/base.py:189-195`). **추측**: de/ar 페이지가 없어 같을 가능성 |
| C13 | `USE_L10N = True` | 안 막음 | ✔ `settings/base.py:152`. Wagtail 8.0 문서가 「deprecated」로 표기. **추측**: Django 6.0에서는 제거된 설정이라 무시됨 |
| C14 | `DEFAULT_AUTO_FIELD` | 안 막음 — **앞서 `REFERENCES.md`에 적은 위험은 정정한다** | ✔ `settings/base.py:91`에 `AutoField`로 명시되어 Django 6.0의 기본값 변경(BigAutoField)이 앱 모델에 영향 없음 |
| C15 | `from __future__ import unicode_literals` | 안 막음 | ✔ `blog/models.py:1`, `base/models.py:1`, 마이그레이션 8개 — Python 3에서 무효 |
| C16 | `__debug__` · 디버그 툴바 | 낮음 | ✔ `urls.py:5,24`, `settings/base.py:66,78`. 8.0.0 지원 선언 확인, 동작은 **추측** |

## 3. 템플릿
| # | 항목 | 막나 / 깨짐 | 근거 |
|---|---|---|---|
| T1 | **`self` 템플릿 변수** — 제목 · 메타 설명 · body 클래스 · 메뉴 활성 · 경로 표시가 모두 `self`에 의존 | **깨질 가능성이 가장 넓음(전 화면)** | ✔ `templates/base.html:7,12`, `includes/head.html:16-23`, `includes/header.html:27`, `base/gallery_page.html:5`, `blog/blog_page.html:6`, `base/templatetags/navigation_tags.py:81`(`context.get('self')`). 공식 노트에서 제거 · 폐지를 찾지 못함 — **추측**. 확인 방법: 올린 뒤 `<title>` · 메뉴 active · 경로 표시를 테스트로 확인 |
| T2 | `{% load wagtailfontawesome %}` · `{% fontawesome_css %}` | 깨짐: 모든 화면(패키지가 안 맞으면 `TemplateSyntaxError`) | ✔ `includes/head.html:30-31`. P4와 연결 |
| T3 | `{% image %}` · `{% pageurl %}` · `|richtext` | 낮음 | ✔ 템플릿 곳곳(예: `blog/blog_index_page.html`, `breads/bread_page.html`, `base/form_page.html`). 8.0: AVIF · WebP를 더 이상 PNG로 바꾸지 않음. 기능 기대값에 이미지 URL을 쓰지 않는다 |
| T4 | `{% wagtailuserbar %}` | 낮음(로그인한 편집자만 영향) | ✔ `templates/base.html:1,8`, 8.0 노트(userbar 항목 API 변경) |
| T5 | 본문 블록 렌더링 `{{ page.body }}` + 블록 템플릿 5개 | 낮음 | ✔ `base/blocks.py:19,36,49,58-67`. 7.4: `w-block-` 접두 클래스 추가(기존 클래스는 유지 예고) — HTML 세부를 기대값으로 삼지 않는다 |
| T6 | 폼 렌더링 · 감사 화면 | 낮음 | ✔ `base/form_page.html:28,45`(`csrf_token`, `help_text|safe`), `base/form_page_landing.html` |

## 4. 프런트
| # | 항목 | 막나 / 깨짐 | 근거 |
|---|---|---|---|
| F1 | jQuery 1.12.4 · bootstrap.js 3.3.7(지원 종료) — ☰ 메뉴 · 드롭다운이 의존 | 안 막음(정적 파일이라 그대로 동작) — **문제 정의상 교체 대상** | ✔ `templates/base.html:42-43`, `static/js/jquery-1.12.4.min.js`, `static/js/bootstrap.min.js`, `includes/header.html:8,23`(`data-toggle="collapse"`), `tags/top_menu.html:7`(`data-toggle="dropdown"`). 교체 범위는 사용자 결정(아래 「결정 필요」) |
| F2 | html5shiv · respond.js(IE8용) | 안 막음 | ✔ `includes/head.html:43-47`, `static/js/html5shiv.min.js`, `respond.min.js` |
| F3 | FontAwesome 4 아이콘 | P4 · T2에 묶임 | ✔ `includes/footer.html:9-27`, `tags/breadcrumbs.html:11` |
| F4 | Bootstrap 3 CSS 클래스 구조(`col-xs-*`, `navbar-toggle` 등) | 교체 방식에 따라 템플릿 전체 영향 | ✔ 템플릿 전반. Bootstrap 5 이관은 v4→v5 문서만 확인(3→4 문서 미확인) — **추측** |

## 5. 데이터
| # | 항목 | 막나 / 깨짐 | 근거 |
|---|---|---|---|
| D1 | StreamField 7개 본문의 JSON 전환(C3) | **데이터 손상 위험 — 가장 큼.** 모든 본문 화면 | ✔ 위 C3. 페이지 31개 · 이미지 37개가 기준(`check_setup.py` 출력). 전환 전 DB 백업 필수(`..\bakerydemodb.before`) |
| D2 | 검색어 기록(`wagtailsearch` → `search_promotions`) | 깨짐: 기록 보존 | ✔ 5.0 노트: 명령 `copy_daily_hits_from_wagtailsearch`가 있다. 화면에는 안 보이는 데이터 |
| D3 | 검색 색인 재생성 | 올린 뒤 필요 | ✔ `base/management/commands/load_initial_data.py`가 `update_index`를 호출하는 점으로 미루어 **추측**: 올린 뒤 색인 갱신이 필요하고 검색 결과의 기반이 됨 |
| D4 | 예제 데이터 픽스처 `base/fixtures/bakerydemo.json` | 깨짐 가능: 테스트 데이터 | ✔ `load_initial_data.py:27-48`가 `loaddata`로 읽음. **추측**: 텍스트 StreamField 값이 JSONField로 바뀐 모델에서 로드되는지 — 확인 방법: 새 판에서 `loaddata`(테스트 DB) |
| D5 | 마이그레이션 | 막음(C1) | ✔ 20개 파일(`find`), 8개가 `wagtail.core` import |
| D6 | 자동 테스트 | 0개 | ✔ `find . -name "test*.py"` 결과 없음 |

## 6. 지킬 기능(`notes/keep.md`)별 위험
| 기능 | 위험 | 해당 행 |
|---|---|---|
| 메뉴(홈 · 위 메뉴 · active · ☰ · 드롭다운) | 높음 | T1 · T2 · F1(JS) · C1 |
| 블로그(순서 · 태그 · 상세) | 중간 | C10 · C3(본문) · T1 |
| 빵(목록 · 원산지 · 종류 · 쪽 나누기) | 낮음~중간 | C3 · T1 |
| 매장(영업시간 · 상태 문구) | 낮음 | C3 · 시각 의존(테스트에서 시각 고정) |
| 검색 | **높음** | C5 · C7 · D3 |
| 문의(감사 화면) | 중간 | C9 |
| 외부 연동 API | 중간 | C11 · C12 |
| 데이터(페이지 · 이미지 수) | **높음** | C3 · D1 · D2 |
| 갤러리 · About · 홈 본문 | 낮음~중간 | C3 · T1 · T5 |

## 7. 결정이 필요한 것 (사용자)
1. **`modeladmin`**: 외부 패키지 `wagtail-modeladmin`을 쓸지, 관리 메뉴 등록(`base/wagtail_hooks.py`)을 빼고 앱만 띄울지. `/admin/`은 범위 밖이므로 후자가 단순하다.
2. **프런트 교체 범위**: 문제 정의 「지원 끝난 프런트」를 풀려면 ① jQuery만 3.x로 올리고 Bootstrap 3 유지(변경 작음, **추측**: 3.4.1 JS는 jQuery 3과 동작) ② Bootstrap 5로 이관(템플릿 전체 영향, 화면 모양 변경 위험). 「유저 기능 그대로」 · 「화면이 원본과 같다」에는 ①이 안전하다. 완료 조건 4항목에는 프런트 판 번호가 없다.
3. **`wagtailfontawesome`**: P4가 설치 · 기동에서 실패하면 교체 · 제거 · 직접 유지 중 선택(교안 「막힐 때」).

## 출처
- Wagtail 노트: `https://docs.wagtail.org/en/stable/releases/{3.0, 4.0, 5.0, 5.2, 6.0, 6.2, 7.0, 7.4, 8.0, 8.1}.html` · 업그레이드 `.../releases/upgrading.html`
- Django 6.0: `https://docs.djangoproject.com/en/6.0/releases/6.0/`
- PyPI 메타: `https://pypi.org/pypi/{wagtail, wagtailfontawesome, django-debug-toolbar, django-dotenv, Pillow}/json`
- 풀이 시험: `py -3.12 ..\setup\kituv.py pip compile …` (설치 안 함)
- 코드: 저장소 `bakerydemo/` 전체(위 파일:줄)
