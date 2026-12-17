from collections import Counter
from datetime import datetime, timedelta

COUNT_FIELDS = ("bikes_available", "mechanical_available", "ebike_available", "docks_available")


def find_duplicate_station_codes(rows: list[dict]) -> set[str]:
    """Codes de station présents plus d'une fois dans un même relevé."""
    counts = Counter(row["station_code"] for row in rows)
    return {code for code, count in counts.items() if count > 1}


def check_counts(row: dict) -> list[str]:
    """Vérifie la cohérence des compteurs de vélos et de bornes d'une station.

    Retourne une liste de messages d'erreur, vide si tout est correct.
    """
    errors = []
    if row["mechanical_available"] + row["ebike_available"] != row["bikes_available"]:
        errors.append("mechanical + ebike != bikes_available")
    for field in COUNT_FIELDS:
        if row[field] < 0:
            errors.append(f"negative {field}")
    return errors


def check_capacity(row: dict, capacity: int) -> list[str]:
    """Vérifie que le nombre de vélos et de bornes ne dépasse pas la capacité.

    Retourne une liste de messages d'erreur, vide si tout est correct.
    """
    errors = []
    if row["bikes_available"] + row["docks_available"] > capacity:
        errors.append("bikes + docks > capacity")
    return errors


def is_stale(row: dict, reference_time: datetime, max_age: timedelta) -> bool:
    """Indique si la dernière mise à jour d'une station est trop ancienne."""
    return row["last_reported"] < reference_time - max_age
