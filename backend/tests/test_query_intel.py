import unittest

from app.services.query_intel.extractor import analyse_query


class QueryIntelTests(unittest.TestCase):
    def test_notice_json(self):
        result = analyse_query(
            "Intimation u/s 143 (1), AY 2024-25. Demand of INR 1,23,456.70. "
            "Issued 01/02/2025. Reply by 28/02/2025."
        ).model_dump(mode="json")
        self.assertEqual(result["notice_type"], "intimation")
        self.assertEqual(result["tax_year"], "AY 2024-25")
        self.assertEqual(result["amount"], "123456.70")
        self.assertEqual(result["deadline"], "2025-02-28")
        self.assertEqual(result["missing_fields"], [])

    def test_missing_and_invalid(self):
        result = analyse_query("TDS notice dated 2025-01-01. Due date: 31/02/2025")
        self.assertEqual(result.category, "notice")
        self.assertEqual(result.missing_fields, ["section", "tax_year", "deadline", "amount"])

    def test_conflicts(self):
        result = analyse_query(
            "Notice section 148A and section 149. Reply by 1 May 2025. "
            "Deadline: 2025-05-02. Demand Rs 2 lakh."
        )
        self.assertIsNone(result.section)
        self.assertIsNone(result.deadline)
        self.assertEqual(result.amount, 200000)
        self.assertEqual(result.sections, ["148A", "149"])

    def test_categories(self):
        self.assertEqual(analyse_query("File my ITR-2").category, "itr")
        result = analyse_query("TDS section 194C FY 2025-2026")
        self.assertEqual((result.category, result.section, result.tax_year),
                         ("tds", "194C", "FY 2025-26"))
        result = analyse_query("Help with accounting")
        self.assertEqual(result.category, "other")
        self.assertIsNone(result.section)

    def test_zero_and_leap_day(self):
        result = analyse_query("Notice sec. 148A(b) deadline 29 Feb 2024 demand ₹0")
        self.assertEqual(result.deadline.isoformat(), "2024-02-29")
        self.assertEqual(result.amount, 0)
        self.assertEqual(result.missing_fields, ["tax_year"])

    def test_primary_reference(self):
        result = analyse_query("Demand notice u/s 156 referring to sections 143(1), 148A and 156")
        self.assertEqual(result.sections, ["156", "143(1)", "148A"])
        self.assertEqual(result.section, "156")
        self.assertEqual(result.notice_type, "demand notice")
        self.assertEqual(result.confidence, 0.25)

    def test_scaled_amounts(self):
        self.assertEqual(analyse_query("Demand 2.5 lakh").amount, 250000)
        self.assertEqual(analyse_query("Demand INR 1.25 crores").amount, 12500000)
        self.assertIsNone(analyse_query("Demand 2 lakhs, demand 3 lakhs").amount)
        self.assertIsNone(analyse_query("Demand 10%").amount)

    def test_context_and_coverage(self):
        result = analyse_query("No notice, how do I file my return?")
        self.assertEqual(result.category, "itr")
        self.assertEqual(result.missing_fields, ["tax_year"])
        result = analyse_query("Tax deducted from salary FY 2025-26")
        self.assertEqual(result.category, "tds")
        self.assertEqual(result.missing_fields, ["section"])
        self.assertEqual(result.confidence, 0.5)
