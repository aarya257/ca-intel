from app.services.retrieval.reranker import rerank_search

OLD_ACT = "income_tax_act_1961_fa2026.pdf"
NEW_ACT = "income_tax_act_2025_fa2026.pdf"

TEST_CASES = [
    (OLD_ACT, "Defective income tax return notice", "139"),
    (OLD_ACT, "Scrutiny notice requiring evidence", "143"),
    (OLD_ACT, "Verification of return under section 140", "140"),
    (OLD_ACT, "Notice under section 148", "148"),
    (OLD_ACT, "Opportunity before reassessment under 148A", "148A"),
    (NEW_ACT, "Defective income tax return", "263"),
    (NEW_ACT, "Processing of income tax returns", "270"),
    (NEW_ACT, "Failure to furnish income tax return", "271"),
    ("cgst_act_2017_original.pdf", "Meaning of supply", "7"),
    ("igst_act_2017_original.pdf", "Levy of integrated tax", "5")
]

hits = 0
reciprocal_ranks = []

for filename, query, expected in TEST_CASES:

    results = rerank_search(
        query, k=5, filename=filename
    )

    sections = [r["section"] for r in results]

    print("\nQuery:", query)
    print("Expected:", expected)
    print("Retrieved:", sections)

    if expected in sections:

        hits += 1
        rank = sections.index(expected) + 1

        reciprocal_ranks.append(1 / rank)

        print("PASS | Rank:", rank)

    else:
        reciprocal_ranks.append(0)
        print("FAIL")

print("\nRecall@5:", round(hits / len(TEST_CASES), 3))

print(
    "MRR@5:",
    round(sum(reciprocal_ranks) / len(TEST_CASES), 3)
)