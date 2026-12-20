"""Parse one local .eml with at most one PDF. No mailbox, URL or model access."""
from dataclasses import dataclass, field
from email import policy
from email.errors import MessageError
from email.parser import BytesParser
from html.parser import HTMLParser

from .pdf_parser import MAX_CHARS, IngestionError, parse_pdf
from .redaction import clean_and_mask


@dataclass(frozen=True)
class ParsedEmail:
    text: str = field(repr=False)
    has_pdf: bool
    ocr_pages: tuple[int, ...]


class _BodyText(HTMLParser):
    """Extract visible text from simple HTML mail without following links."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "head", "template"}:
            self.hidden += 1
        if tag in {"p", "br", "div", "li", "tr", "td", "h1", "h2"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "head", "template"}:
            self.hidden = max(0, self.hidden - 1)

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def _body_text(part) -> str:
    if part is None:
        return ""
    text = part.get_content(errors="strict")
    if part.get_content_type() == "text/html":
        html = _BodyText()
        html.feed(text)
        html.close()
        text = "".join(html.parts)
    return clean_and_mask(text)


def parse_email(data: bytes) -> ParsedEmail:
    """Return masked subject, message and PDF text together for local review."""
    if not isinstance(data, bytes) or not 0 < len(data) <= 15 * 1024 * 1024:
        raise IngestionError("Expected a nonempty .eml of at most 15 MiB.")
    try:
        message = BytesParser(policy=policy.strict).parsebytes(data)
        if not message.keys():
            raise IngestionError("Missing email headers.")
        pdf = None
        for part in message.walk():
            kind = part.get_content_type()
            if kind == "application/pdf":
                if pdf is not None:
                    raise IngestionError("Review multiple PDFs as separate cases.")
                pdf = parse_pdf(part.get_payload(decode=True))
            elif part.is_attachment() or part.get_filename():
                raise IngestionError("Review non-PDF attachments manually.")
            elif kind.startswith("multipart/") or kind in {"text/plain", "text/html"}:
                continue
            elif kind.startswith("image/") and part.get_content_disposition() == "inline":
                raise IngestionError("Review embedded images manually.")
            else:
                raise IngestionError("Unsupported email content. Review manually.")
        body = _body_text(message.get_body(preferencelist=("plain", "html")))
        subject = clean_and_mask(str(message.get("Subject", "")))
    except IngestionError:
        raise
    except (MessageError, ValueError, LookupError, RecursionError, TypeError):
        raise IngestionError("Invalid email or unsupported character encoding.") from None

    if not body and not pdf:
        raise IngestionError("The email has no usable body or PDF.")
    parts = (subject, body, pdf.text if pdf else "")
    text = "\n\n".join(part for part in parts if part)
    if not 5 <= len(text) <= MAX_CHARS:
        raise IngestionError(f"Expected 5 to {MAX_CHARS} characters. Review manually.")
    return ParsedEmail(text, pdf is not None, pdf.ocr_pages if pdf else ())
