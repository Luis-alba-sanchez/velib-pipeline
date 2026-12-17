"""Agrégats quotidiens pour les indicateurs (couche mart)."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")


def day_to_aggregate(run_time: datetime) -> date:
    """Jour (calendrier de Paris) à agréger : la veille du jour où tourne le DAG."""
    return run_time.astimezone(PARIS).date() - timedelta(days=1)


def build_station_hourly(conn, day: date) -> int:
    """(Re)calcule mart.station_hourly pour un jour de Paris. Renvoie le nombre de lignes.

    Idempotent : les lignes du jour sont supprimées puis recalculées.
    Ne fait pas de commit : c'est l'appelant (le DAG) qui valide la transaction.
    """
    with conn.cursor() as cur:
        cur.execute("DELETE FROM mart.station_hourly WHERE day = %(day)s", {"day": day})
        cur.execute(
            """
            INSERT INTO mart.station_hourly (
                day, hour, station_code, samples, empty_samples, full_samples,
                avg_bikes, avg_mechanical, avg_ebike, avg_fill_rate
            )
            WITH bornes AS (
                SELECT
                    %(day)s::date::timestamp AT TIME ZONE 'Europe/Paris'       AS debut,
                    (%(day)s::date + 1)::timestamp AT TIME ZONE 'Europe/Paris' AS fin
            ),
            tics AS (
                SELECT generate_series(debut, fin - interval '10 minutes', interval '10 minutes')
                    AS tic
                FROM bornes
            ),
            stations AS (
                SELECT DISTINCT ss.station_code
                FROM core.station_status AS ss, bornes AS b
                WHERE ss.last_reported >= b.debut - interval '6 hours'
                  AND ss.last_reported < b.fin
            ),
            echantillons AS (
                SELECT t.tic, s.station_code, e.*
                FROM tics AS t
                CROSS JOIN stations AS s
                CROSS JOIN LATERAL (
                    -- Dernier relevé connu à l'instant du tic, s'il a moins de 6 heures.
                    SELECT bikes_available, mechanical_available, ebike_available,
                           docks_available, is_installed
                    FROM core.station_status AS ss
                    WHERE ss.station_code = s.station_code
                      AND ss.last_reported <= t.tic
                      AND ss.last_reported > t.tic - interval '6 hours'
                    ORDER BY ss.last_reported DESC
                    LIMIT 1
                ) AS e
                WHERE e.is_installed
            )
            SELECT
                %(day)s,
                extract(hour FROM tic AT TIME ZONE 'Europe/Paris'),
                station_code,
                count(*),
                count(*) FILTER (WHERE bikes_available = 0),
                count(*) FILTER (WHERE docks_available = 0),
                avg(bikes_available),
                avg(mechanical_available),
                avg(ebike_available),
                avg(bikes_available::double precision
                    / nullif(bikes_available + docks_available, 0))
            FROM echantillons
            GROUP BY 1, 2, 3
            """,
            {"day": day},
        )
        return cur.rowcount
