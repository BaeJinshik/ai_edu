"""BREAD — 빵 (F-BREAD-001 ~ 004). 기대값: notes/FEATURE_CHECKLIST.md (원본이 실제로 낸 결과)."""
from datetime import timedelta

from tests import factories as f
from tests.base import S0TestCase, S1TestCase, covers, isolated
from tests.helpers import bread_detail_meta, bread_items, get_soup, text_of

S0_BREADS = [  # (이름, 목록의 Origin/Type 줄) — 최근 게시순
    ("Bolani", ["Origin Afghanistan", "Type Flatbread"]),
    ("Black bread", ["Origin Scandinavia", "Type Rye bread"]),
    ("Bhakri", ["Origin India Pakistan", "Type Unleavened Flatbread"]),
    ("Bazin", ["Origin Libya", "Type Unleavened bread"]),
    ("Bammy", ["Origin Jamaica", "Type Flatbread"]),
    ("Baguette", ["Origin France", "Type Yeast bread"]),
    ("Bagel", ["Origin Polish/Ashkenazi Jewish", "Type Yeast bread"]),
    ("Arepa", ["Origin South America (Northern)", "Type Cornbread"]),
    ("Appam", ["Origin India (Kerala) Sri Lanka", "Type Varies widely"]),
    ("Anpan", ["Origin Japan", "Type Sweet bun"]),
    ("Anadama", ["Origin United States (New England)", "Type Yeast bread"]),
]


class BreadOnExampleData(S0TestCase):

    @covers("F-BREAD-001", "F-BREAD-002", test_id="T-BREAD-001-FUNC-001")
    def test_bread_001_list_newest_first_with_origin_and_type(self):
        # Given: S0 빵 11개(게시 시각이 서로 다름) / When: /breads/ / Then: 최근 게시순 + 줄마다 Origin · Type
        items = bread_items(get_soup(self.client, "/breads/"))
        self.assertEqual([(i["title"], i["meta"]) for i in items], S0_BREADS)

    @covers("F-BREAD-002", test_id="T-BREAD-002-FUNC-001")
    def test_bread_002_origin_with_line_break_shows_on_one_line(self):
        # 원산지 이름에 줄바꿈이 있는 빵(Bhakri · Bagel · Appam)은 HTML에서 한 줄로 이어 보인다
        titles = {i["title"]: i["meta"][0] for i in bread_items(get_soup(self.client, "/breads/"))}
        self.assertEqual(titles["Bhakri"], "Origin India Pakistan")
        self.assertEqual(titles["Appam"], "Origin India (Kerala) Sri Lanka")

    @covers("F-BREAD-003", test_id="T-BREAD-003-FUNC-001")
    def test_bread_003_eleven_breads_fit_on_one_page(self):
        self.assertEqual(len(bread_items(get_soup(self.client, "/breads/"))), 11)
        # 범위를 벗어났거나 숫자가 아닌 쪽 값은 모두 같은 화면
        for value in ("2", "99", "abc"):
            with self.subTest(page=value):
                self.assertEqual(len(bread_items(get_soup(self.client, "/breads/?page=%s" % value))), 11)

    @covers("F-BREAD-004", test_id="T-BREAD-004-FUNC-001")
    def test_bread_004_detail_shows_origin_and_type(self):
        soup = get_soup(self.client, "/breads/anadama-bread/")
        self.assertEqual(text_of(soup.find("h1")), "Anadama")
        self.assertEqual(bread_detail_meta(soup), {"Origin": ["United States (New England)"], "Type": ["Yeast bread"]})


