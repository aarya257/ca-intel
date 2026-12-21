import json
import re
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = ROOT / "data" / "processed"

ACT_NAMES = {
    "income_tax_act_1961_fa2026.pdf": "Income-tax Act, 1961",
    "income_tax_act_2025_fa2026.pdf": "Income-tax Act, 2025",
    "cgst_act_2017_original.pdf": "CGST Act, 2017",
    "igst_act_2017_original.pdf": "IGST Act, 2017"
}

HEADING = re.compile(
    r"^[ \t]*(\d{1,3}[A-Z]{0,3})\.[ \t]*([^\n]*)",
    re.MULTILINE
)

BODY = re.compile(
    r"^(?:\(?1\)|The\b|In\b|Where\b|Every\b|"
    r"Subject\b|Notwithstanding\b|For\b|No\b|"
    r"Without\b|Any\b|If\b|A\b|An\b)",
    re.IGNORECASE
)


def decode_page(text):
    return re.sub(
        r"/c(\d+)",
        lambda m: chr(int(m.group(1))),
        text
    )


def normalize(text):
    return " ".join(text.split())


def generate_metadata():

    pages = json.loads(
        (DATA_DIR / "legal_pages.json").read_text(
            encoding="utf-8"
        )
    )

    chunks = json.loads(
        (DATA_DIR / "legal_chunks.json").read_text(
            encoding="utf-8"
        )
    )

    grouped = defaultdict(list)

    for chunk in chunks:
        grouped[
            (chunk["filename"], chunk["page"])
        ].append(chunk)

    current_sections = {}
    schedule_documents = set()
    output = []

    for page in pages:

        filename = page["filename"]
        text = page["text"]

        if "1961" in filename:
            text = decode_page(text)

        page_chunks = grouped[(filename, page["page"])]

        if filename.startswith(("cgst", "igst")):

            if re.search(
                r"^[ \t]*SCHEDULE[ \t]+[IVXLCDM]+\b",
                text,
                re.MULTILINE | re.IGNORECASE
            ):
                schedule_documents.add(filename)

        if filename in schedule_documents:

            for chunk in page_chunks:

                output.append({
                    "chunk_id": chunk["chunk_id"],
                    "act": ACT_NAMES[filename],
                    "section": None,
                    "section_status": "schedule"
                })

            continue

        clean = normalize(text)
        current = current_sections.get(filename)
        headings = [(0, current)]

        for match in HEADING.finditer(text):

            section, body = match.groups()

            if not BODY.match(body.strip()):
                continue

            if current and (
                int(re.match(r"\d+", section).group())
                < int(re.match(r"\d+", current).group())
            ):
                continue

            prefix = normalize(text[:match.start(1)])
            position = len(prefix) + (1 if prefix else 0)

            headings.append((position, section))
            current = section

        previous_start = -1

        for chunk in page_chunks:

            chunk_text = normalize(chunk["text"])
            start = clean.find(chunk_text, previous_start + 1)
            section = None

            if start >= 0:

                previous_start = start

                for position, number in headings:
                    if position <= start:
                        section = number

                end = start + len(chunk_text)

                if any(start < pos < end for pos, _ in headings):
                    section = None

            output.append({
                "chunk_id": chunk["chunk_id"],
                "act": ACT_NAMES.get(filename, filename),
                "section": section,
                "section_status": "candidate" if section else "unknown"
            })

        current_sections[filename] = current

    if not output or len(output) != len(chunks):
        raise ValueError("Metadata generation incomplete")

    (DATA_DIR / "legal_metadata.json").write_text(
        json.dumps(output, indent=2),
        encoding="utf-8"
    )

    print("Metadata records:", len(output))

    print("Sections detected:", sum(
        item["section"] is not None for item in output
    ))
    if __name__ == "__main__":
     generate_metadata()