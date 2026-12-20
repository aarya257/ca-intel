"""Run from backend with python -m unittest app.services.ingestion.test_email_parser -v."""
import unittest
from email.message import EmailMessage

from app.services.query_intel.extractor import analyse_query
from .email_parser import IngestionError, parse_email
from .test_pdf_parser import NOTICE, make_pdf


def message(body="Please review the attached document."):
    mail = EmailMessage()
    mail["From"] = "Example Person <person@example.org>"
    mail["Subject"] = "Request for help"
    mail.set_content(body)
    return mail


def attach(mail, data, kind="pdf"):
    mail.add_attachment(data, maintype="application", subtype=kind, filename="test." + kind)


class EmailTests(unittest.TestCase):
    def test_plain(self):
        mail = message("ITR for AY 2025-26? Contact me at demo@example.org.")
        mail.replace_header("Subject", "Question for ABCDE1234F")
        parsed = parse_email(mail.as_bytes())
        self.assertFalse(parsed.has_pdf)
        self.assertIn("[EMAIL]", parsed.text)
        self.assertIn("[PAN]", parsed.text)
        self.assertNotIn("example.org", parsed.text)
        self.assertNotIn("Example Person", parsed.text)
        self.assertEqual(analyse_query(parsed.text).category, "itr")

    def test_html_only(self):
        mail = message()
        mail.set_content('<head><style>notice</style></head><p>TDS under section 194C?</p>'
                         '<script>notice</script><a href="https://example.org">Read</a>',
                         subtype="html")
        text = parse_email(mail.as_bytes()).text
        self.assertNotIn("example.org", text)
        self.assertEqual(analyse_query(text).category, "tds")

    def test_prefers_plain(self):
        mail = message("ITR for AY 2025-26?")
        mail.add_alternative("<p>notice</p>", subtype="html")
        self.assertEqual(analyse_query(parse_email(mail.as_bytes()).text).category, "itr")

    def test_scanned_attachment(self):
        mail = message()
        attach(mail, make_pdf(NOTICE, scan=(1,)))
        result = parse_email(mail.as_bytes())
        self.assertTrue(result.has_pdf)
        self.assertEqual(result.ocr_pages, (1,))
        self.assertEqual(analyse_query(result.text), analyse_query(NOTICE))

    def test_ambiguous_or_unsupported_attachments(self):
        for kinds in (("pdf", "pdf"), ("zip",), ("octet-stream",)):
            mail = message()
            for kind in kinds:
                attach(mail, make_pdf(NOTICE), kind)
            with self.subTest(kinds=kinds), self.assertRaises(IngestionError):
                parse_email(mail.as_bytes())

    def test_invalid_pdf(self):
        mail = message()
        attach(mail, b"not a PDF")
        with self.assertRaises(IngestionError):
            parse_email(mail.as_bytes())

    def test_invalid_or_long_mail(self):
        for data in (b"", b"not mail", message("").as_bytes(), message("A" * 10001).as_bytes()):
            with self.subTest(length=len(data)), self.assertRaises(IngestionError):
                parse_email(data)


if __name__ == "__main__":
    unittest.main()
