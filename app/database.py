from sqlalchemy import create_engine, text
from pathlib import Path

# Create data directory
Path("data").mkdir(exist_ok=True)

# Create database engine
engine = create_engine(
    "sqlite:///data/sales.db",
    echo=True
)


def create_database():

    with engine.begin() as conn:

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT,
            city TEXT
        )
        """))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT,
            price REAL
        )
        """))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            order_date TEXT
        )
        """))


if __name__ == "__main__":
    create_database()
    print("Database created successfully!")