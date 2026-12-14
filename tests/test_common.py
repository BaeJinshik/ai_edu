"""COMMON — 홈 · 공통 화면 · 사이트 전체 (F-COMMON-001 ~ 012). 기대값: notes/FEATURE_CHECKLIST.md (원본이 실제로 낸 결과)."""
import json
import re

from tests import factories as f
from tests.base import S0TestCase, S1TestCase, covers, isolated
from tests.compat import Page
from tests.helpers import body_class, get_soup, page_title, soup_of, text_of

HOME_TITLE = "Welcome to the Wagtail Bakery!"
BASE_TITLE = "Wagtail demo bakery"


def sections(soup):
    """홈 추천 섹션 3개: [(제목, [자식 제목들])]."""
    out = []
    for css, child in (("div.feature-1", "li h3 a"), ("div.feature-2", "li h3 a"), ("div.feature-3", "li h3")):
        box = soup.select_one(css)
        out.append((text_of(box.find("h2")) if box and box.find("h2") else None, [text_of(x) for x in box.select(child)] if box else []))
    return out


class CommonOnExampleData(S0TestCase):

    @covers("F-COMMON-001", test_id="T-COMMON-001-FUNC-001")
    def test_common_001_home_hero_and_promo(self):
        soup = get_soup(self.client, "/")
        self.assertEqual(text_of(soup.select_one("div.home-hero h1")), HOME_TITLE)
        self.assertTrue(text_of(soup.select_one("div.home-hero p.lead")).startswith("A sample site designed to demonstrate"))
        cta = soup.select_one("a.hero-cta-link")
        self.assertEqual((text_of(cta), cta.get("href")), ("Learn more about Wagtail", "/about/"))
        self.assertEqual(text_of(soup.select_one("div.promo h3")), "Our most excellent bread")

    @covers("F-COMMON-002", test_id="T-COMMON-002-FUNC-001")
    def test_common_002_featured_sections_follow_tree_order_with_different_limits(self):
        # 섹션 1은 4개 · 섹션 2는 3개 · 섹션 3은 6개, 모두 페이지 트리 순서(각 목록 화면의 순서와 다르다 — 🐞 I-03)
        self.assertEqual(sections(get_soup(self.client, "/")), [
            ("Breads", ["Anadama", "Anpan", "Appam", "Arepa"]),
            ("Locations", ["Hof", "Reykjavik", "Vik"]),
            ("Blog", ["Tracking Wild Yeast", "Bread and Circuses", "The Great Icelandic Baking Show", "The Joy of (Baking) Soda",
                      "The Greatest Thing Since Sliced Bread", "Desserts with Benefits"]),
        ])

    @covers("F-COMMON-004", test_id="T-COMMON-004-FUNC-001")
    def test_common_004_about_page(self):
        soup = get_soup(self.client, "/about/")
        self.assertEqual((page_title(soup), body_class(soup)), ("%s About" % BASE_TITLE, "template-standard-page"))
        # About 화면에는 소개(introduction) 칸이 나오지 않고 본문만 나온다
        self.assertTrue(text_of(soup.find("main")).startswith("About Welcome to the Wagtail Demo Site!"))
        self.assertNotIn("Things to know about this demo site", text_of(soup.find("main")))

    @covers("F-COMMON-005", test_id="T-COMMON-005-FUNC-001")
    def test_common_005_gallery_shows_the_selected_collection(self):
        captions = [text_of(c) for c in get_soup(self.client, "/gallery/").select("figure.gallery-figure figcaption")]
        self.assertEqual((len(captions), captions[:3]), (11, ["Breads 1", "Breads 2", "Breads 3"]))

    @covers("F-COMMON-006", test_id="T-COMMON-006-FUNC-001")
    def test_common_006_footer(self):
        soup = get_soup(self.client, "/about/")
        self.assertEqual([a.get("href") for a in soup.select("footer ul.list-inline a")],
                         ["https://github.com/wagtail/wagtail", "https://twitter.com/wagtailcms", "https://wagtail.org/"])
        self.assertTrue(text_of(soup.select_one("footer .copyright")).startswith("Copyright The Wagtail Bakery , 2019. All rights reserved."))

    @covers("F-COMMON-008", test_id="T-COMMON-008-FUNC-001")
    def test_common_008_head_title_and_body_class(self):
        cases = [  # (id, 주소, <title>, body 클래스)
            ("home uses seo_title", "/", "%s Home" % BASE_TITLE, "template-home-page"),
            ("blog post", "/blog/wild-yeast/", "%s Tracking Wild Yeast" % BASE_TITLE, "template-blog-page"),
            ("contact", "/contact-us/", "%s Contact Us" % BASE_TITLE, "template-form-page"),
            ("gallery", "/gallery/", "%s Gallery" % BASE_TITLE, "template-gallery-page"),
            ("bread index", "/breads/", "%s Breads" % BASE_TITLE, "template-breads-index-page"),
            ("location", "/locations/akranes/", "%s Akranes" % BASE_TITLE, "template-location-page"),
        ]
        for case_id, url, title, klass in cases:
            with self.subTest(case_id):
                soup = get_soup(self.client, url)
                self.assertEqual((page_title(soup), body_class(soup)), (title, klass))
                self.assertEqual(soup.find("meta", attrs={"name": "description"}).get("content"), "")

    @covers("F-COMMON-008", "F-BLOG-003", "F-SEARCH-002", test_id="T-COMMON-008-FUNC-002", quirk=True)
    def test_common_008_quirk_pages_without_a_page_object_have_bare_title(self):
        # 🐞 검색 · 태그 필터 화면은 페이지 객체(self)가 없어 제목이 「Wagtail demo bakery」뿐이고 body 클래스가 `template-`
        for case_id, url in [("search", "/search/?q=bread"), ("tag filter", "/blog/tags/baking/")]:
            with self.subTest(case_id):
                soup = get_soup(self.client, url)
                self.assertEqual((page_title(soup), body_class(soup)), (BASE_TITLE, "template-"))

    @covers("F-COMMON-009", test_id="T-COMMON-009-FUNC-001")
    def test_common_009_slashless_urls_redirect_permanently(self):
        for url in ("/about", "/search", "/blog/tags/baking", "/breads", "/contact-us"):
            with self.subTest(url):
                response = self.client.get(url)
                self.assertEqual((response.status_code, response["Location"]), (301, url + "/"))

    @covers("F-COMMON-010", test_id="T-COMMON-010-FUNC-001")
    def test_common_010_missing_page_is_404_inside_the_site_layout(self):
        response = self.client.get("/no-such-page/")
        self.assertEqual(response.status_code, 404)
        soup = soup_of(response)
        self.assertIn("Page not found", text_of(soup.find("main")))
        self.assertIn("Sorry, this page could not be found.", text_of(soup.find("main")))
        self.assertEqual(len(soup.select("ul.nav.nav-pills > li.presentation")), 6)        # 메뉴 · 푸터가 그대로 있다
        for url in ("/test404/", "/test500/"):                                                # 개발(DEBUG) 전용 주소는 운영 설정에서는 404
            self.assertEqual(self.client.get(url).status_code, 404)

    @covers("F-COMMON-011", "F-API-001", "F-DATA-001", test_id="T-COMMON-011-INT-001")
    def test_common_011_sitemap_lists_every_live_page(self):
        body = self.client.get("/sitemap.xml").content.decode("utf-8")
        self.assertEqual(len(re.findall(r"<loc>", body)), 30)


