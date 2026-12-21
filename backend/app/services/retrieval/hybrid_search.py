import re
from functools import lru_cache
from rank_bm25 import BM25Okapi
from sqlalchemy import select

from app.db.session import engine
from app.services.retrieval.vector_store import legal_chunks
from app.services.retrieval.vector_search import vector_search

STOPWORDS = {
    "i", "a", "an", "the", "is", "in", "to",
    "my", "of", "and", "for", "there", "am"
}


def tokenize(text):
    return [
        word for word in re.findall(r"\w+", text.lower())
        if word not in STOPWORDS
    ]

def extract_section(query):

    matches = re.findall(
        r"\b(?:section|sec\.?|u/s|under)\s+(\d{1,3}[A-Z]{0,3})\b",
        query,
        re.IGNORECASE
    )

    sections = {s.upper() for s in matches}

    return next(iter(sections)) if len(sections) == 1 else None

@lru_cache(maxsize=4)
def load_bm25(filename=None, section=None):

    stmt = select(
        legal_chunks.c.act,
        legal_chunks.c.section,
        legal_chunks.c.section_status,
        legal_chunks.c.chunk_id,
        legal_chunks.c.filename,
        legal_chunks.c.page,
        legal_chunks.c.text
    )

    if filename:
        stmt = stmt.where(
            legal_chunks.c.filename == filename
        )

    if section:
        stmt = stmt.where(
            legal_chunks.c.section == section
        )

    with engine.connect() as connection:
        documents = connection.execute(stmt).mappings().all()

    corpus = [tokenize(doc["text"]) for doc in documents]

    return documents, BM25Okapi(corpus) if corpus else None


def hybrid_search(query, k=5, filename=None):

    if not query.strip() or k <= 0:
        return []

    candidate_k = max(30, k)

    section = extract_section(query)
    documents, bm25 = load_bm25(filename, section)

    if bm25 is None:
        return []

    # Keyword search
    scores = bm25.get_scores(tokenize(query))

    ranked = sorted(
        zip(documents, scores),
        key=lambda x: x[1],
        reverse=True
    )

    keyword_hits = [
        doc for doc, score in ranked if score > 0
    ][:candidate_k]

    # Semantic search
    vector_hits = vector_search(
    query,
    k=candidate_k,
    filename=filename,
    section=section
    )

    # Reciprocal Rank Fusion
    merged = {}

    for hits in [keyword_hits, vector_hits]:

        for rank, doc in enumerate(hits, start=1):

            chunk_id = doc["chunk_id"]

            if chunk_id not in merged:
                merged[chunk_id] = {
                    **doc,
                    "rrf_score": 0.0
                }

            merged[chunk_id]["rrf_score"] += 1 / (60 + rank)

    return sorted(
        merged.values(),
        key=lambda x: x["rrf_score"],
        reverse=True
    )[:k]


if __name__ == "__main__":

    query = input("Enter your query: ")

    for result in hybrid_search(query):
        print("\nSource:", result["filename"])
        print("Page:", result["page"])
        print("RRF score:", round(result["rrf_score"], 4))
        print("Content:", result["text"][:300])