"""SEARCH — 검색 (F-SEARCH-001 ~ 006). 기대값: notes/FEATURE_CHECKLIST.md (원본이 실제로 낸 결과)."""
from django.db.models import Sum
from django.test import Client

from tests import factories as f
from tests.base import S0TestCase, S1TestCase, covers
from tests.compat import Page, Query, QueryDailyHits
from tests.helpers import get_soup, search_message, search_results, text_of

NO_RESULTS = "No results found"
NOTHING_SEARCHED = "You didn’t search for anything!"

BREAD_QUERY = [  # q=bread 의 6건(순서는 보장하지 않으므로 집합으로 비교)
    ("Bread", "Bagel"), ("Bread", "Black bread"), ("Blog post:", "Bread and Circuses"),
    ("Blog post:", "The Great Icelandic Baking Show"), ("Blog post:", "The Joy of (Baking) Soda"),
    ("Blog post:", "The Greatest Thing Since Sliced Bread"),
]
ICELAND_QUERY = [("Location:", t) for t in ("Hof", "Reykjavik", "Vik", "Selfoss", "Höfn", "Akranes")] + [
    ("Blog post:", "The Great Icelandic Baking Show")]


# 원본(Wagtail 2.16) SQLite 검색의 버그: 이미지 색인 항목(「Rye Bread」 pk 39 · 「Misc Breads」 pk 37)이 같은 pk의 빵 페이지
# (Bagel pk 39 · Arepa pk 37)로 잘못 돌려졌다(모델이 다른 색인 항목의 object_id 충돌). Wagtail 8.1은 모델별로 정확히 찾아 이 거짓 일치가
# 사라졌다. 원본과 새 판 양쪽에서 통과하도록, 이 알려진 거짓 일치만 비교에서 제외하고 나머지는 엄격히 비교한다(사용자 승인 2026-12-14).
ORIGINAL_FALSE_MATCHES = {("Bread", "Bagel"), ("Bread", "Arepa")}


def true_matches(rows):
    return [row for row in rows if row not in ORIGINAL_FALSE_MATCHES]


def found(client, q, **extra):
    soup = get_soup(client, "/search/", data=dict(q=q, **extra))
    return [(label, title) for label, title, _ in search_results(soup)], soup


def hits(query_string):
    query = Query.objects.get(query_string=query_string)
    return QueryDailyHits.objects.filter(query=query).aggregate(total=Sum("hits"))["total"]


