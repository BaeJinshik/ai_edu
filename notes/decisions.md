# 결정 기록 — 사용자가 내린 판단과 까닭

형식: `날짜 · 결정 · 까닭 · 근거`

- 2026-12-14 · **한 번에 올린다. 막히면 사용자에게 문의한다** · 교안 챌린지의 접근을 유지한다. 공식 문서는 한 판씩을 권하고 Wagtail 2.16(Python ≤3.10)과 8.1(Python ≥3.11) 사이에 직접 건널 짝이 없어 막힐 가능성이 크므로, 막힌 지점에서 멈추고 사용자가 단계적 전환 여부를 정한다 · `notes/REFERENCES.md` §1
- 2026-12-14 · **Django는 6.0** · 요청서의 「Django 6」에 가깝고 Wagtail 8.1 · django-debug-toolbar 8.0.0 모두 지원한다 · `notes/REFERENCES.md` §1
- 2026-12-14 · **MCP는 추천대로**: 지금은 설치하지 않는다. ☰ 메뉴 등 브라우저 동작 확인은 먼저 이 세션의 브라우저 도구(Claude in Chrome · 내장 브라우저)로 하고, 부족할 때만 Playwright MCP를 검토한다. Context7 · wagtail-mcp는 쓰지 않는다 · 공식 URL을 직접 읽으면 같은 근거를 얻고, wagtail-mcp는 v3 API 프로토타입이다 · `notes/REFERENCES.md` §3
- 2026-12-14 · **웹 허용 목록을 settings에 둔다** · 매 참조마다 확인 창이 뜨지 않게. 허용 도메인은 `.claude/settings.json`의 `WebFetch(domain:…)` 참고
- 2026-12-14 · **기대값 기록을 위해 `.claude/settings.json`의 deny `Edit(/tests/expected/**)`을 Claude가 잠시 빼는 것을 사용자가 명시적으로 허용** (「(b)」). 기록 · 전체 통과 확인 · 커밋 뒤 즉시 복구한다 · `harness/CONTRACT.md` 6절. 이전 시도는 사용자 허용 전이라 자동 승인 검사가 막았고, 복구 후 중단했다
- 2026-12-14 · **커밋과 `baseline` 태그는 Claude가 한다**(사용자 지시). 태그 deny는 태그를 다는 동안만 잠시 빼고 곧바로 복구한다. push는 하지 않는다
- 2026-12-14 · **ROADMAP §2 결정 3건을 추천안으로 진행**: ① `modeladmin` 관리 메뉴 등록 제거 ② jQuery 3 + Bootstrap 3.4.x 유지 ③ `wagtailfontawesome`은 먼저 그대로 시도(실패하면 문의). 단계 3의 실제 DB 마이그레이션은 복사본 시험이 통과한 뒤 별도 승인
- 2026-12-14 · **`wagtailfontawesome` 패키지를 빼고 프로젝트 안에서 대신 제공**(결정 ③ 「먼저 그대로 시도」의 결과 보고): 패키지(1.2.1, 2020-01)를 그대로 설치하면 ① `pkg_resources`(setuptools)가 없어 import 실패 ② setuptools 81을 더하면 관리 화면용 `wagtail_hooks.py`가 Wagtail 2.0 이전 경로(`wagtail.wagtailcore`)를 import해 실패. 유저 화면이 쓰는 것은 `{% fontawesome_css %}` 태그와 정적 CSS · 글꼴(FontAwesome 4.7.0, 글꼴 SIL OFL 1.1 · CSS MIT)뿐이라, 같은 이름의 태그(`bakerydemo/base/templatetags/wagtailfontawesome.py`)와 같은 URL의 정적 파일(`bakerydemo/static/wagtailfontawesome/`)을 프로젝트에 둠. 출력 `<link>`는 패키지와 같다. `requirements/base.txt`에서 패키지를 뺌. 이 선택(= 「직접 유지」)을 바꾸고 싶으면 알려 달라 · 리뷰 `notes/REVIEW_LOG.md` 단계 2
- 2026-12-14 · **프런트 JS 교체 출처 기록**(결정 ② 추천안 진행): jQuery **3.7.1** = Python 패키지 `rest_framework` 안의 공식 배포본(`rest_framework/static/rest_framework/js/jquery-3.7.1.min.js`, 헤더 `jQuery v3.7.1 | OpenJS Foundation`, MIT), SHA256 `FC9A93DD241F6B045CBFF0481CF4E1901BECD0E12FB45166A8F17F95823F0B1A`. Bootstrap JS **3.4.1** = `https://cdn.jsdelivr.net/npm/bootstrap@3.4.1/dist/js/bootstrap.min.js`(npm `bootstrap@3.4.1`, MIT, 헤더 `Bootstrap v3.4.1`), SHA256 `9EE2FCFF6709E4D0D24B09CA0FC56AADE12B4961ED9C43FD13B03248BFB57AFE`. 공식 배포 해시와의 대조는 하지 못함(추측 — 필요하면 사용자가 npm 패키지와 비교). Bootstrap CSS 3.3.7은 그대로 둠(화면 모양 불변)
- 2026-12-14 · **대기 중인 사용자 판단 3건**(`notes/report.md` §7): ① 새 판이 원본 검색의 ID 충돌 거짓 일치(Bagel · Arepa)를 고쳐 테스트 5개가 실패 — 기대값 변경 승인 ② 실제 DB 올리기(원본 서버 `runserver 8040`을 끈 뒤) 승인 ③ 브라우저 확인
- 2026-12-14 · **참조 목록(§2)은 변경 없음** · 사용자가 확정 · `notes/REFERENCES.md` §2
