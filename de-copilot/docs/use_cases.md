# Use cases

| # | The user asks | The Copilot does | Done well if |
|---|---|---|---|
| 1 | "What columns does orders have?" | Reads the catalog | It invents no tables or columns |
| 2 | "Top 5 products sold" | Generates and runs SQL | The result matches the reference SQL |
| 3 | "Check the quality of customers" | Proposes and runs checks | It finds the seeded errors |
| 4 | "Why did the load fail?" | Reads pipeline_runs and the docs | It gives a likely cause, evidence and next step |

Out of scope: modifying data, changing schemas and re-running pipelines.
