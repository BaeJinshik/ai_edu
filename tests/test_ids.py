"""ID 규칙 · 매핑 일치 검사 — 하네스를 테스트로 구현한다(CLAUDE.md §5 · §7, notes/TEST_STANDARD.md §4).

검사: 형식 · 도메인 · 중복 · 끊어진 참조 · 체크리스트의 모든 기능에 테스트 · 매핑 파일과 태그 일치 · quirk 표시 일관성.
"""
import unittest
from collections import Counter, defaultdict

from tests import mapping

# 테스트로 만들지 않는 기능과 그 이유(사용자가 notes/keep.md에서 직접 확인한다)
NOT_TESTED = {
    "F-MENU-005": "☰ 열림 · 드롭다운은 브라우저 JS(jQuery · bootstrap.js) 동작이라 서버 테스트로 검증할 수 없다 — 사람이 브라우저로 확인(U-11)",
    "F-COMMON-012": "개발(DEBUG) 전용 정적 · 미디어 · 파비콘 서빙 — 테스트 러너는 DEBUG=False로 돈다",
}


class IdRules(unittest.TestCase):
    tests = mapping.collect_tests()
    checklist = mapping.checklist_features()

    def test_every_test_has_features_and_one_test_id(self):
        for t in self.tests:
            with self.subTest("%s.%s" % (t["cls"], t["name"])):
                self.assertTrue(t["features"], "covers(기능 ID) 데코레이터가 없다")
                self.assertTrue(t["test_id"], "test_id가 없다")

    def test_id_formats_and_domains(self):
        for t in self.tests:
            for feature in t["features"]:
                with self.subTest(feature):
                    match = mapping.FEATURE_ID.match(feature)
                    self.assertIsNotNone(match, "기능 ID 형식 위반")
                    self.assertIn(match.group(1), mapping.DOMAINS)
            with self.subTest(t["test_id"]):
                match = mapping.TEST_ID.match(t["test_id"] or "")
                self.assertIsNotNone(match, "테스트 ID 형식 위반")
                self.assertIn(match.group(1), mapping.DOMAINS)
                self.assertIn("F-%s-%s" % (match.group(1), match.group(2)), t["features"], "테스트 ID의 기능 번호가 covers 기능 ID에 없다")

    def test_test_ids_are_unique(self):
        counts = Counter(t["test_id"] for t in self.tests)
        self.assertEqual([i for i, n in counts.items() if n > 1], [])

    def test_no_dangling_feature_references(self):
        referenced = {f for t in self.tests for f in t["features"]}
        self.assertEqual(sorted(referenced - set(self.checklist)), [], "체크리스트에 없는 기능 ID를 참조한다")
        self.assertEqual(sorted(set(NOT_TESTED) - set(self.checklist)), [])

    def test_every_checklist_feature_has_a_test_or_a_reason(self):
        covered = {f for t in self.tests for f in t["features"]}
        missing = sorted(set(self.checklist) - covered - set(NOT_TESTED))
        self.assertEqual(missing, [], "테스트가 없는 기능")
        self.assertEqual(sorted(set(NOT_TESTED) & covered), [], "NOT_TESTED에 적었는데 테스트가 있다")

    def test_quirk_marker_matches_test_name(self):
        for t in self.tests:
            with self.subTest("%s.%s" % (t["cls"], t["name"])):
                self.assertEqual(t["quirk"], "_quirk_" in t["name"], "quirk=True와 이름의 `_quirk_`가 일치해야 한다")


class MapInSync(unittest.TestCase):
    """notes/FEATURE_MAP.md의 테스트 칸이 `covers(...)` 태그와 같다(코드 칸은 사람이 유지)."""

    def test_feature_map_matches_tags(self):
        rows = mapping.map_rows()
        if rows is None:
            self.skipTest("notes/FEATURE_MAP.md가 아직 없다")
        tagged = defaultdict(set)
        for t in mapping.collect_tests():
            for feature in t["features"]:
                tagged[feature].add(t["test_id"])
        self.assertEqual(sorted(rows), sorted(mapping.checklist_features()), "매핑의 기능 행이 체크리스트와 다르다")
        for feature, row in rows.items():
            with self.subTest(feature):
                if feature in NOT_TESTED:
                    self.assertEqual(row["tests"], set())
                else:
                    self.assertEqual(row["tests"], tagged[feature])
                self.assertTrue(row["code"], "코드 칸이 비어 있다")
