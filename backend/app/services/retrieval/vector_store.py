import json
import numpy as np
from pathlib import Path
from sqlalchemy import (
    Table, Column, MetaData, String, Integer, Text
)
from sqlalchemy.dialects.postgresql import insert
from pgvector.sqlalchemy import Vector
from app.db.session import engine

ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = ROOT / "data" / "processed"

metadata = MetaData()

legal_chunks = Table(
    "legal_chunks",
    metadata,
    Column("chunk_id", String, primary_key=True),
    Column("filename", String, nullable=False),
    Column("page", Integer, nullable=False),
    Column("text", Text, nullable=False),
    Column("act", String),
    Column("section", String),
    Column("section_status", String),
    Column("embedding", Vector(384), nullable=False)
)


def store_embeddings():

    chunks = json.loads(
        (DATA_DIR / "legal_chunks.json").read_text(
            encoding="utf-8"
        )
    )

    with np.load(DATA_DIR / "legal_embeddings.npz") as data:
        embeddings = data["embeddings"]
        chunk_ids = data["chunk_ids"].tolist()

    if chunk_ids != [c["chunk_id"] for c in chunks]:
        raise ValueError("Chunk IDs do not match embeddings")

    if embeddings.shape != (len(chunks), 384):
        raise ValueError("Incorrect embedding shape")

    metadata.create_all(engine)

    stmt = insert(legal_chunks)

    stmt = stmt.on_conflict_do_update(
        index_elements=["chunk_id"],
        set_={
            "filename": stmt.excluded.filename,
            "page": stmt.excluded.page,
            "text": stmt.excluded.text,
            "embedding": stmt.excluded.embedding
        }
    )

    with engine.begin() as connection:

        for start in range(0, len(chunks), 250):

            batch = [
                {
                    **chunks[i],
                    "embedding": embeddings[i]
                }
                for i in range(
                    start, min(start + 250, len(chunks))
                )
            ]

            connection.execute(stmt, batch)

    print("Stored embeddings:", len(chunks))


if __name__ == "__main__":
    store_embeddings()