class BreadStates(S1TestCase):

    def _breads(self, count):
        base = f.FIXED_PUBLISHED
        return [f.make_bread(self.tree.breads, "Bread %02d" % i, published_at=base + timedelta(minutes=i)) for i in range(1, count + 1)]

    @covers("F-BREAD-001", test_id="T-BREAD-001-FUNC-002")
    def test_bread_001_newest_published_first(self):
        base = f.FIXED_PUBLISHED
        for title, minutes in (("Old", 1), ("Newest", 30), ("Middle", 10)):
            f.make_bread(self.tree.breads, title, published_at=base + timedelta(minutes=minutes))
        self.assertEqual([i["title"] for i in bread_items(get_soup(self.client, "/breads/"))], ["Newest", "Middle", "Old"])

    @covers("F-BREAD-002", test_id="T-BREAD-002-FUNC-002")
    def test_bread_002_missing_origin_or_type_hides_that_line(self):
        cases = [
            ("both", dict(origin="Japan", bread_type="Sweet bun"), ["Origin Japan", "Type Sweet bun"]),
            ("no origin", dict(bread_type="Sweet bun"), ["Type Sweet bun"]),
            ("no type", dict(origin="Japan"), ["Origin Japan"]),
            ("neither", dict(), []),
        ]
        for case_id, kwargs, expected in cases:
            with self.subTest(case_id), isolated():
                f.make_bread(self.tree.breads, "Case", **kwargs)
                self.assertEqual(bread_items(get_soup(self.client, "/breads/"))[0]["meta"], expected)

    @covers("F-BREAD-003", test_id="T-BREAD-003-FUNC-002")
    def test_bread_003_twelve_per_page_boundary(self):
        cases = [  # (id, 빵 수, 1쪽 개수, 2쪽 개수)
            ("below limit (11)", 11, 11, None),
            ("at limit (12)", 12, 12, None),
            ("above limit (13)", 13, 12, 1),
        ]
        for case_id, total, page1, page2 in cases:
            with self.subTest(case_id), isolated():
                self._breads(total)
                self.assertEqual(len(bread_items(get_soup(self.client, "/breads/"))), page1)
                if page2:
                    second = bread_items(get_soup(self.client, "/breads/?page=2"))
                    self.assertEqual([i["title"] for i in second], ["Bread 01"])  # 가장 오래된 빵이 2쪽으로

    @covers("F-BREAD-003", test_id="T-BREAD-003-FUNC-003")
    def test_bread_003_invalid_page_values(self):
        self._breads(13)
        cases = [("not a number -> first page", "abc", "Bread 13", 12), ("beyond last -> last page", "99", "Bread 01", 1)]
        for case_id, value, first_title, count in cases:
            with self.subTest(case_id):
                items = bread_items(get_soup(self.client, "/breads/?page=%s" % value))
                self.assertEqual((items[0]["title"], len(items)), (first_title, count))

    @covers("F-BREAD-003", test_id="T-BREAD-003-FUNC-004", quirk=True)
    def test_bread_003_quirk_pagination_widget_rules(self):
        # 🐞 쪽 나누기 단추는 쪽 수가 아니라 항목 수가 1을 넘으면 나오고(빵 11개 · 쪽 1개여도 나옴),
        #    번호 링크가 `?page=&page=N` 꼴이다(includes/pagination.html)
        cases = [("zero breads", 0, False), ("one bread", 1, False), ("two breads (one page)", 2, True)]
        for case_id, total, shown in cases:
            with self.subTest(case_id), isolated():
                self._breads(total)
                self.assertEqual(get_soup(self.client, "/breads/").select_one("nav ul.pagination") is not None, shown)
        self._breads(13)
        links = [(text_of(a), a.get("href")) for a in get_soup(self.client, "/breads/").select("a.page-link")]
        self.assertEqual(links, [("previous", None), ("2", "?page=&page=2"), ("next", "?page=2")])

    @covers("F-BREAD-004", test_id="T-BREAD-004-FUNC-002")
    def test_bread_004_ingredients_listed_only_when_present(self):
        f.make_bread(self.tree.breads, "With", slug="with", origin="France", ingredients=["Flour", "Salt"])
        f.make_bread(self.tree.breads, "Without", slug="without", origin="France")
        self.assertEqual(bread_detail_meta(get_soup(self.client, "/breads/with/")),
                         {"Origin": ["France"], "Ingredients": ["Flour", "Salt"]})
        self.assertEqual(bread_detail_meta(get_soup(self.client, "/breads/without/")), {"Origin": ["France"]})
