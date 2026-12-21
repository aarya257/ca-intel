import unittest

from app.services.query_intel.classifier import classify_query
from app.services.query_intel.extractor import analyse_query


class ClassificationTests(unittest.TestCase):
    def test_document_types(self):
        for text, subtype in [
            ("SHOW-CAUSE\nNOTICE for TDS", "show cause"),
            ("Notice of demand", "demand notice"),
            ("Defective return notice for ITR-2", "defective return"),
            ("Scrutiny notice", "scrutiny"),
            ("Re-assessment notice", "reassessment"),
            ("Penalty notice", "penalty"),
            ("Intimation letter", "intimation"),
            ("Summons", "summons"),
            ("Notice u/s 148A", "notice"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(classify_query(text), ("notice", subtype))

    def test_routing(self):
        for text, category in [
            ("I haven't received any notice. How do I file my ITR with TDS?", "itr"),
            ("No demand notice, only a Form-16A question", "tds"),
            ("I did not receive a tax notice. Help filing my return", "itr"),
            ("How to file a TDS return?", "tds"),
            ("Correct TDS mismatch in my ITR", "tds"),
            ("Submit Form 26Q", "tds"),
            ("E-file my income tax return", "itr"),
            ("What is the notice period for resignation?", "other"),
            ("Please review my accounts", "other"),
            ("", "other"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(classify_query(text), (category, None))

    def test_document_overrides_filing(self):
        result = analyse_query("No penalty notice, but a scrutiny notice after filing my ITR")
        self.assertEqual((result.category, result.notice_type), ("notice", "scrutiny"))

    def test_ambiguous_return_topics(self):
        for text, expected in [
            ("File my return for TDS", "tds"),
            ("How to file a revised return?", "itr"),
            ("Please file my returns for GST", "other"),
            ("I filed my ITR but TDS is missing", "tds"),
            ("File my ITR with TDS", "itr"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(classify_query(text).category, expected)

    def test_notice_context(self):
        for text, expected in [
            ("Notice not received, help with TDS", ("tds", None)),
            ("Notice was not issued. File my ITR", ("itr", None)),
            ("I received two notices", ("notice", "notice")),
            ("I got a notice from my landlord", ("other", None)),
            ("Notice of penalty", ("notice", "penalty")),
            ("Scrutiny notice not received, but summons arrived", ("notice", "summons")),
        ]:
            with self.subTest(text=text):
                self.assertEqual(classify_query(text), expected)
