from velib.transform import fill_rate, parse_station_status


def test_fill_rate_is_bikes_divided_by_capacity():
    assert fill_rate(bikes_available=10, capacity=20) == 0.5


def test_fill_rate_is_none_when_capacity_is_zero():
    assert fill_rate(bikes_available=0, capacity=0) is None


def test_parse_station_status_returns_one_row_per_station(station_status_payload):
    rows = parse_station_status(station_status_payload)

    assert [row["station_code"] for row in rows] == ["16107", "40001", "TEST-NO-EBIKE"]


def _row_for(rows, station_code):
    return next(row for row in rows if row["station_code"] == station_code)


def test_parse_station_status_splits_mechanical_and_ebike(station_status_payload):
    row = _row_for(parse_station_status(station_status_payload), "16107")

    assert row["mechanical_available"] == 0
    assert row["ebike_available"] == 8
    assert row["bikes_available"] == 8
    assert row["docks_available"] == 27


def test_parse_station_status_missing_bike_type_counts_as_zero(station_status_payload):
    row = _row_for(parse_station_status(station_status_payload), "TEST-NO-EBIKE")

    assert row["mechanical_available"] == 3
    assert row["ebike_available"] == 0
