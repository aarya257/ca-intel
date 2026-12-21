import unittest
from app.services.retrieval.prototype_search import retrieve

class TestRetrieval(unittest.TestCase):

    def test_exact_section(self):
        results = retrieve("Notice under section 139(9)")
        self.assertEqual(results[0].section, "139(9)")

    def test_keyword(self):
        results = retrieve("Scrutiny notice")
        self.assertEqual(results[0].section, "143(2)")

    def test_semantic(self):
        results = retrieve("There is a mistake in my filed ITR")
        self.assertTrue(len(results) > 0)

    def test_irrelevant(self):
        results = retrieve("I want to buy a car")
        self.assertEqual(len(results), 0)

    def test_limit(self):
        results = retrieve("Calculation error", k=1)
        self.assertEqual(len(results), 1)