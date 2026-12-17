from datetime import timedelta

import pytest

from velib.load import load_station_status, save_raw_payload
from velib.transform import parse_station_status

pytestmark = pytest.mark.integration


def _count(conn) -> int:
    return conn.execute("SELECT count(*) FROM core.station_status").fetchone()[0]


def test_load_station_status_inserts_every_row(db, station_status_payload):
    rows = parse_station_status(station_status_payload)

    inserted = load_station_status(db, rows)

    assert inserted == len(rows)
    assert _count(db) == len(rows)


def test_load_station_status_twice_inserts_nothing_new(db, station_status_payload):
    rows = parse_station_status(station_status_payload)
    load_station_status(db, rows)

    inserted = load_station_status(db, rows)

    assert inserted == 0
    assert _count(db) == len(rows)


def test_load_station_status_keeps_a_newer_report_of_same_station(db, station_status_payload):
    rows = parse_station_status(station_status_payload)
    load_station_status(db, rows)
    newer = {**rows[0], "last_reported": rows[0]["last_reported"] + timedelta(minutes=10)}

    inserted = load_station_status(db, [newer])

    assert inserted == 1


def test_save_raw_payload_stores_each_payload_once(db, station_status_payload):
    assert save_raw_payload(db, "station_status", station_status_payload) is True
    assert save_raw_payload(db, "station_status", station_status_payload) is False


def test_save_raw_payload_keeps_json_queryable(db, station_status_payload):
    save_raw_payload(db, "station_status", station_status_payload)

    count = db.execute(
        "SELECT jsonb_array_length(payload -> 'data' -> 'stations') FROM raw.api_payload"
    ).fetchone()[0]

    assert count == len(station_status_payload["data"]["stations"])
