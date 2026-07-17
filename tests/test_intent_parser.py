from datetime import datetime

from app.schemas import ExecutionType, Frequency
from app.services.intent_parser import parse_intent


NOW = datetime(2026, 7, 17, 10, 0)


def test_parse_immediate_query() -> None:
    result = parse_intent("最近1个月安徽省区域内的服务器招标信息都有哪些", NOW)
    assert result.topic == "服务器"
    assert result.region == "安徽"
    assert result.execution_type == ExecutionType.immediate
    assert result.frequency == Frequency.once
    assert result.start_date.isoformat() == "2026-06-17"


def test_parse_daily_subscription() -> None:
    result = parse_intent("最近3个月上海的充电桩招标信息，请每天早上9点汇总给我", NOW)
    assert result.topic == "充电桩"
    assert result.region == "上海"
    assert result.execution_type == ExecutionType.scheduled
    assert result.frequency == Frequency.daily
    assert result.trigger_time.isoformat() == "09:00:00"


def test_parse_exact_month() -> None:
    result = parse_intent("2026年3月份上海区域内的充电桩招标信息都有哪些", NOW)
    assert result.start_date.isoformat() == "2026-03-01"
    assert result.end_date.isoformat() == "2026-03-31"

