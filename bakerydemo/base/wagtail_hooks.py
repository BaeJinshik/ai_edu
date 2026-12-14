"""관리 화면(/admin/) 메뉴 등록은 비워 둔다.

원본(Wagtail 2.16)은 `wagtail.contrib.modeladmin`으로 「Bread Categories」 · 「Bakery Misc」 메뉴 그룹을 등록했다.
`wagtail.contrib.modeladmin`은 Wagtail 6.0에서 제거되어(외부 패키지 `wagtail-modeladmin`으로 분리) 이 등록을 지웠다.
`/admin/`은 이 챌린지의 범위 밖이고 유저 화면 · API에는 영향이 없다(결정: notes/decisions.md, 추천안 ①).
스니펫(People · FooterText · Country · BreadType · BreadIngredient)은 `@register_snippet`으로 관리 화면의 Snippets에서 계속 다룬다.
"""
