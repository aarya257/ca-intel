from datetime import datetime
from uuid import UUID
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class CaseCreate(BaseModel):
    query_text: str = Field(min_length=5, max_length=10000)


class CaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    query_text: str
    category: str | None
    status: str
    created_at: datetime

class CitationItem(BaseModel):
    act: str
    section: str
    note: str


class CaseItem(BaseModel):
    """Shape the Next.js dashboard expects."""
    id: str
    clientName: str
    queryType: str
    section: str
    taxYear: str
    demandAmount: str
    deadline: str
    riskScore: int
    riskLevel: str
    riskReasons: list[str]
    assignedCA: str
    status: str
    aiSummary: str
    citations: list[CitationItem]


class DecisionIn(BaseModel):
    status: Literal["Approved", "In Review"]