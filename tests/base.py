"""공통 Fixture — 기능 ID 표시(covers), S0/S1 기반 TestCase, 시각 고정(notes/TEST_STANDARD.md §3-2, §4)."""
from contextlib import contextmanager
from unittest import mock

from django.db import transaction
from django.test import TestCase, tag

from tests import factories


def covers(*feature_ids, test_id=None, quirk=False):
    """테스트 메서드에 기능 ID · 테스트 ID를 태그로 붙인다. 🐞 원본 특성은 quirk=True.

    예) @covers("F-BLOG-003", test_id="T-BLOG-003-FUNC-001")
        manage.py test --tag F-BLOG-003   처럼 선별 실행한다.
    """
    tags = list(feature_ids)
    if test_id:
        tags.append(test_id)
    if quirk:
        tags.append("quirk")
    return tag(*tags)


@contextmanager
def frozen_now(moment):
    """locations 모델이 보는 「지금」을 고정한다(서버 로컬 시각을 쓰는 영업 상태 판단 — F-LOCATION-004)."""
    with mock.patch("bakerydemo.locations.models.datetime") as fake:
        fake.now.return_value = moment
        yield


class _Rollback(Exception):
    pass


@contextmanager
def isolated():
    """subTest 한 행 안에서 만든 · 바꾼 데이터를 행이 끝나면 되돌린다(케이스끼리 상태가 새지 않게)."""
    try:
        with transaction.atomic():
            yield
            raise _Rollback()
    except _Rollback:
        pass


class S0TestCase(TestCase):
    """원본 예제 데이터(페이지 31 · 이미지 37)를 읽기 전용으로 쓰는 테스트의 바탕."""

    @classmethod
    def setUpTestData(cls):
        factories.load_s0()


class S1TestCase(TestCase):
    """최소 사이트를 바탕으로 Factory로 필요한 데이터만 더하는 테스트의 바탕. cls.tree에 주요 페이지."""

    @classmethod
    def setUpTestData(cls):
        cls.tree = factories.make_site_tree()
