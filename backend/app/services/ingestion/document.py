"""Single entry point for in-memory client uploads. No storage or network I/O."""
from pathlib import PurePath

from .email_parser import ParsedEmail, parse_email
from .pdf_parser import IngestionError, ParsedPDF, parse_pdf


def ingest_document(filename: str, data: bytes) -> ParsedPDF | ParsedEmail:
    """Route one PDF or saved email and return the original parser result.

    Both results expose .text and .ocr_pages. The filename is never opened.
    Raise IngestionError on unsupported input. Review masking before sending
    client text to any external service.
    """
    if not isinstance(filename, str) or not filename.strip():
        raise IngestionError("A filename is required.")
    if not isinstance(data, bytes) or not data:
        raise IngestionError("Expected nonempty file bytes.")

    suffix = PurePath(filename).suffix.casefold()
    if suffix == ".pdf":
        return parse_pdf(data)
    if suffix == ".eml":
        if data.lstrip().startswith(b"%PDF-"):
            raise IngestionError("A PDF was supplied with an email filename.")
        return parse_email(data)
    raise IngestionError("Supported file types are .pdf and .eml.")
