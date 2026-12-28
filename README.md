# SQL2STM — Intelligent Source-to-Target Mapping Generator

**SQL2STM | Intelligent Workflow** — AI-Powered Engineer project.

A local prototype published in a public repository for data warehouse analysts, data engineers and solution architects. Analyze Oracle SELECT SQL, trace physical source columns, document transformations and relevant joins, and download a standardized STM Excel. The aim is to reduce manual documentation effort while preserving analyst review; it is not a SQL executor or a substitute for validation against source-system metadata.

## Quick start

Python 3.11+ (tested with Python 3.12). On Windows, macOS or Linux, open a terminal in the project directory and run:

```bash
python run.py
```

On Windows, if the `python` command is not recognized and the Python Launcher is installed, use `py run.py` instead (with an appropriate installed Python version).

The bootstrap creates a local virtual environment, installs pinned dependencies if needed, and starts the application at **http://127.0.0.1:8765/**. Offline SQL analysis runs without an API key. Stop with Ctrl+C. If dependencies are already installed, use `python run.py --no-install`.

## Real AI agents

Copy `.env.example` to a local `.env` file, fill in `LLM_API_KEY` and `LLM_MODEL` for a provider/model that supports an OpenAI-compatible Chat Completions API and JSON-object output; adjust `LLM_BASE_URL` if required. Restart the app. Select AI mode and confirm the synthetic-query consent. The mapping and independent review calls use the SQL and structured parser facts, not the golden fixtures. A deterministic gate checks all eight fields against the parser draft; if a reviewed row differs, the safe draft is restored and discrepancies are reported. An API failure is shown explicitly; the app never pretends an offline run used an LLM.

The header displays **AI Agent yapılandırıldı** when the required key and model settings are present; this is a configuration indicator, not a successful live API connectivity check.

Never put your key in Git, screenshots, chat, or exported files. SQL in AI mode is sent to the configured endpoint. Use only synthetic SQL with this prototype. No SQL is executed, and no database connection is needed. This server binds to loopback and is designed for a local demo, not public production deployment.

## Workflow

1. Paste SELECT SQL or load a .sql file. Use the single Örnek SQL button for a synthetic customer/account summary that combines direct mapping, joins, CTE and aggregation.
2. Enter the target as SCHEMA.TABLE and select load method (not inferred).
3. Generate STM and inspect source columns, transformation rules, join paths, filters, warnings, and stage durations in seconds. Parser and agent findings are presented in Turkish in the main warning area; the detailed WHERE / GROUP BY / HAVING and agent review panels are not displayed. The SQL, mapping rules, and internal evaluation evidence are retained.
4. Download the XLSX. It contains the three metadata fields, the exact submitted query, and the eight uppercase columns in the approved order.

**Aggregation is supported.** Includes SUM, COUNT(*), COUNT(DISTINCT...), AVG, MIN, MAX, GROUP BY, HAVING, CASE-inside-aggregation, and aggregate projections through simple CTEs. For COUNT(*)/COUNT(constant), sources are row sets marked with *, not fabricated physical columns. Grouping and HAVING are also included in transformation context. The UI has one combined sample. The original CUSTOMER and independent FACT fixtures remain separate for evaluation; the approved CUSTOMER mapping is unchanged.

The information (i) buttons next to the execution mode and each pipeline stage explain their actual responsibilities and offline/AI availability. Hover, keyboard focus or tap to view; Escape or an outside click dismisses the tooltip.

## Architecture

- `app/analyzer.py`: SQLGlot Oracle AST, scope traversal, CTE resolution, physical source and join evidence. No executor.
- `app/agents.py`: separate system prompts, mapping/review LLM calls using structured JSON; deterministic agreement gate, warnings and trace.
- `app/exporter.py`: literal-text Excel exporter, no formula injection, approved metadata and headers.
- `app/server.py` / `app/static/`: local HTTP API and responsive web interface.
- `evaluation/run.py`: independent expected-results checking. Customer gold is derived from the approved STM file, Fact gold is manually specified. No gold reference data is sent to the model.
- `tests/test_mapgen.py`: unit/integration and negative cases, including a **mock** LLM validation gate test.

## Course topics

| Area | Topic | Implementation |
|---|---|---|
| Context | System prompt | Separate Mapping and Review agent prompts; SQL treated as data |
| Context | Context engineering | Structured parser evidence: SELECT order, scopes, joins, transformation context and warnings |
| Action | Tools | Oracle SQL analyzer and XLSX exporter |
| Action | Agents | Real configurable LLM calls with mapping and review roles |
| Control | Evaluation harness (in depth) | Frozen CUSTOMER gold, separately authored FACT gold, structured source and join checks, expression/CTE invariants, format checks and negative tests |
| Control | Observability | Stage duration, status, token usage where provided, discrepancies, before/review/final parser agreement; no API key or SQL logs |

## Evaluation

