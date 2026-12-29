from datetime import date, datetime
from zoneinfo import ZoneInfo

INDIA_TIMEZONE = ZoneInfo("Asia/Kolkata")


def india_today() -> date:
    return datetime.now(INDIA_TIMEZONE).date()
