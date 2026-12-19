from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.schemas.contracts import CaseReport
from app.workflow.graph import run_workflow
from app.db.models import Case
from app.db.session import get_db
from app.schemas.case import CaseCreate, CaseOut

router = APIRouter(prefix="/cases", tags=["cases"])


@router.post("", response_model=CaseOut, status_code=201)
def create_case(payload: CaseCreate, db: Session = Depends(get_db)):
    case = Case(query_text=payload.query_text)
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


@router.get("/{case_id}", response_model=CaseOut)
def get_case(case_id: UUID, db: Session = Depends(get_db)):
    case = db.get(Case, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@router.get("", response_model=list[CaseOut])
def list_cases(db: Session = Depends(get_db)):
    return db.query(Case).order_by(Case.created_at.desc()).limit(50).all()

@router.post("/{case_id}/analyse", response_model=CaseReport)
def analyse_case(case_id: UUID, db: Session = Depends(get_db)):
    case = db.get(Case, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")

    report, intel = run_workflow(case.id, case.query_text)

    case.category = intel.category
    case.report = report.model_dump(mode="json")
    case.status = "in_review"
    db.commit()
    return report