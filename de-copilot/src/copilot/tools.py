"""Tools the Copilot can use. They only read from the database."""
import re

import psycopg
import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

SCHEMA_QUERY = """
SELECT n.nspname, c.relname, a.attname, format_type(a.atttypid, a.atttypmod),
       col_description(c.oid, a.attnum), obj_description(c.oid, 'pg_class')
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_attribute a ON a.attrelid = c.oid
WHERE n.nspname IN ('sales', 'etl')
  AND c.relkind = 'r'
  AND a.attnum > 0
  AND NOT a.attisdropped
ORDER BY n.nspname, c.relname, a.attnum
"""


def get_schema(conn):
    """Return {"schema.table": {"description": ..., "columns": [...]}}."""
    tables = {}
    for schema, table, column, data_type, column_note, table_note in conn.execute(SCHEMA_QUERY).fetchall():
        entry = tables.setdefault(f"{schema}.{table}", {"description": table_note, "columns": []})
        entry["columns"].append({"name": column, "type": data_type, "description": column_note})
    return tables


def check_is_single_read(sql):
    """Return why the SQL is not allowed, or None if it can be sent to the database."""
    without_comments = re.sub(r"--[^\n]*|/\*.*?\*/", " ", sql, flags=re.DOTALL)
    words = without_comments.split()
    if not words or words[0].upper() not in {"SELECT", "WITH"}:
        return "Only queries that start with SELECT or WITH are allowed."
    try:
        statements = [s for s in sqlglot.parse(sql, read="postgres") if s and not isinstance(s, exp.Semicolon)]
    except SqlglotError:
        return None  # probably a syntax error: PostgreSQL will explain it
    if len(statements) != 1:
        return "Only one statement is allowed."
    if statements[0].find(exp.Insert, exp.Update, exp.Delete, exp.Merge):
        return "The query cannot modify data."
    return None


def validate_sql(conn, sql):
    """Check syntax and names with EXPLAIN, which plans the query without running it."""
    problem = check_is_single_read(sql)
    if problem:
        return {"valid": False, "error": problem}
    prefix = "EXPLAIN "
    try:
        with conn.transaction():
            # prepare=True makes PostgreSQL itself refuse multiple statements.
            conn.execute(prefix + sql, prepare=True)
    except psycopg.DatabaseError as error:
        result = {"valid": False, "error": error.diag.message_primary}
        if error.diag.statement_position:
            position = int(error.diag.statement_position) - 1 - len(prefix)
            result["line"] = sql[:position].count("\n") + 1
        if error.diag.message_hint:
            result["hint"] = error.diag.message_hint
        return result
    return {"valid": True}


def run_query(conn, sql, max_rows=50):
    """Validate the query, run it and return at most max_rows rows."""
    check = validate_sql(conn, sql)
    if not check["valid"]:
        return check
    try:
        with conn.transaction():
            # A cursor lets us fetch only the rows we need, even if the table is huge.
            conn.execute("DECLARE copilot_cursor CURSOR FOR " + sql, prepare=True)
            result = conn.execute(f"FETCH {int(max_rows) + 1} FROM copilot_cursor", prepare=False)
            columns = [column.name for column in result.description]
            rows = result.fetchall()
    except psycopg.DatabaseError as error:
        return {"valid": False, "error": error.diag.message_primary}
    return {
        "valid": True,
        "columns": columns,
        "rows": [list(row) for row in rows[:max_rows]],
        "truncated": len(rows) > max_rows,
    }


if __name__ == "__main__":
    import json
    import sys

    from config import DATABASE_URL

    with psycopg.connect(DATABASE_URL) as connection:
        if len(sys.argv) == 3 and sys.argv[1] == "validate":
            result = validate_sql(connection, sys.argv[2])
        elif len(sys.argv) == 3 and sys.argv[1] == "run":
            result = run_query(connection, sys.argv[2])
        else:
            result = get_schema(connection)
        print(json.dumps(result, indent=2, default=str))  # default=str handles dates and decimals