"""Best-effort masking for local review. Names and free-form addresses can remain."""
import re
import unicodedata

# Match common printed forms including spaces or hyphens between groups.
_PATTERNS = (
    ("NAME", r"(?m)^(?:(?:client|taxpayer|assessee) name|name(?: of (?:the )?assessee)?) *: *[^\n,;|]+"),
    ("EMAIL", r"(?<![\w.+-])[\w.+-]+@[\w.-]+\.[a-z]{2,}\b"),
    ("PAN", r"\b[a-z]{5}[ -]?\d{4}[ -]?[a-z]\b"),
    ("TAN", r"\b[a-z]{4}[ -]?\d{5}[ -]?[a-z]\b"),
    ("AADHAAR", r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b"),
    ("PHONE", r"(?<![\w+])(?:\+?91[ -]?)?[6-9](?:[ -]?\d){9}\b"),
)
_RULES = [(name, re.compile(pattern, re.I)) for name, pattern in _PATTERNS]


def clean_and_mask(text: str) -> str:
    """Keep line breaks for review and normalize spacing within lines."""
    text = unicodedata.normalize("NFC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    lines = (" ".join(line.split()) for line in text.splitlines())
    text = "\n".join(line for line in lines if line)
    for name, rule in _RULES:
        text = rule.sub(f"[{name}]", text)
    return text
