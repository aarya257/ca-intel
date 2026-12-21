"""Rule-based baseline for plain-text queries. Confidence stays uncalibrated."""
import re
from datetime import date, datetime
from decimal import Decimal
from typing import Iterable, TypeVar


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

T = TypeVar("T")


def _unique(values: Iterable[T]) -> T | None:
    distinct = set(values)
    return distinct.pop() if len(distinct) == 1 else None


def _deadline(text: str) -> date | None:
    matches = re.findall(
        r"\b(?:deadline|due date|due by|(?:respond|reply|submit|pay|response) "
        r"(?:on or before|by)|on or before)\s*(?:is|of)?\s*[:\-]?\s*"
        r"(\d{4}-\d{2}-\d{2}|\d{1,2}[./-]\d{1,2}[./-]\d{4}|"
        r"\d{1,2} [a-z]+,? \d{4})\b", text, re.I
    )
    dates = set()
    for value in matches:
        value = value.replace("/", "-").replace(".", "-").replace(",", "")
        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
            try:
                dates.add(datetime.strptime(value, fmt).date())
                break
            except ValueError:
                continue
        else:
            return None
    return _unique(dates)


def _tax_year(text: str) -> str | None:
    years = re.findall(
        r"\b(ay|fy|assessment year|financial year)\s*[:\-]?\s*"
        r"(\d{4})\s*[-/–]\s*(\d{4}|\d{2})\b", text, re.I
    )
    normalized = set()
    for label, start, end in years:
        if not str(int(start) + 1).endswith(end):
            return None
        normalized.add(f"{label[0].upper()}Y {start}-{end[-2:]}")
    return _unique(normalized)


def _amount(text: str) -> Decimal | None:
    matches = re.findall(
        r"\b(?:demand(?: amount)?|amount(?: payable)?|tax payable)\s*"
        r"(?:of|is)?\s*[:\-]?\s*(?:₹|rs\.?|inr)?\s*"
        r"((?:\d{1,3}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+|\d+)"
        r"(?:\.\d{1,2})?)(?!\w|[.,]\d|\s*(?:lakhs?|lacs?|crores?|thousand|%))",
        text, re.I
    )
    return _unique(Decimal(value.replace(",", "")) for value in matches)


def analyse_query(text: str) -> QueryIntel:

    """Prioritize explicit notices over mentions of ITR or TDS in their text."""
    text = " ".join(text.split())
    notice = re.search(r"\b(notice|intimation|summons)\b", text, re.I)
    if notice:
        category = "notice"
    elif re.search(r"\b(tds|tax deducted at source)\b", text, re.I):
        category = "tds"
    elif re.search(r"\b(itr|income tax return)\b", text, re.I):
        category = "itr"
    else:
        category = "other"

    sections = re.findall(
        r"(?:\b(?:section|sec\.?|u\s*/\s*s)\s*[:.]?\s*|§\s*)"
        r"(\d{1,3}[a-z]{0,3}\b(?:\s*\(\s*[a-z0-9]+\s*\))*)", text, re.I
    )
    section = _unique(s.replace(" ", "").upper() for s in sections)
    intel = QueryIntel(
        category=category,
        notice_type=section if notice else None,
        section=section,
        tax_year=_tax_year(text),
        deadline=_deadline(text),
        amount=_amount(text),
    )

    if notice:
        intel.missing_fields = [
            field for field in ("section", "tax_year", "deadline", "amount")
            if getattr(intel, field) is None
        ]
    return intel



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
