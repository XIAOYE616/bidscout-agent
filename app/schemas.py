from datetime import date, time
from enum import Enum

from pydantic import BaseModel, Field, HttpUrl


class ExecutionType(str, Enum):
    immediate = "immediate"
    scheduled = "scheduled"


class Frequency(str, Enum):
    once = "once"
    daily = "daily"
    weekly = "weekly"


class QueryRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)


class ParsedIntent(BaseModel):
    original_query: str
    topic: str
    region: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    execution_type: ExecutionType = ExecutionType.immediate
    frequency: Frequency = Frequency.once
    trigger_time: time | None = None
    needs_clarification: bool = False
    clarification_message: str | None = None


class TenderItem(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    published_at: date
    source_url: HttpUrl
    summary: str = Field(min_length=1)
    attachment_url: HttpUrl | None = None


class ReportRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    items: list[TenderItem]


class ReportResponse(BaseModel):
    filename: str
    item_count: int

