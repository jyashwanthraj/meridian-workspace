"""Data quality and contract validators for DAG specs and partition stats."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

from src.transformation.graph import CycleError, topological_order
from src.utils.models import PartitionStat, TableSpec


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """Structured outcome of contract checks."""

    is_valid: bool
    errors: tuple[str, ...]
    warnings: tuple[str, ...]


def validate_dag(specs: dict[str, TableSpec]) -> ValidationResult:
    """Validate table DAG contracts: non-empty, valid upstreams, acyclicity, numeric bounds."""
    errors: list[str] = []
    warnings: list[str] = []

    if not specs:
        errors.append("Pipeline DAG contains no tables.")
        return ValidationResult(False, tuple(errors), tuple(warnings))

    for name, spec in specs.items():
        if spec.layer not in ("bronze", "silver", "gold"):
            errors.append(f"Table '{name}' has invalid layer '{spec.layer}'.")
        if spec.shuffle_multiplier < 1.0:
            errors.append(f"Table '{name}' shuffle_multiplier must be >= 1.0.")
        if spec.compute_rate_per_gb < 0.0:
            errors.append(f"Table '{name}' compute_rate_per_gb cannot be negative.")
        if spec.memory_gb_per_input_gb <= 0.0:
            errors.append(f"Table '{name}' memory_gb_per_input_gb must be > 0.")
        if spec.lookback_days < 0:
            errors.append(f"Table '{name}' lookback_days cannot be negative.")
        if spec.sla_minutes is not None and spec.sla_minutes <= 0:
            errors.append(f"Table '{name}' sla_minutes must be > 0 when specified.")
        for parent in spec.upstream:
            if parent == name:
                errors.append(f"Table '{name}' cannot depend on itself.")
            elif parent not in specs:
                errors.append(f"Table '{name}' references unknown upstream '{parent}'.")
        if spec.layer == "gold" and spec.sla_minutes is None:
            warnings.append(f"Gold table '{name}' has no SLA target defined.")

    if not errors:
        try:
            topological_order(specs)
        except CycleError as exc:
            errors.append(str(exc))

    return ValidationResult(len(errors) == 0, tuple(errors), tuple(warnings))


def validate_partition_stats(
    stats: list[PartitionStat],
    specs: dict[str, TableSpec],
) -> ValidationResult:
    """Validate partition metadata completeness, duplicates, dates, and numeric sanity."""
    errors: list[str] = []
    warnings: list[str] = []

    seen: set[tuple[str, str]] = set()
    unknown_tables: set[str] = set()

    for stat in stats:
        try:
            date.fromisoformat(stat.partition_date)
        except ValueError:
            errors.append(
                f"Invalid ISO partition_date '{stat.partition_date}' for table '{stat.table}'."
            )

        key = (stat.table, stat.partition_date)
        if key in seen:
            errors.append(f"Duplicate partition entry for '{stat.table}@{stat.partition_date}'.")
        seen.add(key)

        if stat.table not in specs:
            unknown_tables.add(stat.table)

        if math.isnan(stat.size_gb) or math.isinf(stat.size_gb) or stat.size_gb < 0:
            errors.append(
                f"Invalid size_gb={stat.size_gb} for '{stat.table}@{stat.partition_date}'."
            )
        if stat.row_count < 0:
            errors.append(
                f"Invalid row_count={stat.row_count} for '{stat.table}@{stat.partition_date}'."
            )
        if stat.avg_exec_seconds < 0:
            errors.append(
                f"Invalid avg_exec_seconds={stat.avg_exec_seconds} "
                f"for '{stat.table}@{stat.partition_date}'."
            )

    if unknown_tables:
        warnings.append(
            f"Partition stats contain tables not in DAG: {', '.join(sorted(unknown_tables))}."
        )

    present_tables = {s.table for s in stats}
    missing = sorted(set(specs) - present_tables)
    if missing:
        warnings.append(f"DAG tables missing partition stats: {', '.join(missing)}.")

    return ValidationResult(len(errors) == 0, tuple(errors), tuple(warnings))
