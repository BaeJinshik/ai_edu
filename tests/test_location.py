"""LOCATION — 매장 (F-LOCATION-001 ~ 005). 기대값: notes/FEATURE_CHECKLIST.md (원본이 실제로 낸 결과)."""
import re
from datetime import datetime

from tests import factories as f
from tests.base import S0TestCase, S1TestCase, covers, frozen_now
from tests.compat import Page
from tests.helpers import get_soup, location_hours, location_list, location_status, text_of

OPEN = "This location is currently open"
CLOSED = "Sorry, this location is currently closed"

S0_LOCATIONS = [  # (제목, 주소, Map 링크의 좌표) — 제목순
    ("Akranes", "Skagabraut 43, 300 Akranes, Iceland", "64.3214253,-22.0674947"),
    ("Hof", "Hof 2, Lækjarhús, 785 Öræfi, Iceland", "63.9095213,-16.7093877"),
    ("Höfn", "Hafnarbraut, 780 Höfn í Hornafirði, Iceland", "64.2518583,-15.2037097"),
    ("Reykjavik", "Laugavegur 36, 101 Reykjavík, Iceland", "64.144018, -21.950953"),
    ("Selfoss", "Eyravegur, 800 Selfoss, Iceland", "63.9375899, -21.0419085"),
    ("Vik", "Klettsvegi 1, 870 Vík, Iceland", "63.419061,-19.0064982"),
]
AKRANES_HOURS = [("MON", "9 a.m. - 6 p.m."), ("TUES", "9 a.m. - 8 p.m."), ("WED", "6 a.m. - 6 p.m."),
                 ("THUR", "9 a.m. - 10 p.m."), ("FRI", "9 a.m. - 6 p.m."), ("SAT", "9 a.m. - 1 p.m."), ("SUN", "Closed")]


def at(day_of_month, hour, minute=0, second=0, micro=0):
    """2026-12-14(월) 기준 날짜의 시각: 14=월 15=화 16=수 17=목 18=금 19=토 20=일."""
    return datetime(2026, 12, day_of_month, hour, minute, second, micro)


