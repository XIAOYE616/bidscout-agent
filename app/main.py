from pathlib import Path

from fastapi import FastAPI

from app.schemas import ParsedIntent, QueryRequest, ReportRequest, ReportResponse
from app.services.intent_parser import parse_intent
from app.services.report_builder import build_report


app = FastAPI(
    title="BidScout Agent",
    description="智能招投标情报聚合与订阅系统（Phase 1）",
    version="0.1.0",
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/intents/parse", response_model=ParsedIntent)
async def parse_query(payload: QueryRequest) -> ParsedIntent:
    return parse_intent(payload.query)


@app.post("/api/reports/generate", response_model=ReportResponse)
async def generate_report(payload: ReportRequest) -> ReportResponse:
    path = build_report(payload.query, payload.items, Path("reports"))
    return ReportResponse(filename=path.name, item_count=len(payload.items))

