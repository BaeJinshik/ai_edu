"""화면 · API 스냅샷 — 원본이 낸 출력을 한 번 기록(capture_expected)하고 이후 같은 코드로 비교한다.

기록과 비교가 같은 함수를 쓰므로 정규화 방식이 어긋나지 않는다(notes/TEST_STANDARD.md §5).
`tests/expected/`는 베이스라인 뒤 불변이다. 비교 대상은 사용자가 보는 글자 · 순서 · 개수 · JSON 항목 이름과 값이다.
"""
import json
from datetime import datetime
from pathlib import Path

from tests.base import frozen_now
from tests.compat import Page
from tests.helpers import SITE_HOST, body_class, breadcrumb, main_text, menu_items, page_title, soup_of

EXPECTED_DIR = Path(__file__).resolve().parent / "expected"
SNAPSHOT_NOW = datetime(2026, 12, 14, 12, 0, 0)  # 월요일 정오 — 매장 영업 상태 문구를 고정한다


def norm_json(value):
    """JSON 안의 사이트 호스트(환경에 묶인 값)를 {SITE}로 바꾼다."""
    if isinstance(value, dict):
        return {k: norm_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [norm_json(v) for v in value]
    if isinstance(value, str):
        return SITE_HOST.sub("{SITE}", value)
    return value


def api_get(client, path):
    response = client.get(path)
    try:
        body = json.loads(response.content.decode("utf-8"))
    except ValueError:
        body = response.content.decode("utf-8")[:80]
    return {"status": response.status_code, "body": norm_json(body)}


def snapshot_api(client):
    """외부 연동 API의 응답 전체: 페이지 목록 · 페이지 30개의 상세 · 이미지 목록 · 문서 목록."""
    result = {}
    ids = []
    for path in ("/api/v2/pages/?limit=20", "/api/v2/pages/?limit=20&offset=20"):
        result[path] = api_get(client, path)
        ids += [item["id"] for item in result[path]["body"]["items"]]
    for page_id in ids:
        path = "/api/v2/pages/%s/" % page_id
        result[path] = api_get(client, path)
    for path in ("/api/v2/images/?limit=20", "/api/v2/images/?limit=20&offset=20", "/api/v2/images/8/", "/api/v2/documents/"):
        result[path] = api_get(client, path)
    return result


def snapshot_pages(client):
    """공개된 모든 페이지의 화면: 상태 · <title> · body 클래스 · 메뉴 · 경로 · main 영역의 글자."""
    result = {}
    with frozen_now(SNAPSHOT_NOW):
        for page in Page.objects.live().exclude(depth=1).order_by("path"):
            response = client.get(page.url)
            soup = soup_of(response)
            result[page.url] = {
                "status": response.status_code,
                "title": page_title(soup),
                "body_class": body_class(soup),
                "menu": [[m["name"], m["href"], m["active"]] for m in menu_items(soup)],  # JSON 왕복 뒤에도 같도록 리스트
                "breadcrumb": breadcrumb(soup),
                "main": main_text(soup),
            }
    return result


def write(name, data):
    EXPECTED_DIR.mkdir(exist_ok=True)
    (EXPECTED_DIR / name).write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def expected(name):
    path = EXPECTED_DIR / name
    if not path.is_file():
        raise AssertionError("기대값 파일이 없다: tests/expected/%s — 베이스라인 때 capture_expected로 한 번 기록한다(harness/CONTRACT.md 6절)" % name)
    return json.loads(path.read_text(encoding="utf-8"))
