import psycopg
import pytest
from testcontainers.community.postgres import PostgresContainer

from velib.load import apply_schema


@pytest.fixture
def db(pg_conn):
    apply_schema(pg_conn)
    return pg_conn


@pytest.fixture(scope="session")
def pg_url():
    with PostgresContainer("postgres:16", driver=None) as pg:
        yield pg.get_connection_url()


@pytest.fixture
def pg_conn(pg_url):
    with psycopg.connect(pg_url) as conn:
        yield conn
        conn.rollback()