class CommonStates(S1TestCase):

    @covers("F-COMMON-001", test_id="T-COMMON-001-FUNC-002")
    def test_common_001_cta_without_link_shows_only_the_text(self):
        soup = get_soup(self.client, "/")
        self.assertIsNone(soup.select_one("a.hero-cta-link"))
        self.assertIn("Learn more", text_of(soup.select_one("div.home-hero")))

    @covers("F-COMMON-003", test_id="T-COMMON-003-FUNC-001")
    def test_common_003_home_body_shown_only_when_present(self):
        self.assertIsNone(get_soup(self.client, "/").select_one("div.streamfield"))           # 본문이 없으면 영역 자체가 없다
        from bakerydemo.base.models import HomePage
        home = HomePage.objects.get(pk=self.tree.home.pk)
        home.body = f.body_json([("paragraph_block", "<p>Home body text</p>")])
        home.save()
        box = get_soup(self.client, "/").select_one("div.streamfield")
        self.assertIn("Home body text", text_of(box))

    @covers("F-COMMON-002", test_id="T-COMMON-002-FUNC-002")
    def test_common_002_featured_section_limits(self):
        # 한도: 섹션 1은 4개, 섹션 2는 3개 — 직전 · 경계 · 직후
        cases = [("3 breads", 3, 3), ("4 breads", 4, 4), ("5 breads", 5, 4)]
        for case_id, total, shown in cases:
            with self.subTest(case_id), isolated():
                for i in range(total):
                    f.make_bread(self.tree.breads, "Bread %d" % i, slug="bread-%d" % i)
                self.assertEqual(len(sections(get_soup(self.client, "/"))[0][1]), shown)
        with isolated():
            for i in range(4):
                f.make_location(self.tree.locations, "Place %d" % i, slug="place-%d" % i)
            self.assertEqual(len(sections(get_soup(self.client, "/"))[1][1]), 3)

    @covers("F-COMMON-002", test_id="T-COMMON-002-FUNC-003")
    def test_common_002_unpublished_child_is_excluded(self):
        keep = f.make_bread(self.tree.breads, "Keep", slug="keep")
        gone = f.make_bread(self.tree.breads, "Gone", slug="gone")
        Page.objects.filter(pk=gone.pk).update(live=False)
        self.assertEqual(sections(get_soup(self.client, "/"))[0][1], ["Keep"])
        self.assertIsNotNone(keep)

    @covers("F-COMMON-005", test_id="T-COMMON-005-FUNC-002")
    def test_common_005_gallery_without_collection_is_empty(self):
        self.assertEqual(get_soup(self.client, "/gallery/").select("figure.gallery-figure"), [])

    @covers("F-COMMON-005", test_id="T-COMMON-005-FUNC-003")
    def test_common_005_gallery_lists_only_the_selected_collection(self):
        mine = f.make_collection("Mine")
        other = f.make_collection("Other shelf")
        for title in ("Mine 1", "Mine 2"):
            f.make_image(title, mine)
        f.make_image("Elsewhere", other)
        Page.objects.get(pk=self.tree.gallery.pk)
        gallery = self.tree.gallery.__class__.objects.get(pk=self.tree.gallery.pk)
        gallery.collection = mine
        gallery.save()
        self.assertEqual(sorted(text_of(c) for c in get_soup(self.client, "/gallery/").select("figure.gallery-figure figcaption")),
                         ["Mine 1", "Mine 2"])

    @covers("F-COMMON-006", test_id="T-COMMON-006-FUNC-002")
    def test_common_006_footer_text_comes_from_the_snippet(self):
        self.assertEqual(text_of(get_soup(self.client, "/about/").select_one("footer .copyright")), "")
        f.make_footer_text("<p>Custom footer</p>")
        self.assertIn("Custom footer", text_of(get_soup(self.client, "/about/").select_one("footer .copyright")))

    @covers("F-COMMON-007", test_id="T-COMMON-007-FUNC-001")
    def test_common_007_stream_blocks_render(self):
        image = f.make_image("Block image")
        body = f.body_json([
            ("heading_block", {"heading_text": "Big", "size": "h2"}),
            ("heading_block", {"heading_text": "Mid", "size": "h3"}),
            ("heading_block", {"heading_text": "Small", "size": "h4"}),
            ("paragraph_block", "<p>Some text</p>"),
            ("block_quote", {"text": "A quote", "attribute_name": "Someone"}),
            ("image_block", {"image": image.pk, "caption": "Cap", "attribution": "Who"}),
        ])
        f.make_blog_post(self.tree.blog, "Blocks", slug="blocks", body=body)
        soup = get_soup(self.client, "/blog/blocks/")
        self.assertEqual([(h.name, text_of(h)) for h in soup.select("main h2, main h3, main h4") if text_of(h) in ("Big", "Mid", "Small")],
                         [("h2", "Big"), ("h3", "Mid"), ("h4", "Small")])
        self.assertIn("Some text", text_of(soup.find("main")))
        self.assertEqual(text_of(soup.select_one("blockquote p.text")), "A quote")
        self.assertEqual(text_of(soup.select_one("blockquote p.attribute_name")), "Someone")
        self.assertEqual(text_of(soup.select_one("figure figcaption")), "Cap - Who")

    @covers("F-COMMON-007", test_id="T-COMMON-007-FUNC-002", quirk=True)
    def test_common_007_quirk_heading_without_size_renders_nothing_and_empty_caption_shows_dash(self):
        # 🐞 제목 블록에서 크기가 비어 있으면 아무것도 출력되지 않고, 이미지 블록의 캡션 · 출처가 비면 「 - 」만 나온다
        image = f.make_image("Plain image")
        body = f.body_json([("heading_block", {"heading_text": "Invisible", "size": ""}),
                            ("image_block", {"image": image.pk, "caption": "", "attribution": ""})])
        f.make_blog_post(self.tree.blog, "Quirks", slug="quirks", body=body)
        soup = get_soup(self.client, "/blog/quirks/")
        self.assertNotIn("Invisible", text_of(soup.find("main")))
        self.assertEqual(text_of(soup.select_one("figure figcaption")), "-")

    @covers("F-COMMON-008", test_id="T-COMMON-008-FUNC-003")
    def test_common_008_seo_title_wins_and_description_comes_from_the_page(self):
        Page.objects.filter(pk=self.tree.about.pk).update(seo_title="Custom SEO", search_description="About description")
        soup = get_soup(self.client, "/about/")
        self.assertEqual(page_title(soup), "%s Custom SEO" % BASE_TITLE)
        self.assertEqual(soup.find("meta", attrs={"name": "description"}).get("content"), "About description")

    @covers("F-COMMON-011", "F-MENU-001", "F-API-001", test_id="T-COMMON-011-INT-002")
    def test_common_011_unpublishing_removes_the_page_everywhere(self):
        def counts():
            sitemap = len(re.findall(r"<loc>", self.client.get("/sitemap.xml").content.decode("utf-8")))
            api = json.loads(self.client.get("/api/v2/pages/").content.decode("utf-8"))["meta"]["total_count"]
            menu = len(get_soup(self.client, "/").select("ul.nav.nav-pills > li.presentation"))
            return sitemap, api, menu

        before = counts()
        with isolated():
            Page.objects.filter(pk=self.tree.about.pk).update(live=False)
            after = counts()
            self.assertEqual(self.client.get("/about/").status_code, 404)
        self.assertEqual(tuple(b - a for b, a in zip(before, after)), (1, 1, 1))
