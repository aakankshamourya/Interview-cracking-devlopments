
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.types import Text

# 1. Read CSV
csv_path = r"C:\Users\aakan\OneDrive\Desktop\RAG on csv data\data\export(1).csv"

df = pd.read_csv(
    csv_path,
    dtype=str,
    keep_default_na=False
)

print("CSV shape:", df.shape)
print("CSV columns:", df.columns.tolist())

# 2. Rename columns for PostgreSQL
df.columns = [
    "year",
    "topic",
    "indicator",
    "unit",
    "estimate",
    "se_estimate",
    "lower_limit",
    "upper_limit",
    "estimate_footnote",
    "data_source",
    "population",
    "age",
    "race",
    "sex",
    "education",
    "type_of_diabetes",
    "geographic_classification",
    "other_stratification"
]

# 3. PostgreSQL connection
url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password="mourya++11@@AA",
    host="localhost",
    port=5432,
    database="healthcare_db"
)

engine = create_engine(url)

# 4. Upload CSV into PostgreSQL
df.to_sql(
    name="diabetes_staging",
    con=engine,
    schema="public",
    if_exists="replace",
    index=False,
    chunksize=1000,
    dtype={column: Text() for column in df.columns}
)

# 5. Verify upload
with engine.connect() as connection:
    result = connection.execute(
        text("SELECT COUNT(*) FROM public.diabetes_staging")
    )
    count = result.scalar()

print("Successfully uploaded!")
print("Total records in PostgreSQL:", count)

engine.dispose()
print("databse craeted")