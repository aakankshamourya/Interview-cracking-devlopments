
import os
import requests

from dotenv import load_dotenv
from Database import get_schema, TABLE

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)


def generate_sql(user_question):

    schema = get_schema()

    prompt = f"""
You are an expert PostgreSQL SQL developer.

Your task is to convert the user's question into
a valid PostgreSQL SELECT query.

DATABASE TABLE:
{TABLE}

TABLE SCHEMA:
{schema}

IMPORTANT RULES:

1. Use only the table {TABLE}.
2. Generate PostgreSQL syntax.
3. Return only SQL, without explanations.
4. Generate only SELECT queries.
5. Never generate INSERT, UPDATE, DELETE or DROP.
6. Do not invent columns.
7. The estimate column contains text values.
8. To calculate numeric estimates, use:

   NULLIF(
       REPLACE(estimate, ',', ''),
       ''
   )::NUMERIC

9. To convert year to integer, use:

   NULLIF(year, '')::INTEGER

10. The available units include:
    Percentage
    Number
    Rate per 1,000
    Number in 1,000s

11. Never average different units together.
12. If the user asks for percentage, filter
    unit = 'Percentage'.

USER QUESTION:
{user_question}

SQL QUERY:
"""

    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0
            }
        },
        timeout=180
    )

    response.raise_for_status()

    sql = response.json()["message"]["content"]

    sql = sql.strip()

    if sql.startswith("```"):
        sql = sql.replace("```sql", "")
        sql = sql.replace("```", "")

    return sql.strip()
