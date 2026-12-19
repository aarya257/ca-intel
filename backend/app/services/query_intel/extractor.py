from app.schemas.contracts import QueryIntel


def analyse_query(text: str) -> QueryIntel:
    """STUB: M2 replaces this with the real classifier and extractor."""
    return QueryIntel(
        category="notice",
        notice_type="143(1)",
        section="143(1)",
        tax_year="AY 2024-25",
        missing_fields=[],
        confidence=0.5,
    )
