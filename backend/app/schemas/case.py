from datetime import datetime
from uuid import UUID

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
