import copy

import pytest

from velib.pipeline import run_station_info, run_station_status

pytestmark = pytest.mark.integration


def test_run_station_status_loads_every_valid_row(db, fake_session, station_status_payload):
    summary = run_station_status(db, fake_session(station_status_payload))

    assert summary == {
        "new_payload": True,
        "loaded": len(station_status_payload["data"]["stations"]),
        "rejected": 0,
        "stale": 0,
    }


def test_run_station_status_stops_early_on_known_payload(db, fake_session, station_status_payload):
    run_station_status(db, fake_session(station_status_payload))

    summary = run_station_status(db, fake_session(station_status_payload))

    assert summary == {"new_payload": False, "loaded": 0, "rejected": 0, "stale": 0}


def test_run_station_status_rejects_incoherent_rows(db, fake_session, station_status_payload):
    payload = copy.deepcopy(station_status_payload)
    payload["data"]["stations"][0]["num_bikes_available"] = 99

    summary = run_station_status(db, fake_session(payload))

    assert summary["rejected"] == 1
    assert summary["loaded"] == len(payload["data"]["stations"]) - 1


def test_run_station_status_counts_but_keeps_stale_rows(db, fake_session, station_status_payload):
    payload = copy.deepcopy(station_status_payload)
    payload["data"]["stations"][0]["last_reported"] = payload["lastUpdatedOther"] - 7 * 3600

    summary = run_station_status(db, fake_session(payload))

    assert summary["stale"] == 1
    assert summary["loaded"] == len(payload["data"]["stations"])


def test_run_station_status_refuses_duplicate_stations(db, fake_session, station_status_payload):
    payload = copy.deepcopy(station_status_payload)
    payload["data"]["stations"].append(copy.deepcopy(payload["data"]["stations"][0]))

    with pytest.raises(ValueError, match="duplicate"):
        run_station_status(db, fake_session(payload))


def test_run_station_info_creates_one_version_per_station(
    db, fake_session, station_information_payload
):
    summary = run_station_info(db, fake_session(station_information_payload))

    assert summary == {
        "new_payload": True,
        "new_versions": len(station_information_payload["data"]["stations"]),
    }


def test_run_station_info_stops_early_on_known_payload(
    db, fake_session, station_information_payload
):
    run_station_info(db, fake_session(station_information_payload))

    summary = run_station_info(db, fake_session(station_information_payload))

    assert summary == {"new_payload": False, "new_versions": 0}
