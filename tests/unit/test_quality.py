from datetime import UTC, datetime, timedelta

from velib.quality import check_capacity, check_counts, find_duplicate_station_codes, is_stale


def test_find_duplicate_station_codes_returns_codes_seen_more_than_once():
    rows = [
        {"station_code": "16107"},
        {"station_code": "40001"},
        {"station_code": "16107"},
    ]

    assert find_duplicate_station_codes(rows) == {"16107"}


def test_find_duplicate_station_codes_is_empty_when_all_unique():
    rows = [{"station_code": "16107"}, {"station_code": "40001"}]

    assert find_duplicate_station_codes(rows) == set()


def _status_row(**overrides):
    row = {
        "station_code": "16107",
        "bikes_available": 8,
        "mechanical_available": 3,
        "ebike_available": 5,
        "docks_available": 27,
    }
    row.update(overrides)
    return row


def test_check_counts_accepts_coherent_row():
    assert check_counts(_status_row()) == []


def test_check_counts_flags_negative_values():
    assert check_counts(_status_row(docks_available=-1)) == ["negative docks_available"]


def test_check_counts_flags_types_not_matching_total():
    assert check_counts(_status_row(bikes_available=10)) == [
        "mechanical + ebike != bikes_available"
    ]


def test_check_capacity_accepts_row_within_capacity():
    assert check_capacity(_status_row(bikes_available=8, docks_available=27), capacity=35) == []


def test_check_capacity_flags_more_bikes_and_docks_than_capacity():
    row = _status_row(bikes_available=8, docks_available=30)

    assert check_capacity(row, capacity=35) == ["bikes + docks > capacity"]


REFERENCE_TIME = datetime(2026, 12, 17, 16, 37, 5, tzinfo=UTC)


def test_is_stale_false_for_recent_report():
    row = _status_row(last_reported=REFERENCE_TIME - timedelta(minutes=30))

    assert is_stale(row, reference_time=REFERENCE_TIME, max_age=timedelta(hours=6)) is False


def test_is_stale_true_for_old_report():
    row = _status_row(last_reported=REFERENCE_TIME - timedelta(hours=7))

    assert is_stale(row, reference_time=REFERENCE_TIME, max_age=timedelta(hours=6)) is True
