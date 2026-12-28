# Agent instructions — SQL2STM

Read INTENT.md and PROGRESS.md before changing the app. Keep the user's approved Excel format (three uppercase metadata labels, exactly eight uppercase column headers, one row per projection, original order). Aggregation is in scope; do not remove it or add fact/transaction tables to the Customer sample merely to test it.

## Rules
- Use synthetic SQL and fixtures only. Never execute SQL or connect to a database.
- No keys, credentials, real customer/company information, .env contents or SQL logs in commits. Use .env.example with empty key/model.
- Do not confuse CTE/derived aliases with physical sources. Preserve column qualification, transformation semantics, GROUP BY and HAVING; separate JOIN CONDITION from expressions. Resolve ambiguous references only with evidence, otherwise flag review.
- Gold results are evaluation-only; never expose expected answers to the mapping or review system prompt.
- Never claim that an offline or mock evaluation is real model execution. Show parser agreement separately from golden-fixture accuracy; report failed checks and limitations.
- For real provider calls, obtain explicit synthetic-query consent, use environment credentials and a configurable endpoint; no arbitrary browser/request endpoint input.
- Do not change golden results to fit model output; changes to expected results must be justified and logged.
- Verify current official documentation before changing dependencies. Pin approved dependencies and keep README and PROGRESS updated.

## Commands
Start: python run.py (bootstrap); local URL http://127.0.0.1:8765/.
Tests with project interpreter: python -m unittest discover -s tests -v
Offline metrics: python -m evaluation.run --out evaluation/offline-results.json
Cloud metrics (configured .env; synthetic queries only): python -m evaluation.run --mode ai --out evaluation/ai-results.json
Check JS: node --check app/static/app.js
Before publishing: confirm existing test evidence and label offline fixture scores, mock tests, and live model metrics separately; do not invent an accuracy percentage or time saving. Inspect tracked files, including fixture workbooks and demo, for credentials and real data; ensure .env and generated caches are excluded. Verify README links and the archive. Do not publish without access to a user-approved public GitHub destination. Never enable a public deployment that exposes local credentials or treats the prototype as production-ready.
