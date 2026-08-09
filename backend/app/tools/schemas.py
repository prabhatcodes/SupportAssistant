from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class SearchKbIn(BaseModel):
    query: str = Field(min_length=2)
    top_k: int = Field(default=4, ge=1, le=10)


class KbHit(BaseModel):
    doc_id: int
    title: str
    snippet: str
    score: float
    chunk_count: int


class SearchKbOut(BaseModel):
    hits: list[KbHit]


class GetChunkIn(BaseModel):
    doc_id: int
    chunk_id: int = Field(ge=0, description="zero-based chunk index within the document")


class GetChunkOut(BaseModel):
    doc_id: int
    chunk_id: int
    title: str
    text: str


class LookupTicketIn(BaseModel):
    ticket_id: int = Field(gt=0)


class TicketRecord(BaseModel):
    id: int
    subject: str
    body: str
    status: str
    category: str
    created_at: datetime
    resolved_at: datetime | None


class LookupTicketOut(BaseModel):
    found: bool
    ticket: TicketRecord | None = None


class AggregateIn(BaseModel):
    template: Literal[
        "count_by_status",
        "count_by_category",
        "avg_resolution_hours",
        "resolved_in_category",
        "oldest_open",
    ]
    status: str | None = None
    category: str | None = None
    limit: int = Field(default=5, ge=1, le=20)


class AggregateOut(BaseModel):
    template: str
    rows: list[dict[str, object]]


class SummarizeIn(BaseModel):
    ticket_id: int | None = None
    text: str | None = None

    @model_validator(mode="after")
    def one_of(self) -> "SummarizeIn":
        if (self.ticket_id is None) == (self.text is None):
            raise ValueError("provide exactly one of ticket_id or text")
        return self


class SummarizeOut(BaseModel):
    summary: str


class ClassifyIntentIn(BaseModel):
    query: str = Field(min_length=1)


class ClassifyIntentOut(BaseModel):
    intent: str
    tier: str
    ticket_ids: list[int]
    reasons: list[str]


class EscalateIn(BaseModel):
    reason: str = Field(min_length=5)
    ticket_id: int | None = None


class EscalateOut(BaseModel):
    escalated: bool
    reference: str


class FinalResponse(BaseModel):
    answer: str = Field(min_length=20)
    sources: list[str] = Field(default_factory=list)
    escalated: bool = False
