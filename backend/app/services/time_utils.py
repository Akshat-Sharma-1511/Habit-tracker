import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def get_user_today(timezone_name: str) -> datetime.date:
    """Return today's calendar date in the user's configured timezone."""
    try:
        tz = ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError:
        tz = datetime.timezone.utc
    return datetime.datetime.now(tz).date()
