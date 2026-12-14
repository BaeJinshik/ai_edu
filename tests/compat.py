"""버전 호환 계층 — 테스트 코드는 Wagtail의 판마다 다른 import 경로를 여기서만 가져온다.

같은 테스트가 원본(Wagtail 2.16 · Django 4.0 · Python 3.10)과 목표(Wagtail 8.1 · Django 6.0 · Python 3.12)에서
모두 돌아야 하므로, 새 경로를 먼저 시도하고 없으면 옛 경로를 쓴다(notes/TEST_STANDARD.md §3-1).
베이스라인 뒤에는 이 파일을 고치지 않는다.
"""
import importlib


def _first(*paths):
    for path in paths:
        module_name, attr = path.rsplit(".", 1)
        try:
            return getattr(importlib.import_module(module_name), attr)
        except (ImportError, AttributeError):
            continue
    raise ImportError("none of these import paths worked: %s" % (paths,))


Page = _first("wagtail.models.Page", "wagtail.core.models.Page")
Site = _first("wagtail.models.Site", "wagtail.core.models.Site")
Collection = _first("wagtail.models.Collection", "wagtail.core.models.Collection")
Query = _first("wagtail.contrib.search_promotions.models.Query", "wagtail.search.models.Query")
QueryDailyHits = _first("wagtail.contrib.search_promotions.models.QueryDailyHits", "wagtail.search.models.QueryDailyHits")
