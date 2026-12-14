"""BLOG — 블로그 (F-BLOG-001 ~ 007). 기대값: notes/FEATURE_CHECKLIST.md (원본이 실제로 낸 결과)."""
from datetime import date

from tests import factories as f
from tests.base import S0TestCase, S1TestCase, covers, isolated
from tests.compat import Page
from tests.helpers import blog_list, blog_tags, get_soup, messages, tag_heading, text_of

S0_POSTS = [  # (제목, 목록 아래 줄) — 게시일 내림차순
    ("The Great Icelandic Baking Show", "March 21, 2019 by Lightnin' Hopkins"),
    ("Desserts with Benefits", "Feb. 24, 2019 by Olivia Ava"),
    ("Bread and Circuses", "Feb. 14, 2019 by Olivia Ava"),
    ("The Joy of (Baking) Soda", "Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson"),
    ("The Greatest Thing Since Sliced Bread", "Feb. 2, 2019 by Roberta Johnson, Lightnin' Hopkins"),
    ("Tracking Wild Yeast", "Jan. 12, 2019 by Roberta Johnson"),
]
S0_TAGS = ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]
S0_TAG_POSTS = {
    "baking": ["The Greatest Thing Since Sliced Bread"],
    "dessert": ["Desserts with Benefits"],
    "fermentation": ["Tracking Wild Yeast", "The Great Icelandic Baking Show"],
    "fire": ["Bread and Circuses"],
    "grain": ["The Great Icelandic Baking Show", "The Joy of (Baking) Soda"],
    "sandwich": ["The Greatest Thing Since Sliced Bread"],
    "soda": ["The Joy of (Baking) Soda"],
    "yeast": ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"],
}
EMPTY_TEXT = "Oh, snap. Looks like we were too busy baking to write any blog posts. Sorry."


class BlogOnExampleData(S0TestCase):

    @covers("F-BLOG-001", test_id="T-BLOG-001-FUNC-001")
    def test_blog_001_list_newest_first_with_byline(self):
        # Given: S0 글 6개 / When: /blog/ / Then: 게시일 내림차순, 줄마다 「게시일 by 작성자」
        rows = blog_list(get_soup(self.client, "/blog/"))
        self.assertEqual([(r["title"], r["footer"]) for r in rows], S0_POSTS)

    @covers("F-BLOG-002", test_id="T-BLOG-002-FUNC-001")
    def test_blog_002_tag_buttons(self):
        # Then: 글에 붙은 태그 8개가 정렬되어, 링크는 /blog/tags/<slug>
        self.assertEqual(blog_tags(get_soup(self.client, "/blog/")), [(t, "/blog/tags/%s" % t) for t in S0_TAGS])

    @covers("F-BLOG-003", test_id="T-BLOG-003-FUNC-001")
    def test_blog_003_tag_filter_keeps_only_that_tags_posts(self):
        for tag_name, titles in S0_TAG_POSTS.items():
            with self.subTest(tag_name):
                soup = get_soup(self.client, "/blog/tags/%s/" % tag_name)
                self.assertEqual(tag_heading(soup), "Viewing all blog posts by %s" % tag_name)
                # 🐞 이 화면의 글 순서는 정렬이 없어 원본이 보장하지 않으므로 집합으로 비교한다
                self.assertCountEqual([r["title"] for r in blog_list(soup)], titles)

    @covers("F-BLOG-004", test_id="T-BLOG-004-FUNC-001")
    def test_blog_004_tag_without_posts_shows_empty_text(self):
        soup = get_soup(self.client, "/blog/tags/bike/")
        self.assertEqual(tag_heading(soup), "Viewing all blog posts by bike")
        self.assertEqual(blog_list(soup), [])
        self.assertIn(EMPTY_TEXT, text_of(soup.find("main")))

    @covers("F-BLOG-004", test_id="T-BLOG-004-FUNC-002")
    def test_blog_004_unknown_or_missing_tag_redirects_to_index(self):
        cases = [("missing slug", "/blog/tags/", None), ("unknown tag", "/blog/tags/nosuchtag/", 'There are no blog posts tagged with "nosuchtag"')]
        for case_id, url, message in cases:
            with self.subTest(case_id):
                response = self.client.get(url)
                self.assertEqual((response.status_code, response["Location"]), (302, "/blog/"))
                soup = get_soup(self.client, "/blog/")  # 이동한 화면(안내 메시지는 한 번만 보인다)
                self.assertEqual(messages(soup), [message] if message else [])
                self.assertEqual(messages(get_soup(self.client, "/blog/")), [])

    @covers("F-BLOG-005", test_id="T-BLOG-005-FUNC-001")
    def test_blog_005_tag_url_without_slash_redirects(self):
        response = self.client.get("/blog/tags/baking")
        self.assertEqual((response.status_code, response["Location"]), (301, "/blog/tags/baking/"))

    @covers("F-BLOG-006", test_id="T-BLOG-006-FUNC-001")
    def test_blog_006_detail_shows_authors_date_tags(self):
        soup = get_soup(self.client, "/blog/wild-yeast/")
        self.assertEqual(text_of(soup.find("h1")), "Tracking Wild Yeast")
        self.assertEqual([text_of(d) for d in soup.select("div.blog-avatars div.author")], ["Roberta Johnson"])
        self.assertEqual(text_of(soup.select_one("div.blog-byline")), "Jan. 12, 2019")
        links = [(text_of(a), a.get("href")) for a in soup.select("a.btn.btn-sm")]
        self.assertCountEqual(links, [("yeast", "/blog/tags/yeast"), ("fermentation", "/blog/tags/fermentation")])


