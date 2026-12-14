# REVIEW_LOG — 단계별 실행 · 검증 · 리뷰 누적 기록

`notes/ROADMAP.md` §6의 양식으로 단계마다 이어 적는다. 필수 수정이 없고 단계의 완료 조건을 채운 뒤에만 다음 단계로 간다. 파일은 `review-diff` 결과를 `fix-issue`가 이어 적는다(리뷰어는 파일을 고치지 않는다).

## 선행 조건 — 기준점 (2026-12-14)
| 항목 | 값 |
|---|---|
| 기준점 | 커밋 `1f4cdf5`, 태그 `baseline`(주석 태그) |
| 원본 검증 | `manage.py test tests` → `Ran 105 tests … OK` 두 번 연속(원본 `.venv`: Python 3.10 · Django 4.0.10 · Wagtail 2.16.3) |
| 기록한 기대값 | `tests/expected/s0_api.json`(40,524B) · `s0_pages.json`(48,112B) · `test_count.txt`(105) |
| 하네스 점검 | `check.py` 통과 16 · 실패 0 · 아직 0 |
| DB 백업 | `bakerydemodb.before`(저장소 안, git 무시) — `integrity_check ok`, 페이지 31 · 이미지 37 · 문의 1. 세션이 저장소 밖에는 쓸 수 없어 `..\` 대신 저장소 안에 둠 |
| 주의 | 사용자가 켜 둔 원본 서버(`runserver 8040`)가 `bakerydemodb`를 잡고 있음 → 단계 3의 실제 DB 마이그레이션 전에 서버를 꺼야 함 |
| 임시 권한 | `.claude/settings.local.json`: 앱 코드 · `requirements/` 쓰기 허용, **`tests/` 전체 · `harness/check.py` 쓰기 차단**(수정 단계 동안) |

## 단계 1 — 환경 · 의존성 (PR-1) — 2026-12-14
| 항목 | 값 |
|---|---|
| 바뀐 파일 | `requirements/base.txt`(Django `>=6.0,<6.1` · wagtail `>=8.1,<8.2` · wagtailfontawesome `>=1.2.1` · django-debug-toolbar `>=8.0,<9`), `.gitignore`(백업 무시), 새 `.venv312/`(git 무시) |
| 실행한 명령 | `kituv.py pip install -p .venv312 -r requirements\base.txt` → 42개 설치 / `kituv.py pip check -p .venv312` → `All installed packages are compatible` / `check.py target` |
| 결과 | Django 6.0.11 · Wagtail 8.1 · Pillow 13.0.0 · django-debug-toolbar 8.0.0 · wagtailfontawesome 1.2.1. 설치 목록은 `gap.md`의 풀이 시험과 같음. `check.py target`: 판 3줄 통과, 「테스트 통과 · 수 유지」는 0개/기준 105개로 실패(코드 이관 전이라 예상) |
| 완료 조건 | `pip check` 충돌 없음 ✔ · 판 3줄 ✔ · 원본 `.venv` 불변 ✔ |
| 기능 보존 | 해당 없음(아직 실행 불가) |
| 리뷰 | 변경이 요구 파일 3줄이라 본 대화에서 직접 확인함(독립 리뷰 아님). `git diff`: `requirements/base.txt` 외 앱 코드 변경 없음, `tests/` · `tests/expected/` 불변(`check.py` 통과) |
| 잔여 위험 | `wagtailfontawesome` 1.2.1의 Wagtail 8.1 동작은 단계 2~4에서 확인 |
