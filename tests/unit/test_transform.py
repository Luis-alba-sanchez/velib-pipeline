from velib.transform import fill_rate, parse_station_status


def test_fill_rate_is_bikes_divided_by_capacity():
    assert fill_rate(bikes_available=10, capacity=20) == 0.5


def test_fill_rate_is_none_when_capacity_is_zero():
    assert fill_rate(bikes_available=0, capacity=0) is None


def test_parse_station_status_returns_one_row_per_station(station_status_payload):
    rows = parse_station_status(station_status_payload)

    assert [row["station_code"] for row in rows] == ["16107", "40001", "TEST-NO-EBIKE"]
