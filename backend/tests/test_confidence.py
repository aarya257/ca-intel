import unittest

from app.services.query_intel.confidence import calculate_confidence
from app.services.query_intel.extractor import analyse_query


class ConfidenceTests(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(calculate_confidence([], []), 0.0)
        self.assertEqual(calculate_confidence(["section"], ["section"]), 0.0)
        self.assertEqual(calculate_confidence(["section"], []), 1.0)

    def test_duplicate_and_unrelated_fields(self):
        self.assertEqual(calculate_confidence(
            ["deadline", "amount", "amount"], ["deadline", "deadline", "other"]
        ), 0.5)

    def test_scoring_after_validation(self):
        result = analyse_query("Notice u/s 156 AY 2024-25 demand INR 0. Due by 31/02/2025")
        self.assertEqual(result.missing_fields, ["deadline"])
        self.assertEqual(result.confidence, 0.75)
        self.assertEqual(analyse_query("General question").confidence, 0.0)
