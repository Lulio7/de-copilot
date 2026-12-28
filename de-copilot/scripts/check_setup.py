"""Check the connection to PostgreSQL and the OpenAI API."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import psycopg  # noqa: E402
from openai import OpenAI  # noqa: E402

from copilot.config import DATABASE_URL, OPENAI_MODEL  # noqa: E402

with psycopg.connect(DATABASE_URL) as conn:
    total = conn.execute("SELECT count(*) FROM sales.orders").fetchone()[0]
    print(f"PostgreSQL OK: {total} orders")

response = OpenAI().responses.create(model=OPENAI_MODEL, input="Reply only with: OK")
print(f"OpenAI OK ({OPENAI_MODEL}): {response.output_text}")
