from sqlalchemy import select
from app.db.session import engine
from app.services.retrieval.semantic import get_model
from app.services.retrieval.vector_store import legal_chunks
    

def vector_search(query, k=5, filename=None, section=None):

    if not query.strip() or k <= 0:
        return []

    model = get_model()

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    )

    distance = legal_chunks.c.embedding.cosine_distance(
        query_embedding
    ).label("distance")

    stmt = select(
    legal_chunks.c.act,
    legal_chunks.c.section,
    legal_chunks.c.section_status,    
    legal_chunks.c.chunk_id,  # Add this
    legal_chunks.c.filename,
    legal_chunks.c.page,
    legal_chunks.c.text,
    distance
   )

    if filename:
        stmt = stmt.where(
            legal_chunks.c.filename == filename
        )

    if section:
        stmt = stmt.where(
            legal_chunks.c.section == section
        )

    stmt = stmt.order_by(distance).limit(k)

    with engine.connect() as connection:
        return connection.execute(stmt).mappings().all()


if __name__ == "__main__":

    query = input("Enter your query: ")

    results = vector_search(query)

    for result in results:
        print("\nSource:", result["filename"])
        print("Page:", result["page"])
        print("Similarity:", round(1 - result["distance"], 3))
        print("Content:", result["text"][:300])