"""Rule-based extraction from plain-text tax queries."""
import re
from datetime import date
from decimal import Decimal

# Direct execution in VS Code starts with this folder on the import path.
if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from app.schemas.contracts import QueryIntel
from app.services.query_intel.classifier import classify_query
from app.services.query_intel.validator import (
    normalize_year, parse_deadline, unique_value, validate_intel,
)


def _deadline(text: str) -> date | None:
    matches = re.findall(
        r"\b(?:deadline|due date(?: for (?:response|submission|compliance))?|"
        r"date of compliance|due (?:by|on)|(?:respond|reply|submit|pay|response) "
        r"(?:on or before|by)|on or before)\s*(?:is|of)?\s*[:\-]?\s*"
        r"(\d{4}-\d{2}-\d{2}|\d{1,2}[./-]\d{1,2}[./-]\d{4}|"
        r"\d{1,2}(?:st|nd|rd|th)? [a-z]+,? \d{4})\b", text, re.I
    )
    return unique_value(parse_deadline(value) for value in matches)


def _tax_year(text: str) -> str | None:
    years = re.findall(
        r"\b(a\.?\s*y\.?|f\.?\s*y\.?|assessment year|financial year|tax year)\s*[:\-]?\s*"
        r"(\d{4})\s*[-/\u2013]\s*(\d{4}|\d{2})\b", text, re.I
    )
    return unique_value(normalize_year(*parts) for parts in years)


_SCALES = {"thousand": 1000, "lac": 100000, "lakh": 100000, "crore": 10000000}


def _amount(text: str) -> Decimal | None:
    matches = re.findall(
        r"\b(?:demand(?: amount)?|amount(?: payable)?|tax payable)\b\s*"
        r"(?:of|is)?\s*(?::|- )?\s*(?:\u20b9|rs\.?|inr)?\s*"
        r"((?:\d{1,3}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+|\d+)"
        r"(?:\.\d{1,2})?)(?:\s*(lakhs?|lacs?|crores?|thousands?)\b)?"
        r"(?!\w|[.,]\d|\s*(?:lakhs?|lacs?|crores?|thousands?|%))",
        text, re.I
    )
    return unique_value(
        Decimal(value.replace(",", "")) * _SCALES.get(unit.lower().rstrip("s"), 1)
        for value, unit in matches
    )


_SECTION = r"\d{1,3}[a-z]{0,3}\b(?:\s*\(\s*[a-z0-9]+\s*\))*"
_LABEL = r"(?:\b(?:sections?|secs?\.?|u\s*/\s*s)\s*[:.]?\s*|\u00a7\s*)"
_GROUP = re.compile(
    _LABEL + rf"({_SECTION}(?:\s*(?:,|\band\b|&)\s*{_SECTION})*)", re.I
)


def _sections(text: str) -> tuple[list[str], str | None]:
    references = []
    primary = set()
    for match in _GROUP.finditer(text):
        group = [s.replace(" ", "").upper() for s in re.findall(_SECTION, match[1], re.I)]
        references.extend(group)
        # Only an explicit link to the document establishes precedence.
        if re.search(r"\b(?:notice|intimation|summons)\s+(?:issued\s+)?under\s+$",
                     text[:match.start()], re.I):
            primary.update(group)
        elif re.match(r"u\s*/", match[0], re.I) and re.search(
            r"\b(?:notice|intimation|summons)\s+(?:issued\s+)?$", text[:match.start()], re.I
        ):
            primary.update(group)
    return list(dict.fromkeys(references)), unique_value(primary or references)


def analyse_query(text: str) -> QueryIntel:
    text = " ".join(text.split())
    sections, section = _sections(text)
    category, notice_type = classify_query(text)

    intel = QueryIntel(
        category=category,
        notice_type=notice_type,
        section=section,
        sections=sections,
        tax_year=_tax_year(text),
        deadline=_deadline(text),
        amount=_amount(text),
    )
    return validate_intel(intel)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Extract fields from a query or run a sample.")
    parser.add_argument("query", nargs="?", help="Query text in quotes")
    args = parser.parse_args()
    query = args.query
    if query is None:
        query = "Notice u/s 143(1), AY 2024-25. Demand INR 12,500. Reply by 28/02/2025."
        print("Sample query:", query)
    print(analyse_query(query).model_dump_json(indent=2))
