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


def _parse_one_status(station: dict) -> dict:
    """Transforme une station brute de station_status.json en ligne plate.

    Identifiants, états et date sont obligatoires (KeyError si absents) ;
    les compteurs de vélos et de bornes absents valent 0.
    """
    types = _bike_types(station)
    return {
        "station_id": station["station_id"],
        "station_code": station["stationCode"],
        "bikes_available": station.get("num_bikes_available", 0),
        "mechanical_available": types.get("mechanical", 0),
        "ebike_available": types.get("ebike", 0),
        "docks_available": station.get("num_docks_available", 0),
        "is_installed": bool(station["is_installed"]),
        "is_renting": bool(station["is_renting"]),
        "is_returning": bool(station["is_returning"]),
        "last_reported": datetime.fromtimestamp(station["last_reported"], tz=UTC),
    }


def parse_station_status(payload: dict) -> list[dict]:
    """Une ligne par station à partir du JSON complet de station_status."""
    return [_parse_one_status(station) for station in payload["data"]["stations"]]


def parse_station_information(payload: dict) -> list[dict]:
    """Une ligne par station à partir du JSON complet de station_information."""
    return [
        {
            "station_id": station["station_id"],
            "station_code": station["stationCode"],
            "name": station["name"],
            "lat": station["lat"],
            "lon": station["lon"],
            "capacity": station["capacity"],
        }
        for station in payload["data"]["stations"]
    ]
