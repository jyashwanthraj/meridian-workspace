# BackfillSim — Data Engineering Workspace

A zero-dependency, pure-Python **partition-aware backfill blast-radius, skew, and optimal replay-cost simulator** built on the medallion architecture (`bronze` → `silver` → `gold`).

## What it solves
Most backfill tools either execute blindly or only count raw partition numbers. **BackfillSim** models:
- **Transitive DAG propagation** with `lookback_days` expansion (e.g., rolling windows downstream)
- **Skew & hot-partition diagnostics** (Gini coefficient, p95/p50 ratio, hot-partition tagging)
- **Memory/OOM risk & SLA breach detection** using actual scheduled table finish times
- **Cost estimation** (shuffle multiplier, retry probability, spot discount)
- **Balanced wave scheduling** (`depth_wave_balanced_lpt`) comparing naive sequential replay vs. bounded parallel waves under `max_wave_gb`
- **Idempotent SQLite audit ledger** tracking simulation runs across policy configurations

## Quick Start

```bash
# 1. Generate realistic skewed medallion DAG + 30-day partition catalog
python3 -m src generate

# 2. Simulate a backfill window with guardrails & optimal wave plan
python3 -m src simulate --table raw_orders --start 2026-12-01 --end 2026-12-26 --workers 4 --max-wave-gb 35

# 3. View recorded simulation runs from the SQLite audit ledger
python3 -m src audit

# 4. Launch the interactive local web UI (http://127.0.0.1:8080)
python3 -m src serve --port 8080

# 5. Run full test suite (unit, integration, data quality, UI API)
python3 -m unittest discover -s tests -v
```

## Directory Layout

| Path | Purpose |
| --- | --- |
| `src/ingestion/catalog.py` | Sample skewed DAG generator + JSON/CSV catalog loader |
| `src/transformation/graph.py` | Topological sort (Kahn's), cycle detection, downstream closure |
| `src/transformation/simulator.py` | Blast-radius propagation, skew Gini, cost/SLA/OOM & gate decision |
| `src/transformation/optimizer.py` | Naive sequential vs. balanced LPT wave scheduler |
| `src/quality/validators.py` | DAG contract & partition metadata quality checks |
| `src/loading/reporter.py` | JSON/Markdown report writers & idempotent SQLite audit ledger |
| `src/__main__.py` | CLI entry point (`generate`, `simulate`, `audit`) |
| `tests/` | `unit/`, `integration/`, and `data_quality/` tests |
| `data/samples/` | Generated `pipeline_dag.json` & `partition_stats.csv` |
| `data/gold/` | Generated reports & `backfill_audit.db` |
