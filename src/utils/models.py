"""Core data models for BackfillSim."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Layer = Literal["bronze", "silver", "gold"]
GateDecision = Literal["GO", "WARN", "NO_GO"]


@dataclass(frozen=True, slots=True)
class PartitionStat:
    """Storage and row-volume metadata for a single table partition."""

    table: str
    partition_date: str  # ISO YYYY-MM-DD
    size_gb: float
    row_count: int
    avg_exec_seconds: float = 0.0


@dataclass(frozen=True, slots=True)
class TableSpec:
    """Pipeline node describing a table in the medallion DAG."""

    name: str
    layer: Layer
    owner: str
    upstream: tuple[str, ...] = ()
    shuffle_multiplier: float = 1.2  # >1.0 for joins/aggregations
    compute_rate_per_gb: float = 0.08  # USD per processed GB (scan+shuffle+write)
    memory_gb_per_input_gb: float = 2.0
    sla_minutes: float | None = None
    lookback_days: int = 0  # extra trailing partitions needed downstream (e.g. 7-day rolling)
    criticality: int = 1  # 1=low, 2=medium, 3=high


@dataclass(frozen=True, slots=True)
class SimulationPolicy:
    """Guardrails and execution assumptions for a backfill simulation."""

    workers: int = 4
    worker_memory_gb: float = 32.0
    max_wave_gb: float = 40.0
    max_partitions_warn: int = 30
    max_partitions_nogo: int = 120
    max_cost_warn_usd: float = 25.0
    max_cost_nogo_usd: float = 100.0
    retry_probability: float = 0.05
    spot_discount: float = 0.0  # 0.0 = on-demand, 0.3 = 30% cheaper spot instances
    read_throughput_gb_per_sec: float = 0.25


@dataclass(frozen=True, slots=True)
class AffectedPartition:
    """Estimated cost, runtime, and risk for a single partition to be replayed."""

    table: str
    layer: Layer
    partition_date: str
    size_gb: float
    row_count: int
    effective_gb: float
    estimated_memory_gb: float
    estimated_seconds: float
    estimated_cost_usd: float
    oom_risk: bool
    depth: int  # DAG distance from the trigger table


@dataclass(frozen=True, slots=True)
class WaveStep:
    """A batch of independent partitions executed concurrently in one wave."""

    wave_index: int
    partitions: tuple[AffectedPartition, ...]
    total_gb: float
    wall_seconds: float
    estimated_cost_usd: float
    max_memory_gb: float


@dataclass(frozen=True, slots=True)
class ExecutionPlan:
    """Comparison of naive sequential replay vs optimized wave-scheduled replay."""

    strategy: str
    workers: int
    waves: tuple[WaveStep, ...]
    total_wall_seconds: float
    total_cost_usd: float
    peak_wave_gb: float
    oom_partitions: int


@dataclass(frozen=True, slots=True)
class SkewMetrics:
    """Distribution skew diagnostics over the affected partitions."""

    gini: float
    p50_gb: float
    p95_gb: float
    max_gb: float
    p95_to_p50_ratio: float
    hot_partitions: tuple[str, ...]  # "table@date" identifiers


@dataclass(frozen=True, slots=True)
class SimulationReport:
    """Full blast-radius, cost, skew, SLA, and optimization report."""

    run_id: str
    trigger_table: str
    start_date: str
    end_date: str
    decision: GateDecision
    reasons: tuple[str, ...]
    affected_tables: tuple[str, ...]
    total_partitions: int
    total_size_gb: float
    total_effective_gb: float
    total_rows: int
    total_cost_usd: float
    sla_breaches: tuple[str, ...]
    skew: SkewMetrics
    naive_plan: ExecutionPlan
    optimized_plan: ExecutionPlan
    speedup_factor: float
    affected_partitions: tuple[AffectedPartition, ...] = field(repr=False)
