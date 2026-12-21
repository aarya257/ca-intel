"""Evaluate synthetic or manually labeled queries. Blank CSV fields mean absent."""
import argparse
import csv
import sys
from decimal import Decimal
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.services.query_intel.extractor import analyse_query


def f1(pairs):
    # A wrong nonempty value contributes both a false positive and a false negative.
    total = sum((actual is not None) + (pred is not None) for actual, pred in pairs)
    hits = sum(actual is not None and actual == pred for actual, pred in pairs)
    return 2 * hits / total if total else None


def report(rows):
    for key in ("category", "notice_type", "section", "tax_year", "deadline", "amount"):
        pairs = []
        errors = []
        for number, row in enumerate(rows, 2):
            if key == "notice_type" and row["category"] != "notice":
                continue
            actual = row[key] or None
            pred = row["prediction"][key]
            if key == "amount":
                actual = Decimal(actual) if actual is not None else None
                pred = Decimal(pred) if pred is not None else None
            pairs.append((actual, pred))
            if actual != pred:
                errors.append(number)
        if not pairs:
            continue
        if key in ("category", "notice_type"):
            labels = {value for pair in pairs for value in pair}
            scores = [f1([(a == label or None, b == label or None) for a, b in pairs])
                      for label in labels]
            metrics = (f"accuracy {1 - len(errors)/len(pairs):.1%}, "
                       f"macro-F1 {sum(scores)/len(scores):.1%}")
        else:
            score = f1(pairs)
            metrics = f"F1 {score:.1%}" if score is not None else "no positive examples"
        print(f"{key} (n={len(pairs)}): {metrics}", f"errors at rows {errors}" if errors else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path,
                        default=Path(__file__).with_name("query_examples.csv"))
    path = parser.parse_args().csv
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    if not rows:
        parser.error("Expected at least one labeled query")
    for row in rows:
        row["prediction"] = analyse_query(row["text"]).model_dump(mode="json")
    print("Evaluation dataset:", path.name)
    report(rows)
