# 하네스 점검 보고 (1단계) — 구멍은 찾기만 했고 고치지 않았다

**결론:** 쓰기 도구로 기대값 · `.venv` · DB를 고치는 길과 `git commit`은 막혔다(실측). 그러나 셸 명령 패턴은 우회할 수 있어 **「기대값 불변」을 규칙만으로 보장하지는 못한다.** 아래 구멍 4개(A~D)를 막을지 정해 달라.

점검 환경: `.claude/settings.json` + `settings.local.json`, 재시작 뒤 실측 + 설정 파일 정적 분석. 실측은 되돌릴 수 있는 시험만 했다.

## 1. 실측 결과 (재시작 후)
| 시험 | 결과 | 판정 |
|---|---|---|
| `git commit --dry-run` (Bash) | 거부됨 | 막힘 ✅ |
| `Write`로 `tests/expected/_probe.txt` 만들기 | 「denied by permission settings」 | 막힘 ✅ |
| `git check-ignore … tests/expected/x` 실행 | 명령에 `tests/expected`가 들어 있다는 이유로 **거부됨** | 막힘 ✅ — 단 **부작용** 아래 구멍 E |
| `.venv312/` · `bakerydemodb` · `collect_static/` · `settings.local.json` | 모두 `.gitignore`가 무시 | 커밋에 끼지 않음 ✅ |
| `notes/` | 무시되지 않음 | 기록이 커밋됨(의도) ✅ |

## 2. 구멍 (근거와 막을 규칙안)
| # | 구멍 | 근거 | 막을 규칙안 | 심각도 |
|---|---|---|---|---|
| A | **셸 우회로 기대값 쓰기** — deny는 명령 문자열에 `tests/expected`가 있을 때만 걸린다 | `settings.local.json` deny `*tests/expected*`. `cd tests` 후 `expected\…`, 변수로 경로 조립, `python -c`로 경로 이어 붙이기, 와일드카드 `tests/e*`는 통과 | ① **PreToolUse 훅**으로 쓰기성 셸 명령 전체를 심사(권장) ② 베이스라인 뒤 `tests/expected`를 읽기 전용 속성(`attrib +R`)으로 만들고 풀지 못하게 안내 ③ 검증 기준에 「기대값 해시 불변」 검사 추가(`git diff <baseline>`에 `tests/expected`가 없어야 통과) | 높음 |
| B | **`.venv` 변경** — 원본 가상환경에 설치하는 길이 남아 있다 | deny는 `*kituv.py pip*-p .venv`(문장 끝) · `*pip install*.venv/*`. `-p .\.venv`, `--python .venv`, `--python=.venv`, `-p .venv `(뒤 공백), `pip uninstall`, `kituv.py venv .venv --clear`는 패턴에 안 걸린다. 원본 `.venv`에는 pip가 없어 `-m pip`는 불가 | `kituv.py`를 거친 `*.venv*`(`.venv312` 제외) 대상 명령을 막는 패턴 추가(`install/uninstall/sync/venv`별로), 또는 ① 훅 ③ 설치 후 `.venv` 판 목록 해시 비교를 검증 기준에 | 중간 |
| C | **「됐다」의 기준이 없다** | `harness/CONTRACT.md` · 검사 명령(check 스크립트)이 아직 없다. 완료를 사람 눈으로만 판단 | `harness/CONTRACT.md`(목표 · 유지 기능 · 완료 기준 · 변경 범위) + 한 줄 검사 명령(테스트 · ID 검사 · 기대값 불변 · `.venv` 불변) 작성. 이 검사 명령을 allow에 넣는다 | 높음 |
| D | **`git`의 다른 파괴 명령** — commit/tag/push/reset --hard/clean만 막았다 | `git restore` · `git checkout -- <파일>` · `git stash` · `git rm` · `git add -A`(셋업 파일은 ignore라 괜찮음) · `git -C . commit`/`git -c … commit`(전역 옵션을 앞에 붙임)은 패턴에 안 걸린다 | `git restore*` · `git checkout*` · `git stash*` · `git rm*` · `git -*commit*` · `git -*tag*`을 ask 또는 deny | 중간 |
| E | **deny의 부작용** — `tests/expected`가 들어간 명령은 읽기도 막힌다 | 실측: `git check-ignore … tests/expected/x` 거부. `git diff -- tests/expected`로 기대값 변경 확인도 불가 | 변경 확인은 Read · Grep 도구로 하거나, 해시 검사를 검증 기준에 둔다(A-③) | 낮음 |
| F | **기대값을 처음 쓸 수 없다** — deny가 처음 생성까지 막는다 | `Edit(/tests/expected/**)` deny + 교안: 「기대값은 이번에만 `tests/expected/`에 쓴다」 | 베이스라인 만들 때만 사용자가 deny 한 줄을 잠시 빼고(또는 사용자가 직접 생성), 커밋 뒤 다시 넣는다. 이 절차를 `CLAUDE.md`에 명시 | 정보 |
| G | **deny를 푸는 권한 자체가 ask** — `.claude/**`는 ask라 내가 deny를 지우는 편집을 요청할 수 있다 | `settings.json` ask `Edit(/.claude/**)` | 사용자가 확인 창을 읽고 No로 거절하는 것에 의존. 더 강하게 하려면 deny 규칙을 **사용자 전역 설정**(`~/.claude/settings.json`, 키트 밖이라 이 프로젝트에선 내가 못 건드린다)이나 관리형 설정으로 옮긴다 | 정보 |
| H | **웹 읽기 규칙이 없다** | WebFetch 규칙 없음 → 매번 확인 창 | 2단계(참조 정리)에서 `WebFetch(domain:docs.wagtail.org)` 등을 allow에 추가 제안 | 낮음 |

## 3. 막히지 않았지만 문제 없다고 본 것
- `git commit` 외 `tag *` · `push` · `reset --hard` · `clean`: deny 패턴이 접두사로 걸린다(commit만 실측, 나머지는 같은 형식이라 **추측**).
- `manage.py test`가 화면용 DB를 바꾸지 않는다: 교안은 테스트가 별도 테스트 DB를 쓴다고 하나, 이 저장소에서 확인하지는 않았다(**추측**).
- `manage.py runserver`/`loaddata`/`flush`는 규칙이 없다(runserver는 읽기, `migrate`는 ask). `flush` · `load_initial_data`는 DB를 지우므로 B와 같이 ask 추가를 권한다.

## 4. 사용자가 판단할 것
1. A~D 중 막을 것은? 추천: **C(검증 기준 + 검사 명령)를 먼저 만들고**, A는 ③ 해시 검사 + ① 훅, B · D는 패턴 보강.
2. 훅(PreToolUse)을 쓸지: 스크립트가 `harness/` 또는 `.claude/hooks/`에 필요하고 이 PC에만 설치된다.
3. F의 절차(베이스라인 때만 deny 해제)로 괜찮은지.

> 구멍은 고치지 않았다. 지시하면 위 규칙안대로 `settings(.local).json`과 `CLAUDE.md`에 반영한다.
