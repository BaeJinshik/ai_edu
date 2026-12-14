"""공통 검증 도구 — 사용자가 보는 결과(글자 · 순서 · 링크 · 개수)만 꺼내고 정규화한다(notes/TEST_STANDARD.md §3-3b).

HTML 문자열을 직접 비교하지 않는다. 추출 함수는 도메인별로 한 번만 정의하고 모든 테스트가 재사용한다.
"""
import json
import re

from bs4 import BeautifulSoup

SITE_HOST = re.compile(r"https?://127\.0\.0\.1:8000|https?://testserver")


def soup_of(response):
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def get_soup(client, url, status=200, **kwargs):
    """GET 요청 → (상태를 확인한) BeautifulSoup. 상태가 다르면 단언 실패 메시지에 주소를 넣는다."""
    response = client.get(url, **kwargs)
    assert response.status_code == status, "%s -> %s (기대 %s)" % (url, response.status_code, status)
    return soup_of(response)


def norm(text):
    """공백을 접고 사이트 호스트를 {SITE}로 바꾼다."""
    return SITE_HOST.sub("{SITE}", " ".join((text or "").split()))


def text_of(node):
    return norm(node.get_text(" ")) if node is not None else ""


def page_title(soup):
    return text_of(soup.title)


def body_class(soup):
    return " ".join(soup.body.get("class", [])) if soup.body else ""


def menu_items(soup):
    """위 메뉴: [{name, href, active, submenu: [(이름, 링크)]}]."""
    items = []
    for li in soup.select("ul.nav.nav-pills > li.presentation"):
        classes = li.get("class", [])
        first = li.find("a")
        name = "".join(first.find_all(string=True, recursive=False)).strip() if first else ""
        submenu = [(text_of(a), a.get("href")) for a in li.select("ul.dropdown-menu li a")]
        items.append({"name": name, "href": first.get("href") if first else None,
                      "active": "active" in classes, "has_submenu": "has-submenu" in classes, "submenu": submenu})
    return items


def breadcrumb(soup):
    return [text_of(li) for li in soup.select("ol.breadcrumb > li")]


def blog_list(soup):
    """블로그 목록: [{title, intro, footer}]."""
    rows = []
    for li in soup.select("li.blog-list-item"):
        rows.append({"title": text_of(li.select_one("h2.blog-list-title")),
                     "intro": text_of(li.select_one("div.text p")),
                     "footer": text_of(li.select_one("div.footer"))})
    return rows


def blog_tags(soup):
    return [(text_of(a), a.get("href")) for a in soup.select("ul.blog-tags li a")]


def tag_heading(soup):
    node = soup.select_one("p span.outline")
    return text_of(node.parent) if node is not None else ""


def bread_items(soup):
    """빵 목록: [{title, meta:[...]}]."""
    return [{"title": text_of(a.find("h2")), "meta": [text_of(li) for li in a.select("ul.bread-meta li")]}
            for a in soup.select("a.bread-list-item")]


def bread_detail_meta(soup):
    return {text_of(li.find("h4")): [text_of(x) for x in (li.select("ul li") or [li.find("p")])]
            for li in soup.select("ul.bread-meta > li") if li.find("h4")}


def location_list(soup):
    return [{"title": text_of(d.select_one("span.title")), "address": text_of(d.find("address")),
             "map": (d.select_one("a.btn") or {}).get("href")} for d in soup.select("div.location-list-item")]


def location_hours(soup):
    """영업시간 표: [(요일, 시간 문구)] — 휴무 행은 ('SUN', 'Closed')."""
    return [(text_of(t.select_one("span.day")), text_of(t.select_one("span.hours"))) for t in soup.select("time.location-time")]


def location_status(soup):
    return text_of(soup.select_one("p.stand-first"))


def search_results(soup):
    """검색 결과: [(라벨, 제목, 링크)]."""
    rows = []
    for h4 in soup.select("div.col-md-8 ul li h4"):
        label = "".join(h4.find_all(string=True, recursive=False)).strip()
        link = h4.find("a")
        rows.append((label, text_of(link), link.get("href") if link else None))
    return rows


def search_message(soup):
    """결과가 없을 때 · 검색어가 없을 때의 안내 문구(결과 영역의 마지막 글자)."""
    col = soup.select_one("div.col-md-8")
    return text_of(col).replace("Search results", "", 1).strip() if col is not None else ""


def form_field_names(soup):
    form = soup.select_one("form[method=POST]")
    return [i.get("name") for i in form.select("input[name], select[name], textarea[name]")
            if i.get("name") != "csrfmiddlewaretoken"] if form else []


def form_errors(soup):
    return [text_of(li) for li in soup.select("ol[role=alertdialog] li")]


def messages(soup):
    return [text_of(li) for li in soup.select("ul.messages li")]


def main_text(soup):
    return text_of(soup.find("main"))


def submission_data(submission):
    """제출 데이터(2.16은 JSON 문자열, 8.1은 dict)를 dict로."""
    data = submission.form_data
    return json.loads(data) if isinstance(data, str) else data
