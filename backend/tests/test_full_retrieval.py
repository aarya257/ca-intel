import unittest
import os
from uuid import uuid4

from app.services.retrieval.search import retrieve


@unittest.skipUnless(
    os.getenv("RUN_RETRIEVAL_DB_TESTS") == "1",
    "Requires populated local vector database"
)
class TestFullRetrieval(unittest.TestCase):

    def test_exact_section(self):

        results = retrieve(
            "Defective return under section 139(9) "
            "of Income-tax Act 1961"
        )

        self.assertTrue(results)

        self.assertTrue(all(
            r.source == "Income-tax Act, 1961"
            for r in results
        ))

        self.assertTrue(any(
            r.section == "139 (candidate)"
            for r in results
        ))

    def test_irrelevant_query(self):
        self.assertEqual(retrieve("How to cook pasta"), [])

    def test_langgraph(self):

        from app.workflow.graph import run_workflow

        report, intel = run_workflow(
            uuid4(),
            "Defective return notice under section 139(9) "
            "of Income-tax Act 1961"
        )

        self.assertTrue(report.citations)
        self.assertTrue(report.needs_human_review)