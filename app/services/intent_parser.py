import calendar
import re
from datetime import date, datetime, time

from app.schemas import ExecutionType, Frequency, ParsedIntent


REGIONS = (
    "北京", "上海", "天津", "重庆", "河北", "山西", "辽宁", "吉林", "黑龙江",
    "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南",
    "广东", "海南", "四川", "贵州", "云南", "陕西", "甘肃", "青海", "台湾",
    "内蒙古", "广西", "西藏", "宁夏", "新疆", "香港", "澳门",
)


def _subtract_months(value: date, months: int) -> date:
    month_index = value.year * 12 + value.month - 1 - months
    year, month_zero = divmod(month_index, 12)
    month = month_zero + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def _parse_date_range(query: str, today: date) -> tuple[date | None, date | None]:
    recent = re.search(r"最近\s*(\d+)\s*个?月", query)
    if recent:
        months = int(recent.group(1))
        return _subtract_months(today, months), today

    exact_month = re.search(r"(20\d{2})\s*年\s*(\d{1,2})\s*月(?:份)?", query)
    if exact_month:
        year, month = map(int, exact_month.groups())
        if 1 <= month <= 12:
            last_day = calendar.monthrange(year, month)[1]
            return date(year, month, 1), date(year, month, last_day)
    return None, None


def _parse_trigger_time(query: str) -> time | None:
    match = re.search(r"(\d{1,2})\s*(?::|：|点|时)\s*(\d{1,2})?\s*分?", query)
    if not match:
        return None
    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return time(hour, minute)
    return None


def _parse_frequency(query: str) -> Frequency:
    if re.search(r"每(?:天|日)", query):
        return Frequency.daily
    if "每周" in query or "每星期" in query:
        return Frequency.weekly
    return Frequency.once


def _parse_region(query: str) -> str | None:
    for region in sorted(REGIONS, key=len, reverse=True):
        if region in query:
            return region
    return None


def _parse_topic(query: str, region: str | None) -> str:
    patterns = (
        r"区域内的\s*([\u4e00-\u9fa5A-Za-z0-9+#-]{1,30}?)(?:相关的)?(?:招标|采购)信息",
        r"(?:省|市)?\s*([\u4e00-\u9fa5A-Za-z0-9+#-]{1,30}?)(?:相关的)?(?:招标|采购)信息",
    )
    cleaned = query
    if region:
        cleaned = cleaned.replace(region + "省", "").replace(region + "市", "").replace(region, "")
    cleaned = re.sub(r"最近\s*\d+\s*个?月", "", cleaned)
    cleaned = re.sub(r"20\d{2}\s*年\s*\d{1,2}\s*月(?:份)?", "", cleaned)
    for pattern in patterns:
        match = re.search(pattern, cleaned)
        if match:
            topic = match.group(1).strip("的在内 ")
            if topic:
                return topic
    return "未识别主题"


def parse_intent(query: str, now: datetime | None = None) -> ParsedIntent:
    now = now or datetime.now()
    region = _parse_region(query)
    topic = _parse_topic(query, region)
    start_date, end_date = _parse_date_range(query, now.date())
    frequency = _parse_frequency(query)
    trigger_time = _parse_trigger_time(query)

    scheduled_words = ("发送", "推送", "汇总后", "定时", "每天", "每日", "每周", "今天", "明天")
    is_scheduled = frequency != Frequency.once or any(word in query for word in scheduled_words) and trigger_time is not None
    execution_type = ExecutionType.scheduled if is_scheduled else ExecutionType.immediate

    problems: list[str] = []
    if topic == "未识别主题":
        problems.append("请补充需要查询的主题或关键词")
    if execution_type == ExecutionType.scheduled and trigger_time is None:
        problems.append("请补充定时任务的触发时间")

    return ParsedIntent(
        original_query=query,
        topic=topic,
        region=region,
        start_date=start_date,
        end_date=end_date,
        execution_type=execution_type,
        frequency=frequency,
        trigger_time=trigger_time,
        needs_clarification=bool(problems),
        clarification_message="；".join(problems) if problems else None,
    )

