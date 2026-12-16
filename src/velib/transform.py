def fill_rate(bikes_available: int, capacity: int) -> float | None:
    """Part de la capacité occupée par des vélos (0 à 1), ou None si la capacité est nulle."""
    if capacity == 0:
        return None
    return bikes_available / capacity
