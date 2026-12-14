"""기능–코드–테스트 매핑을 기계로 읽는 도구(순수 파이썬, Django 불필요).

`@covers(...)` 데코레이터를 `ast`로 읽어 테스트 목록을 만들고, `notes/FEATURE_CHECKLIST.md` · `notes/FEATURE_MAP.md`를 파싱한다.
`tests/test_ids.py`(하네스 검사)와 매핑 생성 스크립트가 같이 쓴다(notes/TEST_STANDARD.md §4 · §7).
"""
import ast
import re
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
CHECKLIST = ROOT / "notes" / "FEATURE_CHECKLIST.md"
FEATURE_MAP = ROOT / "notes" / "FEATURE_MAP.md"

DOMAINS = {"MENU", "BLOG", "BREAD", "LOCATION", "SEARCH", "CONTACT", "API", "DATA", "COMMON"}
FEATURE_ID = re.compile(r"^F-([A-Z]+)-(\d{3})$")
TEST_ID = re.compile(r"^T-([A-Z]+)-(\d{3})-(FUNC|INT|REG|PERF)-(\d{3})$")


def collect_tests():
    """모든 테스트 메서드: [{file, cls, name, features, test_id, quirk}] (covers 데코레이터가 없으면 features가 빈 목록)."""
    found = []
    for path in sorted(TESTS_DIR.glob("test_*.py")):
        if path.name == "test_ids.py":
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for cls in (n for n in tree.body if isinstance(n, ast.ClassDef)):
            for fn in (n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test")):
                info = {"file": path.name, "cls": cls.name, "name": fn.name, "features": [], "test_id": None, "quirk": False}
                for dec in fn.decorator_list:
                    if isinstance(dec, ast.Call) and getattr(dec.func, "id", None) == "covers":
                        info["features"] = [a.value for a in dec.args if isinstance(a, ast.Constant)]
                        keywords = {k.arg: k.value.value for k in dec.keywords if isinstance(k.value, ast.Constant)}
                        info["test_id"] = keywords.get("test_id")
                        info["quirk"] = bool(keywords.get("quirk"))
                found.append(info)
    return found


def checklist_features():
    """FEATURE_CHECKLIST.md의 기능 명세 표 첫 열: {기능 ID: 기능명}."""
    features = {}
    for line in CHECKLIST.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\| (F-[A-Z]+-\d{3}) \| ([^|]+) \|", line)
        if match:
            features[match.group(1)] = match.group(2).strip()
    return features


def map_rows():
    """FEATURE_MAP.md의 기능 행: {기능 ID: {"tests": {T-ID, ...}, "code": 문자열}} (파일이 없으면 None)."""
    if not FEATURE_MAP.is_file():
        return None
    rows = {}
    for line in FEATURE_MAP.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\| (F-[A-Z]+-\d{3}) \|(.*)$", line)
        if match:
            cells = [c.strip() for c in match.group(2).split("|")]
            rows[match.group(1)] = {"tests": set(re.findall(r"T-[A-Z]+-\d{3}-[A-Z]+-\d{3}", line)), "code": cells[1] if len(cells) > 1 else ""}
    return rows
