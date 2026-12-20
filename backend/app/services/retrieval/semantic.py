import json
from pathlib import Path
from sentence_transformers import SentenceTransformer

from functools import lru_cache

@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


def semantic_scores( query, documents):
    model = get_model()
    texts = [doc["snippet"] for doc in documents]

    doc_embeddings = model.encode(
        texts, normalize_embeddings=True
    )

    query_embedding = model.encode(
        query, normalize_embeddings=True
    )

    scores = doc_embeddings @ query_embedding

    return scores


if __name__ == "__main__":

    path = Path(__file__).with_name("corpus.json")
    documents = json.loads(path.read_text(encoding="utf-8"))

    query = input("Enter your query: ")

    scores = semantic_scores(query, documents)

    for doc, score in zip(documents, scores):
        print(doc["section"], "Score:", round(float(score), 3))