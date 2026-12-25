"""Core BackfillSim engine: blast-radius propagation, skew, cost, SLA, and gate decision."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import date, timedelta

from src.transformation.graph import build_downstream_map, topological_order
from src.transformation.optimizer import build_naive_plan, build_optimized_plan
from src.utils.models import (
    AffectedPartition,
    GateDecision,
    PartitionStat,
    SimulationPolicy,
    SimulationReport,
    SkewMetrics,
    TableSpec,
)


def _compute_gini(values: list[float]) -> float:
    """Compute Gini coefficient in [0, 1] measuring partition size skew."""
    n = len(values)
    if n == 0:
        return 0.0
    total = sum(values)
    if total <= 0.0:
        return 0.0
    sorted_vals = sorted(values)
    weighted_sum = sum((idx + 1) * val for idx, val in enumerate(sorted_vals))
    gini = (2.0 * weighted_sum) / (n * total) - (n + 1.0) / n
    return round(max(0.0, min(1.0, gini)), 4)


def _percentile(sorted_vals: list[float], pct: float) -> float:
    """Linear-interpolation percentile for a non-empty sorted list."""
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = (len(sorted_vals) - 1) * pct
    low = int(pos)
    high = min(low + 1, len(sorted_vals) - 1)
    frac = pos - low
    return sorted_vals[low] + (sorted_vals[high] - sorted_vals[low]) * frac


def _compute_skew(affected: list[AffectedPartition]) -> SkewMetrics:
    """Compute skew diagnostics and identify hot partitions (> max(p95, 2.5 * p50))."""
    if not affected:
        return SkewMetrics(0.0, 0.0, 0.0, 0.0, 0.0, ())

    sizes = sorted(p.size_gb for p in affected)
    p50 = _percentile(sizes, 0.50)
    p95 = _percentile(sizes, 0.95)
    max_gb = sizes[-1]
    ratio = round(p95 / p50, 2) if p50 > 0 else 0.0
    threshold = max(p95, p50 * 2.5)
    hot = tuple(
        f"{p.table}@{p.partition_date}"
        for p in sorted(affected, key=lambda x: x.size_gb, reverse=True)
        if p.size_gb > threshold and p.size_gb > 0
    )
    return SkewMetrics(
        gini=_compute_gini(sizes),
        p50_gb=round(p50, 3),
        p95_gb=round(p95, 3),
        max_gb=round(max_gb, 3),
        p95_to_p50_ratio=ratio,
        hot_partitions=hot,
    )


def _expand_dates_for_table(
    specs: dict[str, TableSpec],
    trigger_table: str,
    start_date: str,
    end_date: str,
) -> tuple[dict[str, set[str]], dict[str, int]]:
    """Propagate affected partition dates downstream, honoring each table's `lookback_days`."""
    if trigger_table not in specs:
        raise KeyError(f"Unknown table '{trigger_table}'. Available: {', '.join(sorted(specs))}")

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)
    if end < start:
        raise ValueError(f"end_date ({end_date}) cannot be before start_date ({start_date}).")

    base_dates: set[str] = set()
    cursor = start
    while cursor <= end:
        base_dates.add(cursor.isoformat())
        cursor += timedelta(days=1)

    downstream = build_downstream_map(specs)
    topo = topological_order(specs)
    affected_dates: dict[str, set[str]] = {trigger_table: set(base_dates)}
    depths: dict[str, int] = {trigger_table: 0}

    for node in topo:
        if node not in affected_dates:
            continue
        node_dates = affected_dates[node]
        node_depth = depths[node]
        for child in downstream[node]:
            child_spec = specs[child]
            child_dates = affected_dates.setdefault(child, set())
            for iso_day in node_dates:
                base_d = date.fromisoformat(iso_day)
                for offset in range(child_spec.lookback_days + 1):
                    child_dates.add((base_d + timedelta(days=offset)).isoformat())
            candidate_depth = node_depth + 1
            if child not in depths or candidate_depth > depths[child]:
                depths[child] = candidate_depth

    return affected_dates, depths


