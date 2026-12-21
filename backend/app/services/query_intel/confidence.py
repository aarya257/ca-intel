"""Field coverage for validated queries. This score does not predict accuracy."""
from collections.abc import Iterable


def calculate_confidence(expected: Iterable[str], missing: Iterable[str]) -> float:
    """Return the fraction of distinct expected fields present, or zero if unknown."""
    fields = set(expected)
    if not fields:
        return 0.0
    return len(fields.difference(missing)) / len(fields)


if __name__ == "__main__":
    import json

    expected = ("section", "tax_year", "deadline", "amount")
    missing = ["amount"]
    print("Sample notice with three of four expected fields")
    print(json.dumps({
        "missing_fields": missing,
        "confidence": calculate_confidence(expected, missing),
    }, indent=2))
