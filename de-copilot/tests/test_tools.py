import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from copilot.tools import check_is_single_read, get_schema, run_query  # noqa: E402


class FakeConnection:
    """Stands in for the database, so the test runs without Docker."""

    def __init__(self, rows):
        self.rows = rows

    def execute(self, query):
        return self

    def fetchall(self):
        return self.rows


def test_get_schema_groups_columns_by_table():
    rows = [
        ("sales", "orders", "sale_id", "integer", None, "Sales"),
        ("sales", "orders", "order_code", "text", "Business code", "Sales"),
        ("sales", "products", "product_id", "integer", None, None),
    ]
    schema = get_schema(FakeConnection(rows))
    assert list(schema) == ["sales.orders", "sales.products"]
    assert [c["name"] for c in schema["sales.orders"]["columns"]] == ["sale_id", "order_code"]
    assert schema["sales.orders"]["description"] == "Sales"


@pytest.mark.parametrize("sql", [
    "DELETE FROM sales.orders",
    "DROP TABLE sales.orders",
    "SELECT 1; DELETE FROM sales.orders",
    "WITH d AS (DELETE FROM sales.orders RETURNING *) SELECT * FROM d",
    "",
])
def test_unsafe_sql_is_rejected(sql):
    assert check_is_single_read(sql) is not None


@pytest.mark.parametrize("sql", [
    "SELECT order_code FROM sales.orders;",
    "-- comment\nWITH x AS (SELECT 1) SELECT * FROM x",
    "SELECT order_code, FROM sales.orders",
])
def test_queries_reach_the_database(sql):
    assert check_is_single_read(sql) is None


class FakeQueryConnection(FakeConnection):
    description = [SimpleNamespace(name="order_code")]

    def transaction(self):
        return nullcontext()

    def execute(self, query, prepare=None):
        return self


def test_run_query_limits_the_rows():
    conn = FakeQueryConnection([("A",), ("B",), ("C",)])
    result = run_query(conn, "SELECT order_code FROM sales.orders", max_rows=2)
    assert result["rows"] == [["A"], ["B"]]
    assert result["truncated"] is True


def test_run_query_rejects_writes():
    result = run_query(FakeQueryConnection([]), "DELETE FROM sales.orders")
    assert result["valid"] is False