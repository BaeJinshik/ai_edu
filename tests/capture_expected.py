"""원본(.venv)이 실제로 낸 출력을 tests/expected/ 에 기록한다 — 베이스라인 때 한 번만 실행.

    $env:CAPTURE_EXPECTED = "1"
    .\\.venv\\Scripts\\python.exe manage.py test tests.capture_expected

이 파일 이름은 test*.py가 아니므로 평소의 `manage.py test tests`에는 포함되지 않는다.
기록한 뒤에는 `tests/expected/` 를 고치지 않는다(harness/CONTRACT.md 6절, harness/check.py가 확인).
"""
import os
import unittest

from tests import snapshots
from tests.base import S0TestCase


@unittest.skipUnless(os.environ.get("CAPTURE_EXPECTED") == "1", "베이스라인 때만 실행한다: CAPTURE_EXPECTED=1")
class CaptureExpected(S0TestCase):

    def test_capture_s0_snapshots(self):
        snapshots.write("s0_api.json", snapshots.snapshot_api(self.client))
        snapshots.write("s0_pages.json", snapshots.snapshot_pages(self.client))
