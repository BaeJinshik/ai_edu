"""Factory — 도메인별 테스트 데이터 생성 공통화(notes/TEST_STANDARD.md §3-3).

모든 인자에 기본값이 있고 필요한 것만 재정의한다. 의존 데이터(인덱스 · 스니펫)는 없으면 만든다.
시각은 인자로 받고 기본값은 고정 시각이다(`now()` 금지). StreamField 본문은 JSON 문자열로 넣는다
(2.16 텍스트 저장과 8.1 JSON 저장 양쪽에서 받아들여지는 형태).
"""
import json
import types
from datetime import datetime, time, timezone as dt_timezone
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.utils.text import slugify

from wagtail.images.models import Image

from bakerydemo.base.models import (
    FooterText, FormField, FormPage, GalleryPage, HomePage, People, StandardPage,
)
from bakerydemo.blog.models import BlogIndexPage, BlogPage, BlogPeopleRelationship
from bakerydemo.breads.models import BreadIngredient, BreadPage, BreadsIndexPage, BreadType, Country
from bakerydemo.locations.models import LocationOperatingHours, LocationPage, LocationsIndexPage

from tests.compat import Collection, Page, Site

FIXED_PUBLISHED = datetime(2019, 1, 1, 12, 0, tzinfo=dt_timezone.utc)
S0_FIXTURE = Path(settings.PROJECT_DIR) / "base" / "fixtures" / "bakerydemo.json"
DAYS = ("MON", "TUES", "WED", "THUR", "FRI", "SAT", "SUN")

DEFAULT_FORM_FIELDS = (
    # (label, field_type, required, choices, default_value)
    ("Subject", "singleline", True, "", ""),
    ("Your Name", "singleline", True, "", ""),
    ("Your Email", "email", True, "", "you@example.com"),
    ("Purpose", "dropdown", True, "Comment, Question, Feedback", ""),
    ("Body", "multiline", True, "", ""),
)


def body_json(blocks=()):
    """StreamField 본문 값: [{"type": ..., "value": ...}, ...] 를 JSON 문자열로."""
    return json.dumps([dict(type=t, value=v) for t, v in blocks])


def reindex():
    """페이지를 만든 뒤 검색 색인을 갱신한다(색인 상태가 검색 결과에 영향을 준다)."""
    call_command("update_index", verbosity=0)


def _reset_wagtail_defaults():
    """마이그레이션이 만든 기본 사이트 · 환영 페이지를 지운다(원본 `load_initial_data`와 같은 정리)."""
    Site.objects.all().delete()
    root = Page.objects.get(depth=1)
    for child in list(root.get_children()):
        child.delete()
    return Page.objects.get(depth=1)


def make_person(first="Pat", last="Baker", job="Baker"):
    person, _ = People.objects.get_or_create(first_name=first, last_name=last, defaults={"job_title": job})
    return person


def make_collection(name):
    return Collection.get_first_root_node().add_child(name=name)


def make_image(title="image", collection=None):
    """이미지 행만 만든다(파일은 만들지 않음 — 화면의 {% image %}는 파일이 없어도 렌더링된다)."""
    kwargs = {"title": title, "file": "original_images/%s.png" % slugify(title), "width": 10, "height": 10}
    if collection is not None:
        kwargs["collection"] = collection
    return Image.objects.create(**kwargs)


def _add(parent, page):
    # 부모를 DB에서 다시 읽는다: isolated() 롤백 뒤 메모리의 parent.numchild가 낡아 있을 수 있다
    Page.objects.get(pk=parent.pk).add_child(instance=page)
    return page


def make_blog_post(index, title, date=None, tags=(), authors=(), intro="", body=None, live=True, slug=None, published_at=None):
    post = BlogPage(
        title=title, slug=slug or slugify(title), introduction=intro, date_published=date, live=live,
        first_published_at=published_at or FIXED_PUBLISHED, body=body if body is not None else body_json(),
    )
    _add(index, post)
    if tags:
        for name in tags:
            post.tags.add(name)
        post.save()
    for order, person in enumerate(authors):
        BlogPeopleRelationship.objects.create(page=post, people=person, sort_order=order)
    return post


