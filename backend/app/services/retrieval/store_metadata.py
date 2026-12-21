import json
from pathlib import Path
from sqlalchemy import text
from app.db.session import engine

ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = ROOT / "data" / "processed"


def store_metadata():

    records = json.loads(
        (DATA_DIR / "legal_metadata.json").read_text(
            encoding="utf-8"
        )
    )

    with engine.begin() as connection:

        connection.execute(text("""
            ALTER TABLE legal_chunks
            ADD COLUMN IF NOT EXISTS act TEXT,
            ADD COLUMN IF NOT EXISTS section TEXT,
            ADD COLUMN IF NOT EXISTS section_status TEXT
        """))

        connection.execute(
            text("""
                UPDATE legal_chunks
                SET act = :act,
                    section = :section,
                    section_status = :section_status
                WHERE chunk_id = :chunk_id
            """),
            records
        )

        count = connection.execute(text("""
            SELECT COUNT(*) FROM legal_chunks
            WHERE act IS NOT NULL
        """)).scalar_one()

        print("Metadata stored:", count)


if __name__ == "__main__":
    store_metadata()