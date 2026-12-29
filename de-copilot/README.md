# Data Engineering AI Copilot

An assistant to explore a database, generate SQL, check data quality and diagnose pipeline failures.

Status: stage 2 of 8 (see [docs/roadmap.md](docs/roadmap.md)).

## Setup
Requirements: Docker, Python 3.11+, Git and an OpenAI API key.

```bash
docker compose up -d --wait
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # fill in OPENAI_API_KEY
pytest
python scripts/check_setup.py
docker compose exec -T db psql -U admin -d retail < sql/quality_checks.sql
```
In PowerShell, the last command is:
`Get-Content sql/quality_checks.sql | docker compose exec -T db psql -U admin -d retail`

To rebuild the database from scratch (deletes the data): `docker compose down -v`.

## ETL pipeline
`load_daily_sales` loads a daily CSV into `sales.orders`.

```bash
python pipelines/load_daily_sales.py data/samples/sales_2026-12-25.csv
```

- Raw data is staged as text, then validated.
- Bad rows go to `etl.rejected_rows` with a reason.
- Upsert by `order_code`: reloading a file does not duplicate rows.
- Every run is logged in `etl.pipeline_runs`.

Design: [docs/etl_design.md](docs/etl_design.md).

## Data
Synthetic and reproducible (`scripts/generate_data.py`), with quality errors seeded on purpose.

## First commit
```bash
git init -b main
git add .
git commit -m "Stage 1: environment, sample data and use cases"
git remote add origin <URL of your empty GitHub repo>
git push -u origin main
```
