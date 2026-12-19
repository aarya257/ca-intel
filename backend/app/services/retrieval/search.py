from app.schemas.contracts import Citation


def retrieve(query: str, k: int = 5) -> list[Citation]:
    """STUB: M3 replaces this with hybrid pgvector search plus reranking."""
    return [
        Citation(
            source="Income-tax Act, 1961",
            section="143(1)",
            page=None,
            url="https://incometaxindia.gov.in",
            snippet="(stub) placeholder text",
        )
    ]
