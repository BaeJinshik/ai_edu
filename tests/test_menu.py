"""MENU — 메뉴 · 내비게이션 (F-MENU-001 ~ 007). 기대값: notes/FEATURE_CHECKLIST.md (원본이 실제로 낸 결과)."""
from tests import factories as f
from tests.base import S0TestCase, S1TestCase, covers, isolated
from tests.compat import Page
from tests.helpers import breadcrumb, get_soup, menu_items, text_of

S0_MENU = ["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"]
S0_LINKS = ["/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/"]


class MenuOnExampleData(S0TestCase):
    """원본 예제 데이터(S0) 위에서 확인하는 메뉴."""

    @covers("F-MENU-001", test_id="T-MENU-001-FUNC-001")
    def test_menu_001_items_in_tree_order(self):
        # Given: S0(홈 아래 메뉴 노출 페이지 6개) / When: 홈을 연다 / Then: 6개가 이 순서로 보인다
        soup = get_soup(self.client, "/")
        self.assertEqual([m["name"] for m in menu_items(soup)], S0_MENU)

    @covers("F-MENU-002", test_id="T-MENU-002-FUNC-001")
    def test_menu_002_links_lead_to_pages(self):
        # Given: S0 / When: 메뉴 링크마다 GET / Then: 링크 값이 맞고 200
        soup = get_soup(self.client, "/")
        self.assertEqual([m["href"] for m in menu_items(soup)], S0_LINKS)
        for href in S0_LINKS:
            with self.subTest(href=href):
                self.assertEqual(self.client.get(href).status_code, 200)

    @covers("F-MENU-003", test_id="T-MENU-003-FUNC-001")
    def test_menu_003_current_item_is_active(self):
        cases = [
            # (id, 주소, 기대: active인 항목 이름 목록)
            ("home", "/", []),
            ("index", "/breads/", ["Breads"]),
            ("detail", "/breads/anadama-bread/", ["Breads"]),
            ("about", "/about/", ["About"]),
            ("location", "/locations/akranes/", ["Locations"]),
        ]
        for case_id, url, expected in cases:
            with self.subTest(case_id):
                active = [m["name"] for m in menu_items(get_soup(self.client, url)) if m["active"]]
                self.assertEqual(active, expected)

    @covers("F-MENU-003", "F-BLOG-003", test_id="T-MENU-003-FUNC-002", quirk=True)
    def test_menu_003_quirk_no_active_item_on_tag_page(self):
        # 🐞 태그 필터 화면은 페이지 객체(self)를 못 받아 현재 항목 강조가 없다(blog/models.py:198)
        active = [m["name"] for m in menu_items(get_soup(self.client, "/blog/tags/baking/")) if m["active"]]
        self.assertEqual(active, [])

    @covers("F-MENU-006", test_id="T-MENU-006-FUNC-001")
    def test_menu_006_logo_links_home(self):
        logo = get_soup(self.client, "/about/").select_one("a.logo")
        self.assertEqual((text_of(logo), logo.get("href")), ("The Wagtail Bakery", "/"))

    @covers("F-MENU-007", test_id="T-MENU-007-FUNC-001")
    def test_menu_007_breadcrumb_follows_page_tree(self):
        cases = [
            ("home hides it (depth<=2)", "/", []),
            ("index", "/breads/", ["Home", "Breads"]),
            ("detail", "/breads/anadama-bread/", ["Home", "Breads", "Anadama"]),
            ("about", "/about/", ["Home", "About"]),
            ("location", "/locations/akranes/", ["Home", "Locations", "Akranes"]),
        ]
        for case_id, url, expected in cases:
            with self.subTest(case_id):
                self.assertEqual(breadcrumb(get_soup(self.client, url)), expected)

    @covers("F-MENU-007", "F-BLOG-003", test_id="T-MENU-007-FUNC-002", quirk=True)
    def test_menu_007_quirk_no_breadcrumb_on_tag_page(self):
        # 🐞 태그 필터 화면에는 경로 표시가 없다
        self.assertEqual(breadcrumb(get_soup(self.client, "/blog/tags/baking/")), [])


class MenuStates(S1TestCase):
    """노출 조건(live · 메뉴 노출 · 하위 메뉴) — 최소 사이트(S1)에서 상태별로 확인."""

    def _names(self):
        return [m["name"] for m in menu_items(get_soup(self.client, "/"))]

    @covers("F-MENU-001", test_id="T-MENU-001-FUNC-002")
    def test_menu_001_visibility_states(self):
        t = self.tree
        cases = [
            ("all six", lambda: None, S0_MENU),
            ("unpublished page leaves menu", lambda: Page.objects.filter(pk=t.about.pk).update(live=False), S0_MENU[:-1]),
            ("not in menu leaves menu", lambda: Page.objects.filter(pk=t.gallery.pk).update(show_in_menus=False),
             [n for n in S0_MENU if n != "Gallery"]),
            ("no page in menu", lambda: Page.objects.filter(depth=3).update(show_in_menus=False), []),
        ]
        for case_id, mutate, expected in cases:
            with self.subTest(case_id), isolated():
                mutate()
                self.assertEqual(self._names(), expected)

    @covers("F-MENU-004", test_id="T-MENU-004-FUNC-001")
    def test_menu_004_submenu_for_items_with_menu_children(self):
        def add_child(live=True, in_menu=True):
            child = f.make_bread(self.tree.breads, "Rye", live=live)
            Page.objects.filter(pk=child.pk).update(show_in_menus=in_menu)

        cases = [
            ("no children", lambda: None, False, []),
            ("one child in menu", lambda: add_child(), True, [("Rye", "/breads/rye/")]),
            ("child not in menu", lambda: add_child(in_menu=False), False, []),
            ("child unpublished", lambda: add_child(live=False), False, []),
        ]
        for case_id, mutate, has_submenu, submenu in cases:
            with self.subTest(case_id), isolated():
                mutate()
                breads = menu_items(get_soup(self.client, "/"))[0]
                self.assertEqual((breads["name"], breads["has_submenu"], breads["submenu"]), ("Breads", has_submenu, submenu))
