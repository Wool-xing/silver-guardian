"""Timezone utilities — format UTC datetimes in user's local timezone."""
from datetime import datetime, timezone as dt_timezone
from zoneinfo import ZoneInfo, available_timezones


def format_in_timezone(dt: datetime, tz: str) -> str:
    """Convert UTC datetime to user timezone ISO string."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=dt_timezone.utc)
    try:
        local = dt.astimezone(ZoneInfo(tz))
    except Exception:
        local = dt.astimezone(ZoneInfo("Asia/Shanghai"))
    return local.isoformat()


def now_in_timezone(tz: str) -> datetime:
    """Get current time in user timezone."""
    try:
        return datetime.now(ZoneInfo(tz))
    except Exception:
        return datetime.now(ZoneInfo("Asia/Shanghai"))


def validate_timezone(tz: str) -> bool:
    """Check if timezone string is valid."""
    return tz in available_timezones()


COMMON_TIMEZONES = [
    "Asia/Shanghai",
    "Asia/Tokyo",
    "Asia/Seoul",
    "Asia/Singapore",
    "Asia/Kolkata",
    "Asia/Dubai",
    "Europe/London",
    "Europe/Paris",
    "Europe/Berlin",
    "Europe/Moscow",
    "Africa/Cairo",
    "Africa/Lagos",
    "America/New_York",
    "America/Chicago",
    "America/Denver",
    "America/Los_Angeles",
    "America/Sao_Paulo",
    "America/Mexico_City",
    "America/Toronto",
    "Australia/Sydney",
    "Pacific/Auckland",
]
