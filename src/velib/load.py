from psycopg.types.json import Jsonb


def apply_schema(conn):
    """Apply the schema to the database."""
    with open("src/velib/sql/schema.sql") as f:
        conn.execute(f.read())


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
