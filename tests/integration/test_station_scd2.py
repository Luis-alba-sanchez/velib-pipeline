from datetime import UTC, datetime, timedelta

import pytest

from velib.load import upsert_stations
from velib.transform import parse_station_information

pytestmark = pytest.mark.integration

T1 = datetime(2026, 12, 17, tzinfo=UTC)
T2 = T1 + timedelta(days=1)


def _versions(conn, station_code: str) -> list[tuple]:
    return conn.execute(
        "SELECT capacity, valid_from, valid_to FROM core.station"
        " WHERE station_code = %s ORDER BY valid_from",
        (station_code,),
    ).fetchall()


def test_first_load_creates_one_current_version_per_station(db, station_information_payload):
    rows = parse_station_information(station_information_payload)

    assert upsert_stations(db, rows, valid_from=T1) == len(rows)
    assert _versions(db, rows[0]["station_code"]) == [(rows[0]["capacity"], T1, None)]


def test_reloading_same_stations_changes_nothing(db, station_information_payload):
    rows = parse_station_information(station_information_payload)
    upsert_stations(db, rows, valid_from=T1)

    assert upsert_stations(db, rows, valid_from=T2) == 0


def test_capacity_change_closes_old_version_and_opens_new_one(db, station_information_payload):
    rows = parse_station_information(station_information_payload)
    upsert_stations(db, rows, valid_from=T1)
    changed = {**rows[0], "capacity": rows[0]["capacity"] + 5}

    assert upsert_stations(db, [changed], valid_from=T2) == 1
    assert _versions(db, changed["station_code"]) == [
        (rows[0]["capacity"], T1, T2),
        (changed["capacity"], T2, None),
    ]


def test_change_reloaded_with_same_valid_from_corrects_current_version(
    db, station_information_payload
):
    rows = parse_station_information(station_information_payload)
    upsert_stations(db, rows, valid_from=T1)
    changed = {**rows[0], "capacity": rows[0]["capacity"] + 5}

    assert upsert_stations(db, [changed], valid_from=T1) == 1
    assert _versions(db, changed["station_code"]) == [(changed["capacity"], T1, None)]
