"""`{% load wagtailfontawesome %}` · `{% fontawesome_css %}`를 프로젝트 안에서 제공한다.

PyPI 패키지 `wagtailfontawesome`(1.2.1, 2020-01)은 관리 화면용 `wagtail_hooks.py`가 Wagtail 2.0 이전 경로를 import해
Wagtail 8.1에서 불러올 수 없다. 이 프로젝트의 유저 화면이 쓰는 것은 아래 태그와 정적 파일(FontAwesome 4.7.0:
글꼴 SIL OFL 1.1 · CSS MIT)뿐이라, 같은 이름의 태그와 같은 URL의 정적 파일(`static/wagtailfontawesome/`)로 대신한다.
출력 HTML은 패키지와 같다. 결정 기록: notes/decisions.md.
"""
from django import template
from django.conf import settings
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def fontawesome_css():
    """Font Awesome CSS의 <link> 태그."""
    return format_html('<link rel="stylesheet" href="{}wagtailfontawesome/css/fontawesome.css">', settings.STATIC_URL)
