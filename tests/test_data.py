"""DATA — 데이터 보존 (F-DATA-001 ~ 006). 기대값: notes/FEATURE_CHECKLIST.md + tests/expected/s0_pages.json(원본 출력).

올리기 전후로 같아야 하는 숫자와 본문 렌더링을 지킨다. 완료 조건 3(「페이지와 이미지의 수」 · DB 데이터 그대로).
"""
from collections import Counter

from wagtail.documents.models import Document
from wagtail.images.models import Image

from bakerydemo.base.models import FooterText, FormPage, GalleryPage, HomePage, People, StandardPage
from bakerydemo.blog.models import BlogPage
from bakerydemo.breads.models import BreadIngredient, BreadPage, BreadType, Country
from bakerydemo.locations.models import LocationPage

from tests import snapshots
from tests.base import S0TestCase, covers
from tests.compat import Collection, Page, Query, Site


class DataOnExampleData(S0TestCase):
    maxDiff = None

    @covers("F-DATA-001", test_id="T-DATA-001-FUNC-001")
    def test_data_001_page_counts_by_type(self):
        by_type = dict(Counter(Page.objects.values_list("content_type__model", flat=True)))
        self.assertEqual(by_type, {
            "page": 1, "homepage": 1, "breadsindexpage": 1, "breadpage": 11, "locationsindexpage": 1, "locationpage": 6,
            "blogindexpage": 1, "blogpage": 6, "gallerypage": 1, "formpage": 1, "standardpage": 1})
        self.assertEqual(Page.objects.count(), 31)                      # 루트 포함(API에는 30)
        self.assertEqual(Page.objects.live().exclude(depth=1).count(), 30)

    @covers("F-DATA-002", test_id="T-DATA-002-FUNC-001")
    def test_data_002_images_and_documents(self):
        self.assertEqual(Image.objects.count(), 37)
        by_collection = {c.name: Image.objects.filter(collection=c).count() for c in Collection.objects.all()}
        self.assertEqual(by_collection, {"Root": 6, "Bakeries": 11, "BreadPage Images": 13, "Other": 7})
        self.assertEqual(Document.objects.count(), 0)

    @covers("F-DATA-003", test_id="T-DATA-003-FUNC-001")
    def test_data_003_snippets(self):
        self.assertEqual(sorted(str(p) for p in People.objects.all()),
                         sorted(["Roberta Johnson", "Olivia Ava", "Lightnin' Hopkins", "Muddy Waters"]))
        self.assertEqual((FooterText.objects.count(), Country.objects.count(), BreadType.objects.count(), BreadIngredient.objects.count()),
                         (1, 25, 18, 5))

    @covers("F-DATA-004", test_id="T-DATA-004-FUNC-001")
    def test_data_004_streamfield_block_usage(self):
        usage = Counter()
        for model in (HomePage, StandardPage, GalleryPage, FormPage, BlogPage, BreadPage, LocationPage):
            for page in model.objects.all():
                usage.update(block.block_type for block in page.body)
        self.assertEqual(dict(usage), {"paragraph_block": 24, "image_block": 9, "block_quote": 1, "heading_block": 3})

    @covers("F-DATA-004", "F-COMMON-007", test_id="T-DATA-004-REG-001")
    def test_data_004_every_page_renders_the_same_as_the_original(self):
        # 본문(StreamField) 보존: 공개된 30개 페이지의 화면(제목 · 메뉴 · 경로 · main 글자)을 원본 출력과 비교
        self.assertEqual(snapshots.snapshot_pages(self.client), snapshots.expected("s0_pages.json"))

    @covers("F-DATA-005", test_id="T-DATA-005-FUNC-001")
    def test_data_005_user_generated_records(self):
        form_page = FormPage.objects.get()
        submissions = form_page.get_submission_class().objects.all()
        self.assertEqual(submissions.count(), 1)
        self.assertEqual(sorted(Query.objects.values_list("query_string", flat=True)), ["chocolate", "circus", "london"])

    @covers("F-DATA-006", test_id="T-DATA-006-FUNC-001")
    def test_data_006_site_settings(self):
        site = Site.objects.get()
        self.assertEqual((site.hostname, site.port, site.site_name, site.is_default_site, site.root_page.title),
                         ("127.0.0.1", 8000, "Wagtail Bakery", True, "Welcome to the Wagtail Bakery!"))
