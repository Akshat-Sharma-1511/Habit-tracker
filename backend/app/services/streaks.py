import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class StreakStats:
    current_streak: int
    longest_streak: int
    completion_rate: float


def calculate_streaks(
    entries: list[tuple[datetime.date, str]],
    today: datetime.date,
) -> StreakStats:
    """
    Pure function to compute streak stats from (date, status) check-in pairs.

    Rules:
    - "done" extends the streak.
    - "skipped" pauses the streak (neither extends nor breaks).
    - "missed" (or a past day with no check-in) breaks the streak.
    - Today with no check-in is "pending" and does not break the streak yet.
    """
    status_by_date = {
        entry_date: status
        for entry_date, status in entries
        if entry_date <= today
    }
    if not status_by_date:
        return StreakStats(current_streak=0, longest_streak=0, completion_rate=0.0)

    first_date = min(status_by_date.keys())
    running_streak = 0
    longest_streak = 0
    done_days = 0
    countable_days = 0

    current_day = first_date
    while current_day <= today:
        status = status_by_date.get(current_day)

        if current_day == today and status is None:
            # Today is still pending: don't break the streak or penalize completion_rate
            pass
        elif status == "done":
            running_streak += 1
            longest_streak = max(longest_streak, running_streak)
            done_days += 1
            countable_days += 1
        elif status == "skipped":
            # Skipped pauses the streak and is excluded from completion_rate
            pass
        else:
            # Either status == "missed" or a past day with no check-in (gap)
            running_streak = 0
            countable_days += 1

        current_day += datetime.timedelta(days=1)

    completion_rate = round(done_days / countable_days, 4) if countable_days > 0 else 0.0
    return StreakStats(
        current_streak=running_streak,
        longest_streak=longest_streak,
        completion_rate=completion_rate,
    )
