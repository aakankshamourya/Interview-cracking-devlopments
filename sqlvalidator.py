
import sqlglot
from sqlglot import exp


def validate_sql(query):

    try:

        statements = sqlglot.parse(
            query,
            read="postgres"
        )

        # Only one SQL statement allowed
        if len(statements) != 1:
            raise ValueError("Multiple SQL statements are not allowed")

        parsed = statements[0]

        # Only SELECT or UNION queries allowed
        if not isinstance(parsed, (exp.Select, exp.Union)):
            raise ValueError("Only SELECT queries are allowed")

        # Check referenced tables
        tables = {
            table.name.lower()
            for table in parsed.find_all(exp.Table)
        }

        if not tables:
            raise ValueError("Query must reference the database table")

        if tables != {"diabetes_staging"}:
            raise ValueError("Unauthorized table access")

        # Block SELECT INTO
        if parsed.find(exp.Into):
            raise ValueError("SELECT INTO is not allowed")

        return True

    except Exception as error:
        raise ValueError(f"SQL validation failed: {error}")
