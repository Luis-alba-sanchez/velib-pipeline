from datetime import UTC, date, datetime

from velib.aggregates import day_to_aggregate


def test_day_to_aggregate_is_the_previous_day():
    assert day_to_aggregate(datetime(2026, 12, 17, 2, 30, tzinfo=UTC)) == date(2026, 12, 16)


def test_day_to_aggregate_uses_paris_calendar():
    # 23 h 30 UTC le 16 = 0 h 30 à Paris le 17 : la veille est donc le 16.
    assert day_to_aggregate(datetime(2026, 12, 16, 23, 30, tzinfo=UTC)) == date(2026, 12, 16)