class SearchOnExampleData(S0TestCase):

    @covers("F-SEARCH-001", test_id="T-SEARCH-001-FUNC-001")
    def test_search_001_header_form_and_slashless_url(self):
        soup = get_soup(self.client, "/about/")
        form = soup.select_one("form.search")
        self.assertEqual((form.get("action"), form.get("method").lower()), ("/search", "get"))
        self.assertIsNotNone(form.select_one("input[name=q]"))
        response = self.client.get("/search?q=bread")
        self.assertEqual((response.status_code, response["Location"]), (301, "/search/?q=bread"))

    @covers("F-SEARCH-002", "F-SEARCH-003", test_id="T-SEARCH-002-FUNC-001")
    def test_search_002_matches_blog_bread_location_only(self):
        cases = [
            ("bread", BREAD_QUERY),
            ("BREAD (case ignored)", BREAD_QUERY),
            (" bread  (surrounding spaces ignored)", BREAD_QUERY),
            ("yeast", [("Blog post:", "Tracking Wild Yeast")]),
            ("YEAST", [("Blog post:", "Tracking Wild Yeast")]),
            ("Reykjavik", [("Location:", "Reykjavik")]),
            ("Anadama", [("Bread", "Anadama")]),
            ("breads (word form)", [("Bread", "Arepa"), ("Blog post:", "Bread and Circuses"), ("Blog post:", "The Joy of (Baking) Soda"),
                                    ("Blog post:", "The Greatest Thing Since Sliced Bread")]),
            ("Iceland", ICELAND_QUERY),
            ("bre (no partial match)", []),
            ("zzzzzz", []),
        ]
        for case_id, expected in cases:
            with self.subTest(case_id):
                q = case_id.split(" (")[0]
                results, soup = found(self.client, q)
                self.assertCountEqual(true_matches(results), true_matches(expected))
                if not expected:
                    self.assertEqual(search_message(soup), NO_RESULTS)

    @covers("F-SEARCH-003", test_id="T-SEARCH-003-FUNC-001")
    def test_search_003_result_links_point_to_pages(self):
        soup = get_soup(self.client, "/search/", data={"q": "yeast"})
        self.assertEqual(search_results(soup), [("Blog post:", "Tracking Wild Yeast", "/blog/wild-yeast/")])

    @covers("F-SEARCH-004", test_id="T-SEARCH-004-FUNC-001")
    def test_search_004_messages_for_empty_and_missing_query(self):
        cases = [("empty q", {"q": ""}), ("q missing", {})]
        for case_id, data in cases:
            with self.subTest(case_id):
                soup = get_soup(self.client, "/search/", data=data)
                self.assertEqual((search_results(soup), search_message(soup)), ([], NOTHING_SEARCHED))

    @covers("F-SEARCH-004", test_id="T-SEARCH-004-FUNC-002", quirk=True)
    def test_search_004_quirk_whitespace_only_query_is_a_server_error(self):
        # 🐞 공백만 있는 검색어는 500 오류(search/views.py:27, 검색 백엔드 안에서 발생)
        client = Client(raise_request_exception=False)
        for case_id, value in [("space", " "), ("two spaces", "  "), ("tab", "\t")]:
            with self.subTest(case_id), self.assertLogs("django.request", level="ERROR"):  # 서버 오류 로그는 여기서 포착
                self.assertEqual(client.get("/search/", {"q": value}).status_code, 500)

    @covers("F-SEARCH-005", test_id="T-SEARCH-005-FUNC-001")
    def test_search_005_page_out_of_range_shows_last_page(self):
        results, _ = found(self.client, "bread", page="99")
        self.assertCountEqual(true_matches(results), true_matches(BREAD_QUERY))

    @covers("F-SEARCH-006", test_id="T-SEARCH-006-FUNC-001")
    def test_search_006_query_is_recorded_once_with_daily_hits(self):
        before = Query.objects.count()
        self.assertEqual(before, 3)  # 원본 예제 데이터의 검색어: chocolate · london · circus
        for q in ("bread", "BREAD", " bread "):
            found(self.client, q)
        self.assertEqual(Query.objects.count(), before + 1)  # 대소문자 · 앞뒤 공백이 달라도 같은 행
        self.assertEqual(hits("bread"), 3)                   # 요청마다 오늘의 횟수가 늘어남
        found(self.client, "bread", page="2")
        self.assertEqual(hits("bread"), 4)                   # 쪽 이동 요청도 포함
        get_soup(self.client, "/search/", data={"q": ""})
        get_soup(self.client, "/search/")
        self.assertEqual(Query.objects.count(), before + 1)  # 빈 검색어 · 검색어 없음은 기록하지 않음


class SearchStates(S1TestCase):

    @covers("F-SEARCH-002", "F-SEARCH-003", test_id="T-SEARCH-002-FUNC-002")
    def test_search_002_unpublished_and_other_page_types_are_not_found(self):
        blog = self.tree.blog
        quokka = f.make_blog_post(blog, "Quokka story", slug="quokka")
        Page.objects.filter(pk=self.tree.about.pk).update(title="Giraffe about")
        f.reindex()
        self.assertEqual(found(self.client, "quokka")[0], [("Blog post:", "Quokka story")])
        self.assertEqual(found(self.client, "giraffe")[0], [])            # 블로그 · 빵 · 매장만 대상
        Page.objects.filter(pk=quokka.pk).update(live=False)
        self.assertEqual(found(self.client, "quokka")[0], [])            # 비공개 페이지는 빠진다

    @covers("F-SEARCH-003", test_id="T-SEARCH-003-FUNC-002")
    def test_search_003_search_description_shown_under_the_result(self):
        post = f.make_blog_post(self.tree.blog, "Wombat news", slug="wombat")
        Page.objects.filter(pk=post.pk).update(search_description="A short description")
        f.reindex()
        soup = get_soup(self.client, "/search/", data={"q": "wombat"})
        self.assertIn("A short description", text_of(soup.select_one("div.col-md-8 ul li")))

    @covers("F-SEARCH-005", test_id="T-SEARCH-005-FUNC-002")
    def test_search_005_ten_per_page_boundary(self):
        cases = [("9 results", 9, 9, None), ("10 results", 10, 10, None), ("11 results", 11, 10, 1)]
        for case_id, total, page1, page2 in cases:
            with self.subTest(case_id):
                from tests.base import isolated
                with isolated():
                    for i in range(total):
                        f.make_blog_post(self.tree.blog, "Zebra %02d" % i, slug="zebra-%02d" % i)
                    f.reindex()
                    self.assertEqual(len(found(self.client, "zebra")[0]), page1)
                    if page2:
                        self.assertEqual(len(found(self.client, "zebra", page="2")[0]), page2)
                        self.assertEqual(len(found(self.client, "zebra", page="abc")[0]), page1)   # 숫자가 아니면 1쪽
                        self.assertEqual(len(found(self.client, "zebra", page="99")[0]), page2)    # 범위를 넘으면 마지막 쪽
