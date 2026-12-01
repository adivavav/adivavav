# Design by Diva
import hashlib
import unittest
from unittest.mock import patch
import stats

class SnapshotTests(unittest.TestCase):
    def test_retrieval_failure_preserves_snapshot(self):
        paths = [stats.ROOT / p for p in ("README.md", "assets/reef.svg", "assets/reef-static.svg", "assets/languages.svg", "data/snapshot.json")]
        def hashes():
            return [hashlib.sha256(p.read_bytes()).digest() for p in paths]
        before = hashes()
        with patch.object(stats,"curated",return_value=(["example"],{"Kotlin":1})), patch.object(stats,"calendar",side_effect=ValueError("incomplete")):
            with self.assertRaises(ValueError):
                stats.refresh()
        self.assertEqual(before, hashes())

    def test_reef_levels_stay_static(self):
        days = {"2026-11-30":[2,3]}
        for animated in (False,True):
            svg=stats.reef(days,animated)
            self.assertIn('fill="#9DBFD8"',svg)
            self.assertEqual("<animateTransform" in svg,animated)

if __name__ == "__main__":
    unittest.main()

