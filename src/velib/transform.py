def fill_rate(bikes_available: int, capacity: int) -> float | None:
    """Part de la capacité occupée par des vélos (0 à 1), ou None si la capacité est nulle."""
    if capacity == 0:
        return None
    return bikes_available / capacity


def parse_station_status(payload: dict) -> list[dict]:
    stations = payload["data"]["stations"]
    return [{"station_code": station["stationCode"]} for station in stations]
