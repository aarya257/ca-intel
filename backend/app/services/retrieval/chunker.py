import json
from pathlib import Path
from app.services.retrieval.semantic import get_model
import re

ROOT = Path(__file__).resolve().parents[4]

DATA_DIR = ROOT / "data" / "processed"

def clean_text(text):

    text = re.sub(
        r"/c(\d+)",
        lambda match: chr(int(match.group(1))),
        text
    )

    return " ".join(text.split())

def chunk_text(text, chunk_size=200, overlap=40):

    tokenizer = get_model().tokenizer

    encoded = tokenizer(
        text,
        add_special_tokens=False,
        truncation=True,
        max_length=chunk_size,
        stride=overlap,
        return_overflowing_tokens=True,
        return_offsets_mapping=True
    )

    chunks = []

    for offsets in encoded["offset_mapping"]:

        if offsets:
            start = offsets[0][0]
            end = offsets[-1][1]

            chunks.append(text[start:end].strip())

    return chunks


if __name__ == "__main__":

    pages = json.loads(
        (DATA_DIR / "legal_pages.json").read_text(
            encoding="utf-8"
        )
    )

    all_chunks = []

    for page in pages:

        text = page["text"]

        if page["filename"] == "income_tax_act_1961_fa2026.pdf":
            text = clean_text(text)

        chunks = chunk_text(text)

        for i, chunk in enumerate(chunks):

            all_chunks.append({
                "chunk_id": f"{page['filename']}_{page['page']}_{i}",
                "filename": page["filename"],
                "page": page["page"],
                "text": chunk
            })

    output = DATA_DIR / "legal_chunks.json"

    output.write_text(
        json.dumps(all_chunks, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Total pages:", len(pages))
    print("Total chunks:", len(all_chunks))
    print("Saved to:", output)