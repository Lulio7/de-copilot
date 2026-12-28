import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_data import build, to_sql  # noqa: E402


def test_data_is_reproducible():
    assert to_sql(build()) == to_sql(build())


def test_intentional_errors():
    data = build()
    orders = data["sales.orders"]
    assert sum(o[4] < 0 for o in orders) == 6
    assert sum(o[3] == 999 for o in orders) == 4
    assert len(orders) - len({o[1] for o in orders}) == 12
    assert sum(c[2] is None for c in data["sales.customers"]) == 10
