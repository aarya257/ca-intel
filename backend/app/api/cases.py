from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.mappers import to_case_item
from app.db.models import Case
from app.db.session import get_db
from app.schemas.case import CaseCreate, CaseItem, DecisionIn
from app.schemas.contracts import CaseReport
from app.workflow.graph import run_workflow

router = APIRouter(prefix="/cases", tags=["cases"])

STATUS_FROM_UI = {"Approved": "approved", "In Review": "in_review"}


def _get_case_or_404(db: Session, case_id: UUID) -> Case:
    case = db.get(Case, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@router.post("", response_model=CaseItem, status_code=201)
def create_case(payload: CaseCreate, db: Session = Depends(get_db)):
    case = Case(query_text=payload.query_text)
    db.add(case)
    db.commit()
    db.refresh(case)
    return to_case_item(case)


@router.get("", response_model=list[CaseItem])
def list_cases(db: Session = Depends(get_db)):
    cases = db.query(Case).order_by(Case.created_at.desc()).limit(50).all()
    return [to_case_item(c) for c in cases]


@router.get("/{case_id}", response_model=CaseItem)
def get_case(case_id: UUID, db: Session = Depends(get_db)):
    return to_case_item(_get_case_or_404(db, case_id))


@router.post("/{case_id}/analyse", response_model=CaseReport)
def analyse_case(case_id: UUID, db: Session = Depends(get_db)):
    case = _get_case_or_404(db, case_id)

    report, intel = run_workflow(case.id, case.query_text)

    data = report.model_dump(mode="json")
    data["intel"] = intel.model_dump(mode="json")  # kept so the dashboard can show it

    case.category = intel.category
    case.report = data
    case.status = "pending_approval"
    db.commit()
    return report


@router.post("/{case_id}/decision", response_model=CaseItem)
def decide_case(case_id: UUID, payload: DecisionIn, db: Session = Depends(get_db)):
    case = _get_case_or_404(db, case_id)
    case.status = STATUS_FROM_UI[payload.status]
    db.commit()
    return to_case_item(case)