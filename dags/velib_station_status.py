"""Collecte toutes les 10 minutes l'état des stations Vélib' dans PostgreSQL."""

import os
from datetime import UTC, datetime, timedelta

from airflow.sdk import dag, task


@dag(
    dag_id="velib_station_status",
    schedule="*/10 * * * *",
    start_date=datetime(2026, 12, 1, tzinfo=UTC),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=2)},
    tags=["velib"],
)
def velib_station_status():
    @task
    def collect_station_status() -> dict:
        # Imports dans la tâche : le DAG est relu toutes les 30 s, autant qu'il reste léger.
        import psycopg
        import requests

        from velib.load import apply_schema
        from velib.pipeline import run_station_status

        # Sortie du « with » sans erreur = commit ; avec une erreur = rollback.
        with psycopg.connect(os.environ["VELIB_DB_URL"]) as conn, requests.Session() as session:
            apply_schema(conn)
            return run_station_status(conn, session)

    collect_station_status()


velib_station_status()
