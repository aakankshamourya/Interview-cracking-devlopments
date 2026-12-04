import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import URL
load_dotenv()
url=URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)
engine = create_engine(url, pool_pre_ping=True)

TABLE = os.getenv("DB_TABLE", "diabetes_staging")


def get_schema():

    inspector = inspect(engine)

    columns = inspector.get_columns(
        TABLE,
        schema="public"
    )

    schema = []

    for column in columns:
        schema.append(
            f"{column['name']} : {column['type']}"
        )

    return "\n".join(schema)


def execute_sql(query):

    with engine.connect() as connection:

        result = connection.execute(text(query))

        rows = result.fetchmany(100)

        columns = result.keys()

        return [
            dict(zip(columns, row))
            for row in rows
        ]