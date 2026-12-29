"""Integration checks for the shared upload entry point, using synthetic data."""
import unittest

from app.services.query_intel.extractor import analyse_query
from .document import ingest_document
from .pdf_parser import IngestionError
from .test_email_parser import attach, message
from .test_pdf_parser import NOTICE, make_pdf


class DocumentTests(unittest.TestCase):
    def test_pdf_routes_and_masks(self):
        result = ingest_document("notice.PDF", make_pdf(NOTICE + "\nPAN ABCDE1234F"))
        self.assertNotIn("ABCDE1234F", result.text)
        self.assertIn("[PAN]", result.text)
        self.assertEqual(result.ocr_pages, ())
        self.assertEqual(analyse_query(result.text), analyse_query(NOTICE))

    def test_email_without_attachment(self):
        data = message("ITR question from test@example.org").as_bytes()
        result = ingest_document("question.eml", data)
        self.assertFalse(result.has_pdf)
        self.assertNotIn("test@example.org", result.text)
        self.assertEqual(analyse_query(result.text).category, "itr")

    def test_email_with_scanned_pdf(self):
        mail = message()
        attach(mail, make_pdf(NOTICE, scan=(1,)))
        result = ingest_document("forwarded.EML", mail.as_bytes())
        self.assertTrue(result.has_pdf)
        self.assertEqual(result.ocr_pages, (1,))
        self.assertEqual(analyse_query(result.text), analyse_query(NOTICE))

    def test_empty_input(self):
        for filename, data in (("", b"x"), ("file.pdf", b""), ("file.eml", None)):
            with self.subTest(name=filename), self.assertRaises(IngestionError):
                ingest_document(filename, data)

    def test_unsupported_extension(self):
        for filename in ("file", "message.msg", "file.pdf.exe"):
            with self.subTest(name=filename), self.assertRaises(IngestionError):
                ingest_document(filename, make_pdf(NOTICE))

    def test_swapped_file_types(self):
        with self.assertRaises(IngestionError):
            ingest_document("mail.eml", make_pdf(NOTICE))
        with self.assertRaises(IngestionError):
            ingest_document("file.pdf", message().as_bytes())
