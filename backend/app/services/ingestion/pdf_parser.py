"""Local PDF ingestion. Review the masked output before sharing or storing it."""
import os
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

from .redaction import clean_and_mask

MAX_BYTES = 10 * 1024 * 1024
MAX_PAGES = 25
MAX_CHARS = 10_000
DPI = 300


class IngestionError(ValueError):
    """An input cannot be processed in full. Never include document text here."""


@dataclass(frozen=True)
class ParsedPDF:
    text: str = field(repr=False)
    page_count: int
    ocr_pages: tuple[int, ...]  # One-based page numbers for review.


def _readable(text: str) -> bool:
    chars = [c for c in text if not c.isspace()]
    if len(chars) < 5:
        return False
    bad = sum(c == "\ufffd" or unicodedata.category(c) in {"Cc", "Co"} for c in chars)
    return bad / len(chars) < 0.02 and sum(c.isalnum() for c in chars) >= len(chars) * 0.4


def _english_data() -> str | None:
    if folder := os.getenv("TESSDATA_PREFIX"):
        return folder
    for root in ("ProgramFiles", "LOCALAPPDATA"):
        if base := os.getenv(root):
            for parent in (Path(base), Path(base) / "Programs"):
                folder = parent / "Tesseract-OCR" / "tessdata"
                if (folder / "eng.traineddata").is_file():
                    return str(folder)
    return None  # Use PyMuPDF's automatic discovery.


def _ocr(page: pymupdf.Page) -> str:
    number = page.number + 1
    pixels = page.rect.get_area() * (DPI / 72) ** 2
    if pixels > 16_000_000 or max(page.rect.width, page.rect.height) > 3000:
        raise IngestionError(f"Page {number} is too large for local OCR.")
    try:
        layer = page.get_textpage_ocr(
            language="eng", dpi=DPI, full=True, tessdata=_english_data()
        )
        return page.get_text("text", textpage=layer, sort=True)
    except Exception:
        raise IngestionError(
            f"OCR failed on page {number}. Check Tesseract and eng.traineddata."
        ) from None


def _extract(doc: pymupdf.Document) -> ParsedPDF:
    if doc.needs_pass or doc.metadata.get("encryption"):
        raise IngestionError("Encrypted PDFs are unsupported.")
    if not 1 <= doc.page_count <= MAX_PAGES:
        raise IngestionError(f"Expected 1 to {MAX_PAGES} pages.")

    pages, ocr_pages = [], []
    total = 0
    for page in doc:
        number = page.number + 1
        raw = page.get_text("text", sort=True)
        # A page number or digital header can sit on top of a scanned notice.
        large_scan = len(raw.split()) < 20 and any(
            pymupdf.Rect(img["bbox"]).get_area() >= page.rect.get_area() * 0.5
            for img in page.get_image_info()
        )
        if not _readable(raw) or large_scan:
            raw = _ocr(page)
            ocr_pages.append(number)
        if not _readable(raw):
            raise IngestionError(f"Page {number} is blank or unreadable. Review manually.")
        masked = clean_and_mask(raw)
        total += len(masked) + (2 if pages else 0)
        pages.append(masked)
        if total > MAX_CHARS:
            raise IngestionError(f"Text exceeds {MAX_CHARS} characters. No text was truncated.")

    text = "\n\n".join(pages)
    if len(text) < 5:
        raise IngestionError("Too little text remains after masking.")
    return ParsedPDF(text, doc.page_count, tuple(ocr_pages))


def parse_pdf(data: bytes) -> ParsedPDF:
    """Extract all pages in order or raise IngestionError. No database or LLM calls."""
    if not isinstance(data, bytes) or not data.startswith(b"%PDF-"):
        raise IngestionError("Expected PDF bytes.")
    if len(data) > MAX_BYTES:
        raise IngestionError("PDF exceeds 10 MiB.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            return _extract(doc)
    except IngestionError:
        raise
    except (RuntimeError, ValueError, pymupdf.FileDataError):
        raise IngestionError("Cannot read PDF. Check for corruption.") from None