def make_bread(index, title, origin=None, bread_type=None, ingredients=(), published_at=None, slug=None, live=True, body=None):
    bread = BreadPage(
        title=title, slug=slug or slugify(title), live=live, introduction="",
        first_published_at=published_at or FIXED_PUBLISHED, body=body if body is not None else body_json(),
    )
    if origin:
        bread.origin = Country.objects.get_or_create(title=origin)[0]
    if bread_type:
        bread.bread_type = BreadType.objects.get_or_create(title=bread_type)[0]
    _add(index, bread)
    if ingredients:
        for name in ingredients:
            bread.ingredients.add(BreadIngredient.objects.get_or_create(name=name)[0])
        bread.save()
    return bread


def make_location(index, title, lat_long="64.144018, -21.950953", address="Address 1", hours=None, slug=None, live=True):
    """hours: {"MON": ("09:00", "18:00"), "SUN": None}  (None = 휴무: 시간 없음 · closed=True)."""
    location = LocationPage(title=title, slug=slug or slugify(title), address=address, lat_long=lat_long, live=live,
                            introduction="", body=body_json())
    _add(index, location)
    for order, day in enumerate(DAYS):
        if hours is None or day not in hours:
            continue
        value = hours[day]
        if value is None:
            LocationOperatingHours.objects.create(location=location, day=day, closed=True, sort_order=order)
        else:
            opening, closing = (time(*map(int, part.split(":"))) for part in value)
            LocationOperatingHours.objects.create(location=location, day=day, opening_time=opening,
                                                  closing_time=closing, closed=False, sort_order=order)
    return location


def make_form_page(parent, fields=DEFAULT_FORM_FIELDS, title="Contact Us", slug="contact-us", show_in_menus=True):
    page = FormPage(
        title=title, slug=slug, body=body_json(), to_address="us@example.com", from_address="you@example.com",
        subject="Contact message from Wagtail Demo site",
        thank_you_text="<p>Thanks!</p><p>We've received your message and will get back to you shortly.</p>",
        show_in_menus=show_in_menus,
    )
    _add(parent, page)
    for order, (label, field_type, required, choices, default) in enumerate(fields):
        FormField.objects.create(page=page, sort_order=order, label=label, field_type=field_type,
                                 required=required, choices=choices, default_value=default)
    return page


def make_site_tree(hostname="testserver", menu=True):
    """S1 최소 사이트: 사이트 + 홈 + 인덱스 6개(빵 · 매장 · 블로그 · 갤러리 · 문의 · About)."""
    root = _reset_wagtail_defaults()
    home = _add(root, HomePage(title="Home", slug="home", hero_text="Hero text", hero_cta="Learn more", live=True))
    Site.objects.create(hostname=hostname, port=80, root_page=home, is_default_site=True, site_name="Test Bakery")
    home = Page.objects.get(pk=home.pk).specific
    breads = _add(home, BreadsIndexPage(title="Breads", slug="breads", introduction="Breads intro", show_in_menus=menu))
    locations = _add(home, LocationsIndexPage(title="Locations", slug="locations", introduction="Locations intro", show_in_menus=menu))
    blog = _add(home, BlogIndexPage(title="Blog", slug="blog", introduction="Blog intro", show_in_menus=menu))
    gallery = _add(home, GalleryPage(title="Gallery", slug="gallery", introduction="Gallery intro", body=body_json(), show_in_menus=menu))
    contact = make_form_page(home, show_in_menus=menu)
    about = _add(home, StandardPage(title="About", slug="about", introduction="About intro", body=body_json(), show_in_menus=menu))
    # 전체 저장(home.save())은 메모리의 낡은 numchild를 DB에 덮어써 get_children()을 깨뜨리므로 필요한 필드만 갱신한다
    HomePage.objects.filter(pk=home.pk).update(
        featured_section_1=breads, featured_section_1_title="Breads",
        featured_section_2=locations, featured_section_2_title="Locations",
        featured_section_3=blog, featured_section_3_title="Blog")
    home = Page.objects.get(pk=home.pk).specific
    return types.SimpleNamespace(home=home, breads=breads, locations=locations, blog=blog, gallery=gallery,
                                 contact=contact, about=about)


def load_s0():
    """S0 원본 예제 데이터: 원본 `load_initial_data`와 같은 정리 뒤 픽스처를 올리고 색인을 만든다(미디어 파일 복사는 안 함)."""
    Site.objects.filter(hostname="localhost").delete()
    for page in list(Page.objects.filter(title="Welcome to your new Wagtail site!")):
        page.delete()
    call_command("loaddata", str(S0_FIXTURE), verbosity=0)
    reindex()


def make_footer_text(body="<p>Footer</p>"):
    FooterText.objects.all().delete()
    return FooterText.objects.create(body=body)
