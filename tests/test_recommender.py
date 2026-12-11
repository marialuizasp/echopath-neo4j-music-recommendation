"""EchoPath recommender tests. Run: python -m unittest discover -s tests -v

Unit tests are offline. Optional live tests use Neo4j Aura only when
ECHOPATH_LIVE_TESTS=1 is set; they never modify the database.
"""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
from recommender import describe, get_recommendations  # noqa: E402


class ExplanationTests(unittest.TestCase):
    def test_all_evidence(self):
        text = describe({
            "sharedGenres": ["Rock", "Alternative"],
            "sharedMoods": ["Reflective"],
            "recommendedBy": [{"name": "Daniel", "sharedLikes": 1}],
        })
        self.assertIn("Alternative, Rock", text)
        self.assertIn("Reflective", text)
        self.assertIn("Daniel", text)

    def test_no_collaborative_claim_when_absent(self):
        text = describe({"sharedGenres": ["Indie"], "sharedMoods": [], "recommendedBy": []})
        self.assertIn("Indie", text)
        self.assertNotIn("similar listeners", text)

    def test_empty_evidence(self):
        self.assertEqual(describe({}), "No matching explanation signals found.")


class InputTests(unittest.TestCase):
    def test_empty_user(self):
        with self.assertRaises(ValueError):
            get_recommendations(" ")

    def test_invalid_limits(self):
        for limit in (0, -1, 101, 1.5):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    get_recommendations("U001", limit)


@unittest.skipUnless(os.getenv("ECHOPATH_LIVE_TESTS") == "1", "Live Neo4j test disabled")
class LiveDatabaseTests(unittest.TestCase):
    def test_clara_ranking_and_explanations(self):
        rows = get_recommendations("U003", 10)
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[0]["recommendedSong"], "Do I Wanna Know?")
        self.assertAlmostEqual(rows[0]["hybridScore"], 0.810, places=3)
        scores = [r["hybridScore"] for r in rows]
        self.assertEqual(scores, sorted(scores, reverse=True))
        for row in rows:
            self.assertGreaterEqual(row["hybridScore"], 0)
            self.assertLessEqual(row["hybridScore"], 1)
            self.assertTrue(row["explanation"])
        self.assertIn("Daniel", rows[0]["explanation"])

    def test_unknown_user(self):
        self.assertEqual(get_recommendations("NONEXISTENT_USER", 10), [])

    def test_limit(self):
        self.assertLessEqual(len(get_recommendations("U001", 3)), 3)


if __name__ == "__main__":
    unittest.main()
