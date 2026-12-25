"""DAG loading, generation, and partition catalog ingestion."""

from __future__ import annotations

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

from src.utils.models import PartitionStat, TableSpec


def generate_sample_catalog(
    output_dir: Path,
    *,
    num_days: int = 30,
    start_date: str = "2026-12-01",  
    seed: int = 42,
) -> tuple[Path, Path]:
    """Generate a realistic, skewed medallion DAG spec and partition stats catalog."""
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    tables = [
        {
            "name": "raw_orders",
            "layer": "bronze",
            "owner": "commerce-ing",
            "upstream": [],
            "shuffle_multiplier": 1.0,
            "compute_rate_per_gb": 0.04,
            "memory_gb_per_input_gb": 1.2,
            "sla_minutes": None,
            "lookback_days": 0,
            "criticality": 2,
        },
        {
            "name": "raw_payments",
            "layer": "bronze",
            "owner": "payments-ing",
            "upstream": [],
            "shuffle_multiplier": 1.0,
            "compute_rate_per_gb": 0.04,
            "memory_gb_per_input_gb": 1.2,
            "sla_minutes": None,
            "lookback_days": 0,
            "criticality": 3,
        },
        {
            "name": "raw_clickstream",
            "layer": "bronze",
            "owner": "growth-ing",
            "upstream": [],
            "shuffle_multiplier": 1.0,
            "compute_rate_per_gb": 0.03,
            "memory_gb_per_input_gb": 1.5,
            "sla_minutes": None,
            "lookback_days": 0,
            "criticality": 1,
        },
        {
            "name": "stg_orders",
            "layer": "silver",
            "owner": "analytics-eng",
            "upstream": ["raw_orders"],
            "shuffle_multiplier": 1.35,
            "compute_rate_per_gb": 0.08,
            "memory_gb_per_input_gb": 2.2,
            "sla_minutes": 45.0,
            "lookback_days": 0,
            "criticality": 2,
        },
        {
            "name": "stg_order_payments",
            "layer": "silver",
            "owner": "analytics-eng",
            "upstream": ["stg_orders", "raw_payments"],
            "shuffle_multiplier": 1.85,
            "compute_rate_per_gb": 0.11,
            "memory_gb_per_input_gb": 3.0,
            "sla_minutes": 30.0,
            "lookback_days": 1,
            "criticality": 3,
        },
        {
            "name": "stg_sessions",
            "layer": "silver",
            "owner": "growth-eng",
            "upstream": ["raw_clickstream"],
            "shuffle_multiplier": 1.6,
            "compute_rate_per_gb": 0.09,
            "memory_gb_per_input_gb": 2.8,
            "sla_minutes": 60.0,
            "lookback_days": 0,
            "criticality": 1,
        },
        {
            "name": "mart_daily_revenue",
            "layer": "gold",
            "owner": "finance-bi",
            "upstream": ["stg_order_payments"],
            "shuffle_multiplier": 1.4,
            "compute_rate_per_gb": 0.12,
            "memory_gb_per_input_gb": 2.5,
            "sla_minutes": 20.0,
            "lookback_days": 0,
            "criticality": 3,
        },
        {
            "name": "mart_attribution",
            "layer": "gold",
            "owner": "growth-bi",
            "upstream": ["stg_order_payments", "stg_sessions"],
            "shuffle_multiplier": 2.1,
            "compute_rate_per_gb": 0.14,
            "memory_gb_per_input_gb": 3.6,
            "sla_minutes": 25.0,
            "lookback_days": 2,
            "criticality": 2,
        },
    ]

    dag_path = output_dir / "pipeline_dag.json"
    dag_path.write_text(json.dumps({"tables": tables}, indent=2), encoding="utf-8")

    # Base GB per table/day; inject realistic holiday/flash-sale spikes for skew detection.
    base_sizes = {
        "raw_orders": 3.2,
        "raw_payments": 1.8,
        "raw_clickstream": 6.5,
        "stg_orders": 2.8,
        "stg_order_payments": 4.1,
        "stg_sessions": 5.0,
        "mart_daily_revenue": 0.6,
        "mart_attribution": 1.4,
    }
    rows_per_gb = 420_000

    first_day = date.fromisoformat(start_date)
    stats_path = output_dir / "partition_stats.csv"
    with stats_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["table", "partition_date", "size_gb", "row_count", "avg_exec_seconds"])
        for offset in range(num_days):
            current = first_day + timedelta(days=offset)
            iso_day = current.isoformat()
            # Realistic weekend & holiday spike multipliers.
            spike = 1.0
            if current.weekday() in (4, 5):  # Fri / Sat
                spike *= 1.35
            if offset in (5, 19):  # flash sale days
                spike *= 3.8
            elif offset == 24:  # Christmas peak
                spike *= 4.5

            for table in tables:
                name = table["name"]
                noise = rng.uniform(0.85, 1.18)
                size_gb = round(base_sizes[name] * spike * noise, 3)
                row_count = int(size_gb * rows_per_gb * rng.uniform(0.92, 1.08))
                avg_exec = round(size_gb * 3.8 * table["shuffle_multiplier"], 2)
                writer.writerow([name, iso_day, size_gb, row_count, avg_exec])

    return dag_path, stats_path


def load_table_specs(dag_path: Path) -> dict[str, TableSpec]:
    """Load TableSpec nodes keyed by table name from JSON."""
    payload = json.loads(dag_path.read_text(encoding="utf-8"))
    specs: dict[str, TableSpec] = {}
    for item in payload.get("tables", []):
        spec = TableSpec(
            name=item["name"],
            layer=item["layer"],
            owner=item.get("owner", "unassigned"),
            upstream=tuple(item.get("upstream", ())),
            shuffle_multiplier=float(item.get("shuffle_multiplier", 1.2)),
            compute_rate_per_gb=float(item.get("compute_rate_per_gb", 0.08)),
            memory_gb_per_input_gb=float(item.get("memory_gb_per_input_gb", 2.0)),
            sla_minutes=float(item["sla_minutes"]) if item.get("sla_minutes") is not None else None,
            lookback_days=int(item.get("lookback_days", 0)),
            criticality=int(item.get("criticality", 1)),
        )
        specs[spec.name] = spec
    return specs


def load_partition_stats(stats_path: Path) -> list[PartitionStat]:
    """Load partition stats from CSV."""
    stats: list[PartitionStat] = []
    with stats_path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            stats.append(
                PartitionStat(
                    table=row["table"].strip(),
                    partition_date=row["partition_date"].strip(),
                    size_gb=float(row["size_gb"]),
                    row_count=int(row["row_count"]),
                    avg_exec_seconds=float(row.get("avg_exec_seconds") or 0.0),
                )
            )
    return stats
