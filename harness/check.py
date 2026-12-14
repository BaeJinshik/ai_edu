"""bakerydemo 현대화 하네스 점검 — 「됐다」를 사람의 눈이 아니라 출력으로 판정한다.

표준 라이브러리만 쓴다. 저장소 맨 위에서 시스템 Python 3.12 이상으로 실행한다(kituv.py가 요구).

    py -3.12 harness\\check.py            # harness + invariants (지금 단계에서 늘 돌린다)
    py -3.12 harness\\check.py target     # 위 + 목표 판 · 테스트 (4부, .venv312가 있어야 한다)

판정: 통과 / 실패 / 아직(그 단계에서 만든다 — 실패 아님). 실패가 하나라도 있으면 종료 코드 1.
이 파일은 베이스라인 뒤에 고치지 않는다(CLAUDE.md · harness/CONTRACT.md).
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT.parent
START_COMMIT = "e6ce35a651f0"   # legacy-start (BUILD.txt)
BASE_TAG = "baseline-2"         # 테스트를 고정한 커밋의 태그. baseline(1f4cdf5)은 원본 출력을 처음 기록한 기준점으로 보존, baseline-2는 검색 거짓 일치 기대값 수정(2026-12-14) 반영
EXPECTED = "tests/expected"
results = []


def say(status, name, detail=""):
    results.append(status)
    print(f"  {status}  {name}" + (f" — {detail}" if detail else ""))


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")


def git(*args):
    return run(["git", *args])


def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_freeze(text):
    pkgs = {}
    for line in text.splitlines():
        line = line.split(";", 1)[0].strip()  # 환경 마커(; sys_platform == 'win32') 제거
        if line and not line.startswith("#") and "==" in line:
            n, v = line.split("==", 1)
            pkgs[norm(n)] = v.strip()
    return pkgs


def check_harness():
    print("[하네스]")
    for rel, why in [("CLAUDE.md", "규칙"), ("harness/CONTRACT.md", "검증 기준"), ("notes/request.md", "요청")]:
        say("통과" if (ROOT / rel).is_file() else "실패", f"{rel} ({why})")
    settings = (ROOT / ".claude/settings.json")
    text = settings.read_text(encoding="utf-8") if settings.is_file() else ""
    for rule in ["Edit(/tests/expected/**)", "Edit(/.venv/**)", "Bash(git tag *)", "Bash(git push*)"]:
        say("통과" if rule in text else "실패", f"deny 규칙 {rule}")
    say("통과" if "Bash(git commit*)" in text else "실패", "commit 규칙 Bash(git commit*) (ask)")
    for skill in ["analyze-cause", "feature-tests", "fix-issue", "review-diff"]:
        say("통과" if (ROOT / f".claude/skills/{skill}/SKILL.md").is_file() else "아직", f"스킬 {skill}", "" if (ROOT / f".claude/skills/{skill}/SKILL.md").is_file() else "그 단계에서 만든다")


def check_invariants():
    print("[불변 조건]")
    r = git("rev-parse", "legacy-start^{commit}")  # 주석(annotated) 태그라 커밋으로 푼다
    ok = r.returncode == 0 and r.stdout.strip().startswith(START_COMMIT)
    say("통과" if ok else "실패", "태그 legacy-start", r.stdout.strip()[:12] if r.returncode == 0 else "태그가 없다")

    lock = parse_freeze((KIT / "setup/lock-2022.txt").read_text(encoding="utf-8"))
    r = run([sys.executable, str(KIT / "setup/kituv.py"), "pip", "list", "-p", ".venv", "--format", "freeze"])
    if r.returncode != 0:
        say("실패", "원본 .venv 판 목록", "kituv.py pip list 실패: " + (r.stderr.strip().splitlines() or ["?"])[-1])
    else:
        cur = parse_freeze(r.stdout)
        diff = sorted(k for k in set(lock) | set(cur) if lock.get(k) != cur.get(k))
        say("통과" if not diff else "실패", "원본 .venv = lock-2022.txt", f"{len(cur)}개 일치" if not diff else "다른 패키지: " + ", ".join(diff[:8]))

    r = git("rev-parse", "--verify", "--quiet", BASE_TAG)
    if r.returncode != 0:
        for n in ["기대값 불변 (tests/expected)", "테스트 · 검사 도구 불변 (tests, harness/*.py)"]:
            say("아직", n, f"태그 {BASE_TAG}가 없다 — 테스트를 고정하고 사용자가 단 뒤 판정")
        return
    d = git("diff", "--name-only", BASE_TAG, "--", EXPECTED)
    changed = [x for x in d.stdout.split() if x]
    say("통과" if d.returncode == 0 and not changed else "실패", "기대값 불변 (tests/expected)", "변경 없음" if not changed else "바뀐 파일: " + ", ".join(changed[:5]))
    d = git("diff", "--name-only", BASE_TAG, "--", "tests", "harness/check.py")
    changed = [x for x in d.stdout.split() if x]
    say("통과" if d.returncode == 0 and not changed else "실패", "테스트 · 검사 도구 불변", "변경 없음" if not changed else "바뀐 파일: " + ", ".join(changed[:5]))


def check_target():
    print("[목표 판]")
    py = ROOT / ".venv312/Scripts/python.exe"
    if not py.is_file():
        for n in ["Python 3.12", "Wagtail 8.1", "Django 6", "테스트 통과 · 수 유지"]:
            say("아직", n, ".venv312가 없다 — 4부에서 만든다")
        return
    r = run([str(py), "--version"])
    say("통과" if r.stdout.strip().startswith("Python 3.12") else "실패", "Python 3.12", r.stdout.strip() or r.stderr.strip())
    r = run([str(py), "-m", "pip", "show", "wagtail", "django"])
    vers = dict(zip(re.findall(r"^Name: (\S+)", r.stdout, re.M), re.findall(r"^Version: (\S+)", r.stdout, re.M)))
    w, d = vers.get("wagtail", "없음"), vers.get("Django", vers.get("django", "없음"))
    say("통과" if w.startswith("8.1") else "실패", "Wagtail 8.1", w)
    say("통과" if d.startswith("6.") else "실패", "Django 6", d)
    r = run([str(py), "manage.py", "test"])
    tail = (r.stderr + r.stdout)
    m = re.search(r"Ran (\d+) tests?", tail)
    ran = int(m.group(1)) if m else 0
    cnt_file = ROOT / EXPECTED / "test_count.txt"
    floor = int(cnt_file.read_text().strip()) if cnt_file.is_file() else None
    ok = r.returncode == 0 and ran > 0
    if floor is None:
        say("통과" if ok else "실패", "테스트 통과", f"{ran}개 (기준 수 파일 tests/expected/test_count.txt가 아직 없다)")
    else:
        say("통과" if ok and ran >= floor else "실패", "테스트 통과 · 수 유지", f"{ran}개 / 기준 {floor}개")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    check_harness()
    check_invariants()
    if mode == "target":
        check_target()
    print(f"\n[점검] 통과 {results.count('통과')} · 실패 {results.count('실패')} · 아직 {results.count('아직')} (아직 = 그 단계에서 만든다)")
    return 1 if "실패" in results else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.exit(main())
