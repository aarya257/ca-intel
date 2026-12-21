import re
from pathlib import Path
from app.schemas.contracts import Citation

ROOT = Path(__file__).resolve().parents[4]


def detect_act(query):

    patterns = {
        r"income[\s-]+tax\s+act[\s,]*1961":
            "income_tax_act_1961_fa2026.pdf",

        r"income[\s-]+tax\s+act[\s,]*2025":
            "income_tax_act_2025_fa2026.pdf",

        r"\bcgst\b":
            "cgst_act_2017_original.pdf",

        r"\bigst\b":
            "igst_act_2017_original.pdf"
    }

    matches = [
        filename
        for pattern, filename in patterns.items()
        if re.search(pattern, query, re.IGNORECASE)
    ]

    return matches[0] if len(matches) == 1 else None


def retrieve(query: str, k: int = 5) -> list[Citation]:

    if not query.strip() or k <= 0:
        return []

    from app.services.retrieval.reranker import rerank_search

    results = rerank_search(
        query,
        k=k,
        filename=detect_act(query)
    )

    citations = []

    for result in results:

        pdf_path = (
            ROOT / "data" / "raw" / result["filename"]
        ).resolve()

        section = result["section"]

        if section:
            section = f"{section} (candidate)"

        citations.append(
            Citation(
                source=result["act"] or result["filename"],
                section=section,
                page=result["page"],
                url=f"{pdf_path.as_uri()}#page={result['page']}",
                snippet=result["text"]
            )
        )

    return citations


if __name__ == "__main__":

    query = input("Enter your query: ")

    for citation in retrieve(query):
        print(citation.model_dump_json(indent=2))