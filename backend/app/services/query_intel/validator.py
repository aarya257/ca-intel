"""Validate extracted values before returning the shared QueryIntel contract."""
import re
from datetime import date, datetime
from typing import Iterable, TypeVar

# Code Runner executes this file outside the backend package.
if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from app.schemas.contracts import QueryIntel
from app.services.query_intel.confidence import calculate_confidence

T = TypeVar("T")

_EXPECTED = {
    "notice": ("section", "tax_year", "deadline", "amount"),
    "tds": ("section", "tax_year"),
    "itr": ("tax_year",),
    "other": (),
}


def unique_value(values: Iterable[T]) -> T | None:
    """Keep repeated evidence but abstain on conflicting values."""
    distinct = set(values)
    return distinct.pop() if len(distinct) == 1 else None


def parse_deadline(value: str) -> date | None:
    """Use day-first numeric dates or ISO. Never infer a year or relative deadline."""
    value = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b", "", value, flags=re.I)
    value = value.replace("/", "-").replace(".", "-").replace(",", "")
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def normalize_year(label: str, start: str, end: str) -> str | None:
    if not 1000 <= int(start) < 9999 or not str(int(start) + 1).endswith(end):
        return None
    prefix = "Tax Year" if label.lower() == "tax year" else label[0].upper() + "Y"
    return f"{prefix} {start}-{end[-2:]}"


def validate_intel(intel: QueryIntel) -> QueryIntel:
    """Return a validated copy. Confidence represents expected-field coverage."""
    result = intel.model_copy(deep=True)
    if result.amount is not None and (not result.amount.is_finite() or result.amount < 0):
        result.amount = None
    if result.sections and result.section not in result.sections:
        result.section = unique_value(result.sections)
    if result.tax_year:
        year = re.fullmatch(r"(AY|FY|Tax Year) (\d{4})-(\d{2}|\d{4})", result.tax_year, re.I)
        result.tax_year = normalize_year(*year.groups()) if year else None
    expected = _EXPECTED[result.category]
    result.missing_fields = [key for key in expected if getattr(result, key) is None]
    result.confidence = calculate_confidence(expected, result.missing_fields)
    return result


if __name__ == "__main__":
    sample = QueryIntel(
        category="notice",
        section="143(1)",
        tax_year="AY 2024-25",
        deadline=parse_deadline("28/02/2025"),
    )
    print("Sample notice with no demand amount supplied")
    print(validate_intel(sample).model_dump_json(indent=2))
