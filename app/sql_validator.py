import sqlglot
from sqlglot import exp

def validate_sql(query):

    try:
        statements = sqlglot.parse(
            query,
            read="sqlite"
        )

        if len(statements) != 1:
            raise ValueError("Only one SQL statement allowed")

        parsed = statements[0]

        if not isinstance(parsed, exp.Select):
            raise ValueError("Only SELECT queries allowed")

        # Add maximum result limit
        if parsed.args.get("limit") is None:
            parsed = parsed.limit(100)

        return parsed.sql(dialect="sqlite")

    except Exception as e:
        raise ValueError(f"Invalid SQL: {e}")