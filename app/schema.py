from langchain_community.utilities import SQLDatabase
from app.database import engine

db = SQLDatabase(engine)

def get_schema():

    schema = db.get_table_info()

    return schema


if __name__ == "__main__":
    print(get_schema())