import json
import numpy as np
from pathlib import Path
from app.services.retrieval.semantic import get_model

ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = ROOT / "data" / "processed"

chunks = json.loads(
    (DATA_DIR / "legal_chunks.json").read_text(
        encoding="utf-8"
    )
)

model = get_model()

texts = [chunk["text"] for chunk in chunks]

# Check the model's token limit
token_ids = model.tokenizer(
    texts, truncation=False
)["input_ids"]

oversized = sum(
    len(ids) > model.max_seq_length
    for ids in token_ids
)

print("Oversized chunks:", oversized)

if oversized:
    raise SystemExit("Some chunks exceed the model token limit.")

# Generate embeddings
embeddings = model.encode(
    texts,
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
)

# Save vectors alongside their chunk IDs
np.savez_compressed(
    DATA_DIR / "legal_embeddings.npz",
    embeddings=embeddings,
    chunk_ids=[chunk["chunk_id"] for chunk in chunks]
)

print("Embedding shape:", embeddings.shape)
print("Embeddings saved successfully.")