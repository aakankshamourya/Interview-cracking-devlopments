from sqlalchemy import text
from app.database import engine

def execute_sql(query):

    with engine.connect() as conn:

        # Prevent database modifications
        conn.exec_driver_sql("PRAGMA query_only = ON")

        result = conn.execute(text(query))

        rows = result.fetchall()

        return [
            dict(row._mapping)
            for row in rows
        ]