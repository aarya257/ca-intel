from app.db.models import Case
from app.schemas.case import CaseItem, CitationItem

QUERY_TYPES = {"notice": "Income Tax Notice", "itr": "ITR Filing", "tds": "TDS Query"}
STATUS_LABELS = {
    "received": "In Review",
    "pending_approval": "Pending Approval",
    "in_review": "In Review",
    "approved": "Approved",
}


def to_case_item(case: Case) -> CaseItem:
    """Convert a database Case into the shape the frontend expects."""
    report = case.report or {}
    intel = report.get("intel") or {}
    risk = report.get("risk") or {}
    amount = intel.get("amount")
    ca_id = report.get("recommended_ca_id")

    return CaseItem(
        id=str(case.id),
        clientName="Not provided",
        queryType=QUERY_TYPES.get(case.category or "", "Income Tax Notice"),
        section=intel.get("section") or "-",
        taxYear=intel.get("tax_year") or "-",
        demandAmount=f"₹{amount}" if amount else "-",
        deadline=intel.get("deadline") or "-",
        riskScore=round(risk.get("score", 0) * 100),
        riskLevel=(risk.get("band") or "low").capitalize(),
        riskReasons=risk.get("top_factors") or [],
        assignedCA=f"CA #{ca_id}" if ca_id else "Unassigned",
        status=STATUS_LABELS.get(case.status, "In Review"),
        aiSummary=report.get("answer") or case.query_text,
        citations=[
            CitationItem(
                act=c["source"],
                section=c.get("section") or "",
                note=c["snippet"],
            )
            for c in report.get("citations", [])
        ],
    )