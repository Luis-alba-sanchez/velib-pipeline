import pytest

from velib.load import apply_schema

pytestmark = pytest.mark.integration


def _tables(conn) -> set[str]:
    rows = conn.execute(
        "SELECT table_schema || '.' || table_name FROM information_schema.tables"
        " WHERE table_schema IN ('raw', 'core')"
    ).fetchall()
    return {row[0] for row in rows}


def test_apply_schema_creates_raw_and_core_tables(pg_conn):
    apply_schema(pg_conn)

    assert _tables(pg_conn) == {"raw.api_payload", "core.station_status", "core.station"}


def test_apply_schema_can_run_twice(pg_conn):
    apply_schema(pg_conn)
    apply_schema(pg_conn)
