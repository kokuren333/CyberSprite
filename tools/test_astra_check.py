import unittest
from unittest.mock import patch

from tools.astra_check import check


class AstraCheck(unittest.TestCase):
    def run_case(self, width=8, rev=1, errors=0):
        info = {"revision": 1, "warnings": [], "result": {"summary": {
            "revision": 1, "width": width, "height": 16, "frames": 2,
            "platform": None, "palette_size": 8}}}
        report = {"revision": rev, "warnings": [], "result": {
            "revision": rev, "ok": not errors, "counts": {"error": errors},
            "issues": []}}
        with patch("tools.astra_check.read", side_effect=[info, report]):
            return check("unused")

    def test_plane(self):
        self.assertEqual(self.run_case()["raw_bytes_per_full_plane"], {"2bpp": 32, "4bpp": 64})
        self.assertIsNone(self.run_case(9)["raw_bytes_per_full_plane"])

    def test_failure(self):
        self.assertFalse(self.run_case(errors=1)["validation_ok"])
        with self.assertRaises(ValueError):
            self.run_case(rev=2)