From the project directory after setup:
- Windows: `.venv\Scripts\python -m unittest discover -s tests -v`
- macOS/Linux: `.venv/bin/python -m unittest discover -s tests -v`
- Offline evaluation: run the corresponding Python interpreter with `-m evaluation.run --out evaluation/offline-results.json`.
- True cloud evaluation: configure .env and run `-m evaluation.run --mode ai --out evaluation/ai-results.json`. This sends only the two included synthetic queries to the provider.

Measured **offline** result (see [offline-results.json](evaluation/offline-results.json)): 31/31 CUSTOMER + 10/10 FACT target columns, source sets, normalized joins and transformation checks passed; both workbook format checks passed. Fact transformation checks validate the listed required tokens/clauses, not complete semantic equivalence. Customer comparisons use AST normalization (unqualification plus separate physical-source checks) and CTE invariants. 18 automated tests passed, including simulated agent discrepancies and Turkish error localization. These scores are fixture-specific; they are not a measured LLM score or live-database correctness guarantee.

## Validation results

| Evidence | Result | Scope |
|---|---|---|
| Automated unit and integration tests | 18 passed | Previously recorded test run; includes negative and mock-agent cases |
| Offline CUSTOMER fixture | 31/31 per checked category | Target, physical sources, normalized joins and transformation checks |
| Offline FACT fixture | 10/10 per checked category | Target, physical sources, normalized joins and required transformation tokens/clauses |
| Workbook format | 2/2 fixtures passed | Three metadata fields, eight headers, expected row count |
| Actual AI run (user recording) | 31 target columns; 7 physical source tables; 0 reported warnings | Synthetic EDW.CUSTOMER |
| Independent cloud golden-fixture evaluation | Not run in the development environment | Harness is available; optional for reproducing and extending the evidence |

Actual AI execution durations, from the recorded UI:

| Stage / metric | Time (seconds) |
|---|---:|
| SQL Analyzer | 0.035 |
| Mapping Agent | 54.347 |
| Review Agent | 116.810 |
| Total application-reported elapsed time | 171.233 |

These are single-run, application-reported measurements, not general LLM accuracy or a latency guarantee. The approved success criteria in INTENT.md remain unchanged.

## Demo

See [demo/SQL2STM_Demo.mp4](demo/SQL2STM_Demo.mp4). The 75-second Full HD demo is edited from the user-provided recording of an actual LLM run for the synthetic EDW.CUSTOMER query. It shows SQL entry, load method, AI mode and consent, STM generation, stage durations, mapping results, and the exported workbook. The actual run reported 31 target columns, 7 physical source tables, 0 application warnings and 171.233 seconds elapsed (Mapping Agent 54.347 s, Review Agent 116.810 s). Waiting footage has been edited for the short demo; the true measured duration remains visible. Animated Turkish introduction and closing with the exact application logo, highlighted actions, professional Turkish captions and a continuous newly generated instrumental soundtrack are included. No offline execution is demonstrated. This is evidence of one successful user-recorded run, not an independent golden-fixture evaluation. The presentation, visual editing, animation, captions and soundtrack were made by AI; the underlying live-LLM screen capture was supplied by the project owner. Do not record or share API keys.

## Known limitations / remaining delivery steps

- Oracle SELECT subset, no SQL execution or DDL/DML. No full dialect coverage or arbitrary SQL compiler. UNION/set operators, standalone SELECT *, missing computed aliases, and duplicate target names are explicitly rejected.
- Physical column existence/type and ambiguous unqualified references cannot be reliably verified without a schema/catalog. Ambiguity is flagged; unresolved values must be reviewed. Complex Oracle constructs, quoted identifiers, legacy outer joins, correlated joins and nested/recursive cases outside the tested subset require analyst review.
- Excel displays a finite row height; very long SQL/rules are stored intact within Excel's cell length limit, and may require opening the cell to see all text.
- The reported live LLM metrics represent the recorded execution. Independent cloud golden-fixture scoring is available through the evaluation harness and is separate from these metrics. No credentials are included. HTTP/API and JS syntax checks, plus Chromium UI smoke tests for the combined example and an Excel download passed. The included demo shows an actual successful LLM invocation recorded by the user, with the application-reported metrics and Excel output; these metrics are not independent accuracy scores. The project is published at [hakanoznamxxx/SQL2STM](https://github.com/hakanoznamxxx/SQL2STM). The public repository provides the application, source code, documentation, evaluation fixtures and demo; it is not a hosted application.
- Production hardening (auth, concurrency, data governance, tenant isolation, provider retention policy, external deployment) is outside this local prototype.

## Technical references

- SQLGlot API: https://sqlglot.com/sqlglot.html
- SQLGlot scope and lineage: https://sqlglot.com/sqlglot/lineage.html
- Oracle generator: https://sqlglot.com/sqlglot/generators/oracle.html
- OpenAI Chat API: https://platform.openai.com/docs/api-reference/chat/create
- openpyxl: https://openpyxl.readthedocs.io/en/stable/tutorial.html
- Python HTTP server (local prototype only): https://docs.python.org/3/library/http.server.html
