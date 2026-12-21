import json
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[4]

RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed"


def extract_pdf(file_path):

    reader = PdfReader(file_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "filename": file_path.name,
                "page": page_number,
                "text": text.strip()
            })

    return pages


if __name__ == "__main__":

    all_pages = []

    for pdf in sorted(RAW_DIR.glob("*.pdf")):

        print("Processing:", pdf.name)

        pages = extract_pdf(pdf)
        all_pages.extend(pages)

        print("Extracted pages:", len(pages))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "legal_pages.json"

    output_file.write_text(
        json.dumps(all_pages, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Total extracted pages:", len(all_pages))
    print("Saved to:", output_file)