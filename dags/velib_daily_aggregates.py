"""Calcule chaque nuit les agrégats horaires de la veille (couche mart) pour les indicateurs."""

import os
from datetime import UTC, datetime, timedelta

from airflow.sdk import dag, task


@dag(
    dag_id="velib_daily_aggregates",
    schedule="30 2 * * *",  # 2 h 30 UTC = 3 h 30 à Paris l'hiver, 4 h 30 l'été
    start_date=datetime(2026, 12, 1, tzinfo=UTC),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=10)},
    tags=["velib"],
)
def velib_daily_aggregates():
    @task
    def build_daily_aggregates(dag_run=None) -> dict:
        import psycopg

        from velib.aggregates import build_station_hourly, day_to_aggregate
        from velib.load import apply_schema

        # run_after = moment prévu du run (toujours renseigné, même pour un lancement manuel).
        day = day_to_aggregate(dag_run.run_after)
        with psycopg.connect(os.environ["VELIB_DB_URL"]) as conn:
            apply_schema(conn)
            rows = build_station_hourly(conn, day)
        return {"day": day.isoformat(), "rows": rows}

    build_daily_aggregates()


velib_daily_aggregates()
