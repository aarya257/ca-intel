"""Run from backend with python -m unittest app.services.ingestion.test_pdf_parser -v."""
import unittest
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pymupdf

from app.services.query_intel.extractor import analyse_query
from . import pdf_parser as parser
from .redaction import clean_and_mask

NOTICE = "Notice u/s 143(2) for AY 2025-26.\nDemand INR 12,500. Reply by 28/12/2026."


def make_pdf(*texts, scan=(), header=False, encrypted=False):
    """Use only synthetic input. The scanned pages contain raster images."""
    with pymupdf.open() as doc:
        for number, text in enumerate(texts, 1):
            page = doc.new_page(width=540, height=220)
            if number in scan:
                with pymupdf.open() as source:
                    original = source.new_page(width=540, height=220)
                    original.insert_text((28, 65), text, fontsize=18)
                    image = original.get_pixmap(dpi=200).tobytes("png")
                page.insert_image(page.rect, stream=image)
                if header:
                    page.insert_text((28, 20), "Document header")
            elif text:
                page.insert_text((28, 65), text, fontsize=18)
        if encrypted:
            return doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256,
                               owner_pw="test-owner", user_pw="test-user")
        return doc.tobytes()


class PDFTests(unittest.TestCase):
    def test_native_matches_query_intel(self):
        with patch.object(parser, "_ocr", side_effect=AssertionError):
            parsed = parser.parse_pdf(make_pdf(NOTICE + "\nPAN ABCDE1234F"))
        self.assertEqual(parsed.ocr_pages, ())
        self.assertIn("[PAN]", parsed.text)
        self.assertNotIn("ABCDE1234F", parsed.text)
        self.assertNotIn("Notice", repr(parsed))
        intel = analyse_query(parsed.text)
        self.assertEqual(intel, analyse_query(NOTICE))
        self.assertEqual((intel.category, intel.section, intel.tax_year),
                         ("notice", "143(2)", "AY 2025-26"))
        self.assertEqual(intel.deadline, date(2026, 12, 28))
        self.assertEqual(intel.amount, Decimal("12500"))

    def test_scan_only(self):
        result = parser.parse_pdf(make_pdf(NOTICE, scan=(1,)))
        self.assertEqual(result.ocr_pages, (1,))
        self.assertEqual(analyse_query(result.text), analyse_query(NOTICE))

    def test_mixed_with_header(self):
        data = make_pdf(*NOTICE.splitlines(), scan=(2,), header=True)
        result = parser.parse_pdf(data)
        self.assertEqual(result.page_count, 2)
        self.assertEqual(result.ocr_pages, (2,))
        self.assertLess(result.text.index("143(2)"), result.text.index("12,500"))
        self.assertEqual(analyse_query(result.text), analyse_query(NOTICE))

    def test_masking(self):
        text = "ABCDE 1234 F ABCD-12345-E 2345 6789 1234 +91 98765 43210 a@example.org"
        self.assertEqual(clean_and_mask(text), "[PAN] [TAN] [AADHAAR] [PHONE] [EMAIL]")
        self.assertEqual(clean_and_mask("  Reply   by 28/12/2026.\n\nAY 2025-26"),
                         "Reply by 28/12/2026.\nAY 2025-26")

    def test_labelled_name(self):
        self.assertEqual(clean_and_mask("Name of Assessee: Test Person\nAY 2025-26"),
                         "[NAME]\nAY 2025-26")

    def test_bad_inputs(self):
        for data in (b"", b"plain text", b"%PDF-broken", make_pdf(NOTICE, encrypted=True)):
            with self.subTest(length=len(data)), self.assertRaises(parser.IngestionError):
                parser.parse_pdf(data)

    def test_blank_second_page_never_returns_partial_text(self):
        with self.assertRaisesRegex(parser.IngestionError, "Page 2"):
            parser.parse_pdf(make_pdf(NOTICE, ""))

    def test_ocr_unavailable(self):
        with patch.object(pymupdf.Page, "get_textpage_ocr", side_effect=RuntimeError):
            with self.assertRaisesRegex(parser.IngestionError, "OCR failed on page 1"):
                parser.parse_pdf(make_pdf("Example notice", scan=(1,)))

    def test_limits_never_truncate(self):
        data = make_pdf(NOTICE, NOTICE)
        for limit in ("MAX_BYTES", "MAX_CHARS", "MAX_PAGES"):
            with patch.object(parser, limit, 1), self.assertRaises(parser.IngestionError):
                parser.parse_pdf(data)

    def test_unreadable_text(self):
        self.assertFalse(parser._readable("\ufffd\ue000\x01abcdef"))
        self.assertFalse(parser._readable("!?!?!?"))


if __name__ == "__main__":
    unittest.main()
