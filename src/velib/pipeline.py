"""Enchaînement complet d'un relevé : API -> raw -> contrôles qualité -> core."""

import logging
from datetime import UTC, datetime, timedelta

from velib.extract import fetch_feed
from velib.load import load_station_status, save_raw_payload, upsert_stations
from velib.quality import check_counts, find_duplicate_station_codes, is_stale
from velib.transform import parse_station_information, parse_station_status

logger = logging.getLogger(__name__)

MAX_REPORT_AGE = timedelta(hours=6)


def run_station_status(conn, session) -> dict:
    """Récupère station_status, stocke le JSON brut puis charge les lignes valides.

    Ne fait pas de commit : c'est l'appelant (le DAG) qui valide la transaction.
    """
    payload = fetch_feed("station_status", session)
    if not save_raw_payload(conn, "station_status", payload):
        return {"new_payload": False, "loaded": 0, "rejected": 0, "stale": 0}

    rows = parse_station_status(payload)

    duplicates = find_duplicate_station_codes(rows)
    if duplicates:
        raise ValueError(f"duplicate station codes: {sorted(duplicates)}")

    valid_rows = []
    rejected_rows = []
    for row in rows:
        errors = check_counts(row)
        if errors:
            logger.warning("Station %s écartée : %s", row["station_code"], errors)
            rejected_rows.append(row)
        else:
            valid_rows.append(row)

    reference_time = datetime.fromtimestamp(payload["lastUpdatedOther"], tz=UTC)
    stale_count = sum(is_stale(row, reference_time, MAX_REPORT_AGE) for row in valid_rows)

    loaded = load_station_status(conn, valid_rows)
    return {
        "new_payload": True,
        "loaded": loaded,
        "rejected": len(rejected_rows),
        "stale": stale_count,
    }


def run_station_info(conn, session) -> dict:
    """Récupère station_information, stocke le JSON brut puis historise les stations (SCD2).

    La date de validité des nouvelles versions est l'heure du relevé de l'API.
    Ne fait pas de commit : c'est l'appelant (le DAG) qui valide la transaction.
    """
    payload = fetch_feed("station_information", session)
    if not save_raw_payload(conn, "station_information", payload):
        return {"new_payload": False, "new_versions": 0}

    rows = parse_station_information(payload)

    duplicates = find_duplicate_station_codes(rows)
    if duplicates:
        raise ValueError(f"duplicate station codes: {sorted(duplicates)}")

    valid_from = datetime.fromtimestamp(payload["lastUpdatedOther"], tz=UTC)
    new_versions = upsert_stations(conn, rows, valid_from=valid_from)
    return {"new_payload": True, "new_versions": new_versions}
