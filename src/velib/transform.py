from datetime import UTC, datetime


def fill_rate(bikes_available: int, capacity: int) -> float | None:
    """Part de la capacité occupée par des vélos (0 à 1), ou None si la capacité est nulle."""
    if capacity == 0:
        return None
    return bikes_available / capacity


def _bike_types(station: dict) -> dict:
    """Fusionne [{"mechanical": 0}, {"ebike": 8}] en {"mechanical": 0, "ebike": 8}."""
    merged = {}
    for entry in station.get("num_bikes_available_types", []):
        merged.update(entry)
    return merged


def parse_station_status(payload: dict) -> list[dict]:
    rows = []
    for station in payload["data"]["stations"]:
        types = _bike_types(station)
        rows.append(
            {
                "station_code": station["stationCode"],
                "mechanical_available": types.get("mechanical", 0),
                "ebike_available": types.get("ebike", 0),
                "bikes_available": station.get("num_bikes_available", 0),
                "docks_available": station.get("num_docks_available", 0),
                "last_reported": datetime.fromtimestamp(station["last_reported"], tz=UTC),
                "station_id": station["station_id"],
                "is_installed": bool(station["is_installed"]),
                "is_renting": bool(station["is_renting"]),
                "is_returning": bool(station["is_returning"]),
            }
        )
    return rows