def simulate_backfill(
    specs: dict[str, TableSpec],
    stats: list[PartitionStat],
    *,
    trigger_table: str,
    start_date: str,
    end_date: str,
    policy: SimulationPolicy | None = None,
) -> SimulationReport:
    """Run full backfill blast-radius, cost, skew, SLA, and replay-plan simulation."""
    active_policy = policy or SimulationPolicy()
    topo = topological_order(specs)
    affected_dates_map, depths = _expand_dates_for_table(
        specs, trigger_table, start_date, end_date
    )

    stats_index: dict[tuple[str, str], PartitionStat] = {
        (s.table, s.partition_date): s for s in stats
    }

    retry_factor = 1.0 + max(0.0, active_policy.retry_probability)
    discount_factor = 1.0 - min(max(active_policy.spot_discount, 0.0), 0.9)

    affected: list[AffectedPartition] = []

    for table_name in topo:
        if table_name not in affected_dates_map:
            continue
        spec = specs[table_name]
        for iso_day in sorted(affected_dates_map[table_name]):
            stat = stats_index.get((table_name, iso_day))
            if stat is None:
                continue  # partition does not exist in catalog for that date

            effective_gb = round(stat.size_gb * spec.shuffle_multiplier, 3)
            est_memory_gb = round(stat.size_gb * spec.memory_gb_per_input_gb, 2)
            base_seconds = (
                stat.avg_exec_seconds
                if stat.avg_exec_seconds > 0
                else (effective_gb / max(active_policy.read_throughput_gb_per_sec, 0.01))
            )
            est_seconds = round(base_seconds * retry_factor, 2)
            est_cost = round(
                effective_gb * spec.compute_rate_per_gb * retry_factor * discount_factor, 4
            )
            oom_risk = est_memory_gb > active_policy.worker_memory_gb

            part = AffectedPartition(
                table=table_name,
                layer=spec.layer,
                partition_date=iso_day,
                size_gb=stat.size_gb,
                row_count=stat.row_count,
                effective_gb=effective_gb,
                estimated_memory_gb=est_memory_gb,
                estimated_seconds=est_seconds,
                estimated_cost_usd=est_cost,
                oom_risk=oom_risk,
                depth=depths[table_name],
            )
            affected.append(part)

    skew = _compute_skew(affected)
    naive_plan = build_naive_plan(affected, topo)
    optimized_plan = build_optimized_plan(affected, topo, active_policy)

    speedup = (
        round(naive_plan.total_wall_seconds / optimized_plan.total_wall_seconds, 2)
        if optimized_plan.total_wall_seconds > 0
        else 1.0
    )

    # Measure actual cumulative wave finish times for each table to check SLAs accurately.
    table_finish_seconds: dict[str, float] = {}
    elapsed = 0.0
    for wave in optimized_plan.waves:
        elapsed += wave.wall_seconds
        for part in wave.partitions:
            table_finish_seconds[part.table] = elapsed

    sla_breaches: list[str] = []
    for table_name in topo:
        if table_name not in table_finish_seconds:
            continue
        sla_min = specs[table_name].sla_minutes
        if sla_min is not None:
            table_wall_min = table_finish_seconds[table_name] / 60.0
            if table_wall_min > sla_min:
                sla_breaches.append(
                    f"{table_name} ({table_wall_min:.1f}m > {sla_min:.1f}m SLA)"
                )

    total_partitions = len(affected)
    total_size_gb = round(sum(p.size_gb for p in affected), 3)
    total_effective_gb = round(sum(p.effective_gb for p in affected), 3)
    total_rows = sum(p.row_count for p in affected)
    total_cost = round(sum(p.estimated_cost_usd for p in affected), 4)

    reasons: list[str] = []
    decision: GateDecision = "GO"

    if total_partitions > active_policy.max_partitions_nogo:
        decision = "NO_GO"
        reasons.append(
            f"Affected partitions ({total_partitions}) exceed NO_GO cap "
            f"({active_policy.max_partitions_nogo})."
        )
    elif total_partitions > active_policy.max_partitions_warn:
        decision = "WARN"
        reasons.append(
            f"Affected partitions ({total_partitions}) exceed WARN cap "
            f"({active_policy.max_partitions_warn})."
        )

    if total_cost > active_policy.max_cost_nogo_usd:
        decision = "NO_GO"
        reasons.append(
            f"Estimated cost (${total_cost:.2f}) exceeds NO_GO cap "
            f"(${active_policy.max_cost_nogo_usd:.2f})."
        )
    elif total_cost > active_policy.max_cost_warn_usd and decision != "NO_GO":
        decision = "WARN"
        reasons.append(
            f"Estimated cost (${total_cost:.2f}) exceeds WARN cap "
            f"(${active_policy.max_cost_warn_usd:.2f})."
        )

    if optimized_plan.oom_partitions > 0:
        decision = "NO_GO"
        reasons.append(
            f"{optimized_plan.oom_partitions} partition(s) exceed worker memory "
            f"({active_policy.worker_memory_gb:.0f} GB)."
        )

    if sla_breaches and decision == "GO":
        decision = "WARN"
    for breach in sla_breaches:
        reasons.append(f"SLA breach risk: {breach}.")

    if skew.gini >= 0.35 and skew.hot_partitions:
        if decision == "GO":
            decision = "WARN"
        reasons.append(
            f"High partition skew detected (Gini={skew.gini:.2f}, "
            f"hot={', '.join(skew.hot_partitions[:3])})."
        )

    if not reasons:
        reasons.append("All partition, cost, memory, skew, and SLA guardrails passed.")

    affected_tables = tuple(t for t in topo if t in affected_dates_map)
    run_key = (
        f"{trigger_table}|{start_date}|{end_date}|{active_policy.workers}|"
        f"{active_policy.worker_memory_gb}|{active_policy.max_wave_gb}|"
        f"{active_policy.max_partitions_warn}|{active_policy.max_partitions_nogo}|"
        f"{active_policy.max_cost_warn_usd}|{active_policy.max_cost_nogo_usd}|"
        f"{active_policy.retry_probability}|{active_policy.spot_discount}|"
        f"{active_policy.read_throughput_gb_per_sec}"
    )
    run_id = hashlib.sha256(run_key.encode("utf-8")).hexdigest()[:12]

    return SimulationReport(
        run_id=run_id,
        trigger_table=trigger_table,
        start_date=start_date,
        end_date=end_date,
        decision=decision,
        reasons=tuple(reasons),
        affected_tables=affected_tables,
        total_partitions=total_partitions,
        total_size_gb=total_size_gb,
        total_effective_gb=total_effective_gb,
        total_rows=total_rows,
        total_cost_usd=total_cost,
        sla_breaches=tuple(sla_breaches),
        skew=skew,
        naive_plan=naive_plan,
        optimized_plan=optimized_plan,
        speedup_factor=speedup,
        affected_partitions=tuple(affected),
    )
