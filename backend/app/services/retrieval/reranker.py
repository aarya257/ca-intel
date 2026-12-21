from functools import lru_cache
from sentence_transformers import CrossEncoder

from app.services.retrieval.hybrid_search import hybrid_search
from app.services.retrieval.citations import format_citation


@lru_cache(maxsize=1)
def get_reranker():
    return CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L6-v2"
    )


def rerank_search(query, k=5, filename=None):

    candidates = hybrid_search(
        query, k=20, filename=filename
    )

    if not candidates:
        return []

    model = get_reranker()

    pairs = [
        (query, doc["text"])
        for doc in candidates
    ]

    scores = model.predict(pairs, batch_size=16)

    ranked = sorted(
        zip(candidates, scores),
        key=lambda x: x[1],
        reverse=True
    )

    return [
    {**doc, "rerank_score": float(score)}
    for doc, score in ranked
    if float(score) >= 0.0
    ][:k]


if __name__ == "__main__":

    query = input("Enter your query: ")

    for result in rerank_search(query):

        print("\nCitation:", format_citation(result))
        print("Rerank score:", round(result["rerank_score"], 3))
        print("Content:", result["text"][:300])