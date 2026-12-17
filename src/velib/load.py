from datetime import datetime
from pathlib import Path

from psycopg.types.json import Jsonb

SQL_DIR = Path(__file__).parent / "sql"
SCHEMA_FILES = ["schema.sql", "mart.sql"]  # l'ordre compte : mart lit raw et core


def apply_schema(conn):
    """Apply the schema to the database."""
    for name in SCHEMA_FILES:
        conn.execute((SQL_DIR / name).read_text(encoding="utf-8"))


def load_station_status(conn, rows: list[dict]) -> int:
    """Load station status rows into the database.

    Returns the number of rows inserted.
    """
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO core.station_status (
                station_id,
                station_code,
                last_reported,
                bikes_available,
                mechanical_available,
                ebike_available,
                docks_available,
                is_installed,
                is_renting,
                is_returning
            )
            VALUES (
                %(station_id)s,
                %(station_code)s,
                %(last_reported)s,
                %(bikes_available)s,
                %(mechanical_available)s,
                %(ebike_available)s,
                %(docks_available)s,
                %(is_installed)s,
                %(is_renting)s,
                %(is_returning)s
            )
            ON CONFLICT (station_code, last_reported) DO NOTHING
            """,
            rows,
        )
        return cur.rowcount


def save_raw_payload(conn, feed: str, payload: dict) -> bool:
    """Save a raw JSON payload to the database.

    Returns True if the payload was inserted, False if it was already present.
    """
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO raw.api_payload (feed, last_updated, payload)
            VALUES (%s, to_timestamp(%s), %s)
            ON CONFLICT (feed, last_updated) DO NOTHING
            """,
            (feed, payload["lastUpdatedOther"], Jsonb(payload)),
        )
        return cur.rowcount > 0


def upsert_stations(conn, rows: list[dict], valid_from: datetime) -> int:
    """Upsert station rows into the database.

    Returns the number of rows inserted or updated.
    """
    changed_count = 0
    with conn.cursor() as cur:
        for row in rows:
            cur.execute(
                """
                SELECT station_id, name, lat, lon, capacity, valid_from
                FROM core.station
                WHERE station_code = %s AND valid_to IS NULL
                FOR UPDATE
                """,
                (row["station_code"],),
            )
            current = cur.fetchone()
            values = (
                row["station_id"],
                row["name"],
                row["lat"],
                row["lon"],
                row["capacity"],
            )

            if current is not None and current[:5] == values:
                continue

            if current is not None and current[5] == valid_from:
                cur.execute(
                    """
                    UPDATE core.station
                    SET station_id = %s, name = %s, lat = %s, lon = %s, capacity = %s
                    WHERE station_code = %s AND valid_from = %s
                    """,
                    (*values, row["station_code"], valid_from),
                )
            else:
                if current is not None:
                    cur.execute(
                        """
                        UPDATE core.station
                        SET valid_to = %s
                        WHERE station_code = %s AND valid_from = %s
                        """,
                        (valid_from, row["station_code"], current[5]),
                    )
                cur.execute(
                    """
                    INSERT INTO core.station (
                        station_code, station_id, name, lat, lon, capacity,
                        valid_from, valid_to
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, NULL)
                    """,
                    (row["station_code"], *values, valid_from),
                )
            changed_count += 1

    return changed_count
