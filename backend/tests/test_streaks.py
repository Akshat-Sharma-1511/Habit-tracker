import datetime

from app.services.streaks import calculate_streaks


def test_empty_history():
    today = datetime.date(2026, 12, 16)
    stats = calculate_streaks([], today)
    assert stats.current_streak == 0
    assert stats.longest_streak == 0
    assert stats.completion_rate == 0.0


def test_all_done():
    today = datetime.date(2026, 12, 16)
    entries = [
        (datetime.date(2026, 12, 14), "done"),
        (datetime.date(2026, 12, 15), "done"),
        (datetime.date(2026, 12, 16), "done"),
    ]
    stats = calculate_streaks(entries, today)
    assert stats.current_streak == 3
    assert stats.longest_streak == 3
    assert stats.completion_rate == 1.0


def test_miss_in_the_middle():
    today = datetime.date(2026, 12, 16)
    entries = [
        (datetime.date(2026, 12, 13), "done"),
        (datetime.date(2026, 12, 14), "missed"),
        (datetime.date(2026, 12, 15), "done"),
        (datetime.date(2026, 12, 16), "done"),
    ]
    stats = calculate_streaks(entries, today)
    assert stats.current_streak == 2
    assert stats.longest_streak == 2
    assert stats.completion_rate == 0.75


def test_skipped_days_pause_streak():
    today = datetime.date(2026, 12, 16)
    entries = [
        (datetime.date(2026, 12, 13), "done"),
        (datetime.date(2026, 12, 14), "skipped"),
        (datetime.date(2026, 12, 15), "done"),
        (datetime.date(2026, 12, 16), "done"),
    ]
    stats = calculate_streaks(entries, today)
    assert stats.current_streak == 3
    assert stats.longest_streak == 3
    assert stats.completion_rate == 1.0


def test_today_pending_does_not_break_streak():
    today = datetime.date(2026, 12, 16)
    entries = [
        (datetime.date(2026, 12, 14), "done"),
        (datetime.date(2026, 12, 15), "done"),
    ]
    stats = calculate_streaks(entries, today)
    assert stats.current_streak == 2
    assert stats.longest_streak == 2
    assert stats.completion_rate == 1.0


def test_gaps_with_no_checkin_count_as_missed():
    today = datetime.date(2026, 12, 16)
    entries = [
        (datetime.date(2026, 12, 12), "done"),
        (datetime.date(2026, 12, 13), "done"),
        # Dec 14 and Dec 15 have no check-in -> treated as missed
        (datetime.date(2026, 12, 16), "done"),
    ]
    stats = calculate_streaks(entries, today)
    assert stats.current_streak == 1
    assert stats.longest_streak == 2
    assert stats.completion_rate == 0.6


def test_longest_vs_current_streak():
    today = datetime.date(2026, 12, 16)
    entries = [
        (datetime.date(2026, 12, 10), "done"),
        (datetime.date(2026, 12, 11), "done"),
        (datetime.date(2026, 12, 12), "done"),
        (datetime.date(2026, 12, 13), "done"),
        (datetime.date(2026, 12, 14), "missed"),
        (datetime.date(2026, 12, 15), "done"),
        (datetime.date(2026, 12, 16), "missed"),
    ]
    stats = calculate_streaks(entries, today)
    assert stats.current_streak == 0
    assert stats.longest_streak == 4
    assert stats.completion_rate == round(5 / 7, 4)
