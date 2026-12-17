from datetime import UTC, date, datetime

import pytest

from velib.aggregates import build_station_hourly
from velib.load import load_station_status

pytestmark = pytest.mark.integration

DAY = date(2026, 12, 10)  # en décembre, Paris = UTC + 1


def _status(code, when, bikes, docks, installed=True):
    """Un relevé minimal ; les vélos sont tous mécaniques."""
    return {
        "station_id": int(code),
        "station_code": code,
        "last_reported": when,
        "bikes_available": bikes,
        "mechanical_available": bikes,
        "ebike_available": 0,
        "docks_available": docks,
        "is_installed": installed,
        "is_renting": True,
        "is_returning": True,
    }


def _hourly(conn, day=DAY):
    rows = conn.execute(
        "SELECT hour, station_code, samples, empty_samples, full_samples, avg_fill_rate"
        " FROM mart.station_hourly WHERE day = %s ORDER BY station_code, hour",
        (day,),
    ).fetchall()
    return {(row[0], row[1]): row[2:] for row in rows}


def test_counts_empty_samples_every_ten_minutes(db):
    load_station_status(
        db,
        [
            # 7 h UTC = 8 h à Paris : station vide, puis à moitié pleine 30 minutes plus tard.
            _status("16107", datetime(2026, 12, 10, 7, 0, tzinfo=UTC), bikes=0, docks=10),
            _status("16107", datetime(2026, 12, 10, 7, 30, tzinfo=UTC), bikes=5, docks=5),
        ],
    )

    build_station_hourly(db, DAY)

    samples, empty, full, fill = _hourly(db)[(8, "16107")]
    assert (samples, empty, full) == (6, 3, 0)
    assert fill == pytest.approx(0.25)  # 3 tics à 0 % puis 3 tics à 50 %


def test_ignores_reports_older_than_six_hours(db):
    load_station_status(db, [_status("16107", datetime(2026, 12, 10, 7, 0, tzinfo=UTC), 3, 7)])

    build_station_hourly(db, DAY)

    assert {hour for hour, _ in _hourly(db)} == {8, 9, 10, 11, 12, 13}


def test_uses_the_paris_calendar_day(db):
    # 23 h 30 UTC le 9 = 0 h 30 à Paris le 10.
    load_station_status(db, [_status("16107", datetime(2026, 12, 9, 23, 30, tzinfo=UTC), 3, 7)])

    build_station_hourly(db, date(2026, 12, 9))
    build_station_hourly(db, DAY)

    assert _hourly(db, date(2026, 12, 9)) == {}
    assert _hourly(db)[(0, "16107")][0] == 3  # tics de 0 h 30, 0 h 40 et 0 h 50


def test_skips_stations_that_are_not_installed(db):
    load_station_status(
        db,
        [_status("16107", datetime(2026, 12, 10, 7, 0, tzinfo=UTC), 0, 0, installed=False)],
    )

    build_station_hourly(db, DAY)

    assert _hourly(db) == {}


def test_running_twice_gives_the_same_result(db):
    load_station_status(db, [_status("16107", datetime(2026, 12, 10, 7, 0, tzinfo=UTC), 3, 7)])

    first = build_station_hourly(db, DAY)
    second = build_station_hourly(db, DAY)

    assert first == second == 6
    assert len(_hourly(db)) == 6
