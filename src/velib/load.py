def apply_schema(conn):
    """Apply the schema to the database."""
    with open("src/velib/sql/schema.sql") as f:
        conn.execute(f.read())
