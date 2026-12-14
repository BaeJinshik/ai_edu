"""올린 실제 DB 확인 — 읽기 전용. 수 · 본문 블록 · 화면 30개 · API를 원본 스냅샷(tests/expected)과 비교한다.

    .\\.venv312\\Scripts\\python.exe manage.py shell -c "exec(open(r'notes\\ops\\verify_upgraded_db.py', encoding='utf-8').read())"

기대: 페이지 31(live 30) · 이미지 37 · 문서 0 · 문의 1 · 검색어 chocolate/circus/london · 본문 블록 paragraph 24 · image 9 ·
block_quote 1 · heading 3, 화면 30개 · API 36개가 스냅샷과 차이 0.
"""
import json
import sys
from collections import Counter
from pathlib import Path

from django.test import Client
from django.test.utils import setup_test_environment

from wagtail.contrib.search_promotions.models import Query
from wagtail.documents.models import Document
from wagtail.images.models import Image
from wagtail.models import Page

from bakerydemo.base.models import FormPage, GalleryPage, HomePage, StandardPage
from bakerydemo.blog.models import BlogPage
from bakerydemo.breads.models import BreadPage
from bakerydemo.locations.models import LocationPage

sys.path.insert(0, str(Path.cwd()))
setup_test_environment()
from tests import snapshots  # noqa: E402

print('페이지:', Page.objects.count(), '| live(루트 제외):', Page.objects.live().exclude(depth=1).count(), '| 이미지:', Image.objects.count(),
      '| 문서:', Document.objects.count())
print('문의 제출:', FormPage.objects.get().get_submission_class().objects.count(), '| 검색어:', sorted(Query.objects.values_list('query_string', flat=True)))
usage = Counter()
for model in (HomePage, StandardPage, GalleryPage, FormPage, BlogPage, BreadPage, LocationPage):
    for page in model.objects.all():
        usage.update(block.block_type for block in page.body)
print('본문 블록 사용량:', dict(usage))

client = Client()
actual = {'API': json.loads(json.dumps(snapshots.snapshot_api(client))), 'PAGES': json.loads(json.dumps(snapshots.snapshot_pages(client)))}
expected = {'API': snapshots.expected('s0_api.json'), 'PAGES': snapshots.expected('s0_pages.json')}
for name in ('API', 'PAGES'):
    bad = [k for k in sorted(set(actual[name]) | set(expected[name])) if actual[name].get(k) != expected[name].get(k)]
    print('%-6s 항목 %d개 중 스냅샷과 다른 것 %d개 %s' % (name, len(expected[name]), len(bad), bad[:6]))
