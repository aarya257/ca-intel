import json
import re
from pathlib import Path
from rank_bm25 import BM25Okapi
from app.schemas.contracts import Citation
from app.services.retrieval.semantic import semantic_scores

STOPWORDS = {
    "i", "a", "an", "the", "is", "in", "to",
    "my", "of", "and", "for", "there", "am",
    "was", "are", "on", "with", "under"
}

def tokenize(text):
    words = re.findall(r"\w+", text.lower())
    return [word for word in words if word not in STOPWORDS]




def retrieve(query: str, k: int = 5) -> list[Citation]:

    file_path = Path(__file__).with_name("corpus.json")

    with open(file_path, "r", encoding="utf-8") as file:
        documents = json.load(file)

        results = []

    # Exact section matching
    for doc in documents:
        if doc["section"] in query:
            return [Citation(**doc)]

    # Tokenization
    corpus = [tokenize(doc["snippet"]) for doc in documents]

    # Create BM25 model
    bm25 = BM25Okapi(corpus)

    # Tokenize customer query
    query_words = tokenize(query)

    # Calculate relevance scores
    bm25_scores = bm25.get_scores(query_words)
    vector_scores = semantic_scores(query, documents)

    max_bm25 = max(bm25_scores)

    ranked_docs = []

    for doc, b_score, v_score in zip(
        documents, bm25_scores, vector_scores
    ):

        # Normalize BM25
        keyword = max(0.0, float(b_score)) / max_bm25 if max_bm25 > 0 else 0.0

        semantic = float(v_score)

        # Combine scores
        hybrid = 0.6 * keyword + 0.4 * max(0.0, semantic)

        print(doc["section"], "Hybrid:", round(hybrid, 3))

        # Filter weak matches
        if keyword >= 0.5 or semantic >= 0.30:
            ranked_docs.append((doc, hybrid))

    ranked_docs.sort(
        key=lambda x: x[1], reverse=True
    )

    return [
        Citation(**doc)
        for doc, score in ranked_docs[:k]
    ]

    


if __name__ == "__main__":
    query = input("Enter your query: ")

    results = retrieve(query)

    if not results:
        print("No relevant documents found.")

    for result in results:
        print("Source:", result.source)
        print("Section:", result.section)
        print("URL:", result.url)
        print("Content:", result.snippet)