import unittest
from datetime import date
from decimal import Decimal

from app.schemas.contracts import QueryIntel
from app.services.query_intel.extractor import analyse_query
from app.services.query_intel.validator import validate_intel


class ValidationTests(unittest.TestCase):
    def test_notice_formats(self):
        result = analyse_query("Notice A.Y. 2024-25. Due date for response: 31st March, 2025")
        self.assertEqual(result.tax_year, "AY 2024-25")
        self.assertEqual(result.deadline, date(2025, 3, 31))
        self.assertEqual(analyse_query("Notice Tax Year 2026-27").tax_year, "Tax Year 2026-27")

    def test_conflicting_or_invalid_evidence(self):
        for text in ("Deadline 2025-04-01. Reply by 31/02/2025", "Reply within 15 days"):
            self.assertIsNone(analyse_query("Notice " + text).deadline)
        self.assertIsNone(analyse_query("Notice AY 2024-26").tax_year)
        self.assertIsNone(analyse_query("Notice demand -1000").amount)
        self.assertIsNone(analyse_query("Notice demand 1000, demand 2000").amount)

    def test_repeated_dates(self):
        result = analyse_query("Notice date of compliance 1/4/2025. Reply by 2025-04-01")
        self.assertEqual(result.deadline, date(2025, 4, 1))

    def test_validation_preserves_original(self):
        raw = QueryIntel(category="notice", section="99", sections=["143", "156"],
                         tax_year="AY 2025-27", amount=Decimal("-1"))
        checked = validate_intel(raw)
        self.assertEqual(checked.missing_fields, ["section", "tax_year", "deadline", "amount"])
        self.assertEqual(raw.section, "99")
        self.assertEqual(validate_intel(checked), checked)

    def test_past_filing(self):
        self.assertEqual(analyse_query("I filed my return yesterday").category, "itr")
        self.assertEqual(analyse_query("I filed my return for GST").category, "other")
        self.assertEqual(analyse_query("I filed my return but TDS is missing").category, "tds")
