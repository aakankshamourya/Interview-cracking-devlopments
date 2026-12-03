from langchain_core.prompts import PromptTemplate

sql_prompt = PromptTemplate.from_template("""
You are an expert SQL developer.

Your task is to convert natural language
questions into SQL queries.

Database dialect: SQLite

Database schema:
{schema}

User question:
{question}

Rules:
1. Use only tables and columns in the schema.
2. Generate only SELECT queries.
3. Never generate INSERT, UPDATE or DELETE.
4. Use correct JOIN conditions.
5. Return only SQL without explanations.
6. Add LIMIT 100 when appropriate.

SQL Query:
""")