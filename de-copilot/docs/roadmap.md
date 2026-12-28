# Roadmap

Rule: one stage = one branch = one PR, with tests and a README note on what you decided and why.
Do not move on until the exit criterion is met.

## 1. Foundation (included in this repo)
- Start the database, run the tests and scripts/check_setup.py, push to GitHub.
- Exercise: write your own quality checks and compare them with sql/quality_checks.sql.
- Exit: check_setup shows both OKs and CI is green.

## 2. ETL pipeline
- pipelines/load_daily_sales.py: daily CSV -> staging -> validation -> sales.orders.
- Upsert by order_code, rejects table, real run logging in etl.pipeline_runs.
- Duplicate orders must be resolved first so a unique index on order_code can be created.
- The pipeline uses its own user with write access; the Copilot stays on copilot_ro.
- Generate CSVs that trigger each error in docs/pipelines.md.
- Exit: running the same day twice does not duplicate rows.

## 3. LLM chat
- src/copilot/chat.py: CLI, system prompt, history, structured output (Pydantic), errors and retries, token counting.
- Run the questions in evals/golden_questions.yaml by hand and record hits (baseline).
- Exit: you have a starting score.

## 4. Tools (skills)
- get_schema, run_query, run_quality_checks, get_pipeline_runs. First as tested functions, without an LLM.
- run_query: single statement, read-only, row limit, timeout. Validate with a parser (sqlglot), not regex.
- The model writes the SQL; the tool only validates and runs it.
- Hand-written tool calling loop.
- evals/run.py: compare results against the reference SQL.
- Exit: tests prove DELETE, DROP and multiple statements are rejected.

## 5. RAG
- Index docs/ in pgvector (CREATE EXTENSION vector), chunk by headings, text-embedding-3-small.
- The indexer writes with a separate user; the Copilot only reads.
- Measure retrieval (is the right chunk in the top 3?) with 10-15 questions of your own.
- Exit: answers cite the document used.

## 6. Agent with LangGraph
- Move the manual loop to a graph: state, routing, capped retries.
- Exit: it diagnoses a failure combining run history, docs and SQL, and the eval score does not drop.

## 7. Security, evaluation and observability
- Mask emails, test prompt injection inside error_message and documents.
- Human-in-the-loop before any risky action.
- Langfuse for traces, cost and latency; Ragas for RAG. Grow to 30+ questions.
- Exit: before/after metrics table in the README.

## 8. Interface and deployment
- FastAPI first, Streamlit as an API client, Docker, deploy.
- The public demo needs usage and spending limits: your API key must never be exposed.
- Exit: demo link, architecture diagram and short video in the README.
