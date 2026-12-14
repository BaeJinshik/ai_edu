# 검증 기준 (CONTRACT) — 올리기가 「됐다」의 뜻

이 문서는 사용자가 읽고 확정한다. 베이스라인 뒤에는 「변경 이력」 절만 고친다. 규칙은 `CLAUDE.md`, 검사는 `harness/check.py`가 한다.

## 1. 목표 (끝나면 참인 것 — 판 번호로)
| 항목 | 값 | 확인 |
|---|---|---|
| Python | 3.12 | `.venv312\Scripts\python.exe --version` |
| Django | 6.x | `check.py target`의 「Django 6」 줄 |
| Wagtail | 8.1 | `check.py target`의 「Wagtail 8.1」 줄 |

## 2. 유지할 기능
- 기초 목록: `notes/request.md`의 여덟 줄.
- 상세 목록(기능 ID · 입력 · 기대 결과 · 데이터): `notes/FEATURE_CHECKLIST.md` — 3단계에서 만든다. 만들어지면 이 절은 그 파일을 가리키는 한 줄로 바꾼다.
- 기대값 출처: 태그 `legacy-start` + `.venv`가 실제로 낸 출력(「지금 동작」). 원본의 버그도 지키고 표시만 한다.

## 3. 완료 기준 (내가 돌릴 명령과 기대하는 결과)
| # | 완료 조건 | 명령 (저장소 맨 위, PowerShell) | 기대하는 결과 |
|---|---|---|---|
| 1 | 하네스가 갖춰졌다 · 불변 조건이 지켜졌다 | `py -3.12 harness\check.py` | 끝줄 `[점검] … 실패 0` (「아직」은 그 단계가 오기 전이라 허용) |
| 2 | 목표 판으로 돈다 · 기능 중심 테스트가 모두 통과하고 수가 줄지 않았다 | `py -3.12 harness\check.py target` | 「Python 3.12」 「Wagtail 8.1」 「Django 6」 「테스트 통과 · 수 유지」 모두 통과, 실패 0 |
| 3 | 외부 연동 API 응답과 DB의 페이지 · 이미지 수가 그대로다 | 기능 중심 테스트에 포함 (`tests/`) | 테스트 통과 |
| 4 | 화면이 원본과 같다 | 서버 두 대(원본 8040 · 새 판 8041)로 `notes/request.md`의 화면을 사람이 비교 | 사람이 확인 |
| 5 | 기준점과 올린 결과가 커밋되어 있다 | `git log --oneline` · `git status` | 태그 `baseline` 포함 커밋, 남은 변경 없음 |

- 「됐다」는 위 명령의 출력으로만 말한다. 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 4. 불변 조건 (`check.py`가 자동 판정)
| 조건 | 판정 방법 | 시작 시점 |
|---|---|---|
| 태그 `legacy-start`가 `e6ce35a651f0`을 가리킨다 | `git rev-parse legacy-start` | 지금 |
| 원본 `.venv`의 판 목록이 `..\setup\lock-2022.txt`와 같다 | `kituv.py pip list -p .venv --format freeze` 비교 | 지금 |
| 기대값(`tests/expected/`)이 바뀌지 않았다 | `git diff <baseline> -- tests/expected` 가 비어 있다 | 태그 `baseline`을 단 뒤 |
| 테스트와 `harness/check.py`가 바뀌지 않았다 | `git diff <baseline> -- tests harness/check.py` 가 비어 있다 | 태그 `baseline`을 단 뒤 |
| 테스트 수가 기준보다 줄지 않았다 | `tests/expected/test_count.txt`(베이스라인 때 한 번 기록) | 태그 `baseline`을 단 뒤 |

## 5. 변경 범위
| 구분 | 경로 | 규칙 |
|---|---|---|
| 고쳐도 된다 | `bakerydemo/`(앱 코드 · 템플릿 · 정적 파일) , `requirements/` | 수정 단계의 「바꿀 파일」만, 고치기 전에 묻는다(requirements는 ask) |
| 쓴다 | `notes/` | 묻지 않고 쓴다 |
| 만든 뒤 고치지 않는다 | `tests/` · `tests/expected/` · `harness/check.py` | 베이스라인 뒤 불변(위 4절이 판정) |
| 절대 바꾸지 않는다 | `.venv/` · 태그 `legacy-start` · `/admin/` 범위 | — |
| 승인된 단계에서만 | `bakerydemodb` | 테스트 통과 · 백업 · 사용자 승인 뒤 |

## 6. 베이스라인 만들 때의 절차 (한 번)
1. 사용자가 `.claude/settings.json`의 deny `Edit(/tests/expected/**)` 한 줄을 잠시 뺀다.
2. 테스트 스킬이 기대값을 `tests/expected/`에 쓰고 기준 테스트 수를 `tests/expected/test_count.txt`에 적는다.
3. 사용자가 deny 한 줄을 되돌리고, 테스트 · 기대값을 커밋하고 태그 `baseline`을 단다.
4. `py -3.12 harness\check.py`에서 「기대값 불변」 줄이 「통과」로 바뀌는지 확인한다.

## 7. 변경 이력
- v0.1 초안.
- v0.2 (2026-12-14, 사용자 승인): 새 판이 **원본 검색의 ID 충돌 버그**(이미지 색인 항목이 같은 pk의 빵 페이지로 잘못 반환 — Bagel · Arepa)를 고쳐 테스트 5개가 실패했다. 기대값을 지우는 대신 「알려진 거짓 일치만 제외하고 비교」하도록 `tests/test_search.py` · `tests/test_api.py`를 고쳐 **원본(`baseline` 커밋)과 새 판 양쪽에서 105개 통과**를 확인했다. 기준점을 **`baseline-2`**로 새로 달고 `harness/check.py`의 `BASE_TAG`를 바꿨다. 원래 기준점 `baseline`(`1f4cdf5`)은 보존한다. `tests/expected/`는 바뀌지 않았다.
