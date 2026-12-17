"""Agrégats quotidiens pour les indicateurs (couche mart)."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")


def day_to_aggregate(run_time: datetime) -> date:
    """Jour (calendrier de Paris) à agréger : la veille du jour où tourne le DAG."""
    return run_time.astimezone(PARIS).date() - timedelta(days=1)