class LocationOnExampleData(S0TestCase):

    @covers("F-LOCATION-001", test_id="T-LOCATION-001-FUNC-001")
    def test_location_001_list_ordered_by_title_with_map_links(self):
        rows = location_list(get_soup(self.client, "/locations/"))
        self.assertEqual([(r["title"], r["address"]) for r in rows], [(t, a) for t, a, _ in S0_LOCATIONS])
        self.assertEqual([r["map"] for r in rows], ["https://google.com/maps/?q=%s" % q for _, _, q in S0_LOCATIONS])

    @covers("F-LOCATION-001", test_id="T-LOCATION-001-FUNC-002", quirk=True)
    def test_location_001_quirk_titles_differ_from_urls(self):
        # 🐞 제목과 주소(slug)가 데이터상 다르다: 링크는 slug 기준
        links = {text_of(a): a.get("href") for a in get_soup(self.client, "/locations/").select("div.location-list-item > a")}
        self.assertEqual((links["Hof"], links["Vik"], links["Selfoss"]),
                         ("/locations/new-york/", "/locations/london/", "/locations/wellington/"))

    @covers("F-LOCATION-002", test_id="T-LOCATION-002-FUNC-001")
    def test_location_002_detail_basics(self):
        soup = get_soup(self.client, "/locations/akranes/")
        self.assertEqual(text_of(soup.find("h1")), "Akranes")
        self.assertEqual(text_of(soup.find("address")), "Skagabraut 43, 300 Akranes, Iceland")
        self.assertIsNotNone(soup.select_one("div#map"))

    @covers("F-LOCATION-003", test_id="T-LOCATION-003-FUNC-001")
    def test_location_003_hours_table(self):
        cases = [
            ("every day listed, Sunday closed", "/locations/akranes/", AKRANES_HOURS),
            ("closed day in the middle (Vik: Friday)", "/locations/london/",
             [("MON", "6 a.m. - 8 p.m."), ("TUES", "5 a.m. - 9 p.m."), ("WED", "8 a.m. - 6 p.m."), ("THUR", "7 a.m. - 7 p.m."),
              ("FRI", "Closed"), ("SAT", "7 a.m. - 7 p.m."), ("SUN", "9 a.m. - noon")]),  # 12시는 「noon」으로 표시
        ]
        for case_id, url, expected in cases:
            with self.subTest(case_id):
                self.assertEqual(location_hours(get_soup(self.client, url)), expected)

    @covers("F-LOCATION-004", test_id="T-LOCATION-004-FUNC-001")
    def test_location_004_open_status_boundaries(self):
        # 월요일 09:00–18:00 (양 끝 포함: __lte / __gte)
        cases = [
            ("just before opening", at(14, 8, 59, 59), CLOSED),
            ("exactly at opening", at(14, 9, 0, 0), OPEN),
            ("midday", at(14, 12, 0), OPEN),
            ("exactly at closing", at(14, 18, 0, 0), OPEN),
            ("just after closing", at(14, 18, 0, 0, 1), CLOSED),
            ("wednesday midday (06–18)", at(16, 12, 0), OPEN),
            ("wednesday before 6", at(16, 5, 59), CLOSED),
            ("friday midday", at(18, 12, 0), OPEN),
            ("saturday exactly at 13:00", at(19, 13, 0, 0), OPEN),
            ("saturday after 13:00", at(19, 13, 0, 1), CLOSED),
            ("sunday (closed day)", at(20, 12, 0), CLOSED),
        ]
        for case_id, moment, expected in cases:
            with self.subTest(case_id), frozen_now(moment):
                self.assertEqual(location_status(get_soup(self.client, "/locations/akranes/")), expected)

    @covers("F-LOCATION-004", test_id="T-LOCATION-004-FUNC-002", quirk=True)
    def test_location_004_quirk_tuesday_and_thursday_are_never_open(self):
        # 🐞 코드가 strftime('%a').upper()(= TUE · THU)와 저장값(TUES · THUR)을 비교해 화 · 목요일에는 영업 중이어도 항상 closed
        cases = [("tuesday midday (09–20)", at(15, 12, 0)), ("thursday midday (09–22)", at(17, 12, 0))]
        for case_id, moment in cases:
            with self.subTest(case_id), frozen_now(moment):
                self.assertEqual(location_status(get_soup(self.client, "/locations/akranes/")), CLOSED)

    @covers("F-LOCATION-005", test_id="T-LOCATION-005-FUNC-001")
    def test_location_005_coordinates_reach_the_map_script(self):
        cases = [("no space", "/locations/akranes/", "64.3214253", "-22.0674947"), ("with space", "/locations/reykjavik/", "64.144018", "-21.950953")]
        for case_id, url, lat, lng in cases:
            with self.subTest(case_id):
                html = self.client.get(url).content.decode("utf-8")
                self.assertRegex(html, r"lat:\s*%s" % re.escape(lat))
                self.assertRegex(html, r"lng:\s*%s" % re.escape(lng))


class LocationStates(S1TestCase):

    @covers("F-LOCATION-001", test_id="T-LOCATION-001-FUNC-003")
    def test_location_001_unpublished_location_leaves_list(self):
        keep = f.make_location(self.tree.locations, "Keep")
        gone = f.make_location(self.tree.locations, "Gone")
        Page.objects.filter(pk=gone.pk).update(live=False)
        self.assertEqual([r["title"] for r in location_list(get_soup(self.client, "/locations/"))], ["Keep"])
        self.assertIsNotNone(keep)

    @covers("F-LOCATION-003", "F-LOCATION-004", test_id="T-LOCATION-003-FUNC-002")
    def test_location_003_without_hours_rows_no_block_and_closed(self):
        f.make_location(self.tree.locations, "Nohours", slug="nohours")
        soup = get_soup(self.client, "/locations/nohours/")
        self.assertEqual(location_hours(soup), [])
        self.assertIsNone(soup.select_one("div.location-opening"))
        self.assertEqual(location_status(soup), CLOSED)
