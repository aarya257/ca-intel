from datetime import date
from decimal import Decimal
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, Field


class QueryIntel(BaseModel):
    category: Literal["notice", "itr", "tds", "other"]
    notice_type: str | None = None
    section: str | None = None
    sections: list[str] = Field(default_factory=list)
    tax_year: str | None = None
    deadline: date | None = None
    amount: Decimal | None = None
    missing_fields: list[str] = []
    confidence: float = 0.0


class Citation(BaseModel):
    source: str
    section: str | None = None
    page: int | None = None
    url: str
    snippet: str


class RiskResult(BaseModel):
    score: float
    band: Literal["low", "medium", "high"]
    top_factors: list[str] = []


class CaseReport(BaseModel):
    case_id: UUID
    answer: str
    citations: list[Citation] = []
    risk: RiskResult
    recommended_ca_id: int | None = None
    needs_human_review: bool = True