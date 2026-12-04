
import os
import json
import requests

from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)


def generate_answer(question, sql, results):

    prompt = f"""
You are a data analyst.

Answer the user's question using only the
database query results provided below.

USER QUESTION:
{question}

EXECUTED SQL:
{sql}

DATABASE RESULTS:
{json.dumps(results, default=str, indent=2)}

RULES:
1. Explain the result in simple English.
2. Do not invent any numbers.
3. If no records are returned, say no matching records were found.
4. Mention relevant units.
5. Keep the answer concise.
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
                "temperature": 0.2
            }
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()["message"]["content"]