class BlogStates(S1TestCase):
    """정렬 · 선택 필드 누락 · 비공개 · 빈 목록 — 최소 사이트(S1)에서 Factory로."""

    @covers("F-BLOG-001", test_id="T-BLOG-001-FUNC-002")
    def test_blog_001_sorted_by_date_and_optional_fields(self):
        blog = self.tree.blog
        author = f.make_person("Ann", "Writer")
        f.make_blog_post(blog, "Old", date=date(2020, 1, 1), authors=[author])
        f.make_blog_post(blog, "New", date=date(2021, 6, 5), authors=[author])
        f.make_blog_post(blog, "Mid no authors", date=date(2020, 7, 9))
        rows = blog_list(get_soup(self.client, "/blog/"))
        self.assertEqual([r["title"] for r in rows], ["New", "Mid no authors", "Old"])
        self.assertEqual([r["footer"] for r in rows], ["June 5, 2021 by Ann Writer", "July 9, 2020 by", "Jan. 1, 2020 by Ann Writer"])

    @covers("F-BLOG-001", test_id="T-BLOG-001-FUNC-003")
    def test_blog_001_intro_truncated_to_fifteen_words(self):
        words = ["w%d" % i for i in range(1, 21)]
        f.make_blog_post(self.tree.blog, "Long", date=date(2020, 1, 1), intro=" ".join(words))
        row = blog_list(get_soup(self.client, "/blog/"))[0]
        self.assertTrue(row["intro"].startswith(" ".join(words[:15])))
        self.assertNotIn("w16", row["intro"])

    @covers("F-BLOG-001", "F-BLOG-002", test_id="T-BLOG-001-INT-001")
    def test_blog_001_unpublished_post_leaves_list_and_tag_buttons(self):
        blog = self.tree.blog
        f.make_blog_post(blog, "Visible", date=date(2020, 1, 1), tags=["a", "b"])
        hidden = f.make_blog_post(blog, "Hidden", date=date(2020, 2, 1), tags=["c"])
        for case_id, live, expected_titles, expected_tags in [
            ("published", True, ["Hidden", "Visible"], ["a", "b", "c"]),
            ("unpublished", False, ["Visible"], ["a", "b"]),
        ]:
            with self.subTest(case_id), isolated():
                Page.objects.filter(pk=hidden.pk).update(live=live)
                soup = get_soup(self.client, "/blog/")
                self.assertEqual([r["title"] for r in blog_list(soup)], expected_titles)
                self.assertEqual([t for t, _ in blog_tags(soup)], expected_tags)

    @covers("F-BLOG-002", test_id="T-BLOG-002-FUNC-002")
    def test_blog_002_no_tags_no_buttons(self):
        f.make_blog_post(self.tree.blog, "Plain", date=date(2020, 1, 1))
        self.assertEqual(blog_tags(get_soup(self.client, "/blog/")), [])

    @covers("F-BLOG-006", test_id="T-BLOG-006-FUNC-002")
    def test_blog_006_detail_optional_parts_absent(self):
        f.make_blog_post(self.tree.blog, "Bare", slug="bare")
        soup = get_soup(self.client, "/blog/bare/")
        self.assertEqual(text_of(soup.find("h1")), "Bare")
        self.assertNotIn("Tagged with", text_of(soup.find("main")))
        self.assertIsNone(soup.select_one("p.intro"))
        self.assertIsNone(soup.select_one("div.blog-byline"))

    @covers("F-BLOG-007", test_id="T-BLOG-007-FUNC-001")
    def test_blog_007_empty_index_text(self):
        soup = get_soup(self.client, "/blog/")
        self.assertEqual(blog_list(soup), [])
        self.assertIn(EMPTY_TEXT, text_of(soup.find("main")))
