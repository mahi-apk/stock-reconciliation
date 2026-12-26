# Inventory Accuracy & Stock Reconciliation Engine

A three-source stock reconciliation engine over 1.07M real UK retail transactions.
It builds a system stock ledger, generates physical counts with a realistic defect
model, matches the two, classifies every discrepancy by root cause, and runs
config-driven data quality checks — surfaced in a Power BI dashboard.

## What it does
- **Ingestion (Python):** loads Online Retail II, cleans mixed-type columns, and
  writes a provenance log (SHA-256 hash, row count, timestamp) to prove the source
  is unchanged run to run.
- **Stock ledger (SQL/DuckDB):** rolls movements into system stock per product.
- **Count generator (Python):** creates cycle counts with seeded, tagged defects —
  phantom inventory, unit-of-measure errors, digit transpositions.
- **Matching engine (SQL/Python):** joins system vs counts, classifies each
  discrepancy, and measures detection against the seeded truth:
  **99% of UoM errors, 88% of phantom inventory, 88% of transpositions.**
- **Data quality (YAML + SQL):** config-driven rules with severity and named owners,
  producing row-level evidence.
- **Dashboard (Power BI):** record accuracy %, discrepancies by cause, issues by owner.

## Tools
Python (pandas), SQL, DuckDB, YAML, Power BI.

## Data
[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) —
real UK retailer transactions, 2009–2011. The cycle-count and defect layers are
generated from documented failure patterns; the matching logic is identical either way.

## Run order
1. `python ingest/load.py` — load + provenance
2. `python models/build_ledger.py` — build the stock ledger
3. `python generate/make_counts.py` — generate counts with defects
4. `python engine/match.py` — match + classify + recall
5. `python engine/run_rules.py` — data quality checks
6. `python reports/export.py` — export CSVs for Power BI

## Status
Core engine, data quality, and dashboard complete. Next: dbt model layer,
goods-receipt source, and warehouse portability.