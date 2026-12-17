"""Historise chaque jour le référentiel des stations Vélib' (SCD2) dans PostgreSQL."""

import os
from datetime import UTC, datetime, timedelta

from airflow.sdk import dag, task


@dag(
    dag_id="velib_station_info",
    schedule="@daily",
    start_date=datetime(2026, 12, 1, tzinfo=UTC),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=10)},
    tags=["velib"],
)
def velib_station_info():
    @task
    def collect_station_info() -> dict:
        import psycopg
        import requests

        from velib.load import apply_schema
        from velib.pipeline import run_station_info

        with psycopg.connect(os.environ["VELIB_DB_URL"]) as conn, requests.Session() as session:
            apply_schema(conn)
            return run_station_info(conn, session)

    collect_station_info()


velib_station_info()
