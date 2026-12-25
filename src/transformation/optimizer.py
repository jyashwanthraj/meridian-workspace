"""Wave-based replay execution planners (naive sequential vs optimized LPT packing)."""

from __future__ import annotations

from collections import defaultdict

from src.utils.models import AffectedPartition, ExecutionPlan, SimulationPolicy, WaveStep


def _parallel_wave_wall_seconds(partitions: list[AffectedPartition], workers: int) -> float:
    """Simulate LPT scheduling across `workers` slots to compute exact wave wall time."""
    if not partitions:
        return 0.0
    slot_count = max(1, workers)
    slot_loads = [0.0] * slot_count
    # Longest Processing Time first minimizes makespan.
    for part in sorted(partitions, key=lambda p: p.estimated_seconds, reverse=True):
        min_idx = min(range(slot_count), key=slot_loads.__getitem__)
        slot_loads[min_idx] += part.estimated_seconds
    return round(max(slot_loads), 2)


def build_naive_plan(
    affected: list[AffectedPartition],
    topo_order: list[str],
) -> ExecutionPlan:
    """Naive plan: one table at a time, single worker sequential execution."""
    rank = {name: idx for idx, name in enumerate(topo_order)}
    ordered = sorted(affected, key=lambda p: (rank.get(p.table, 999), p.partition_date))

    waves: list[WaveStep] = []
    by_table: dict[str, list[AffectedPartition]] = defaultdict(list)
    for part in ordered:
        by_table[part.table].append(part)

    wave_idx = 0
    for table_name in topo_order:
        items = by_table.get(table_name)
        if not items:
            continue
        total_gb = round(sum(p.size_gb for p in items), 3)
        wall = round(sum(p.estimated_seconds for p in items), 2)
        cost = round(sum(p.estimated_cost_usd for p in items), 4)
        max_mem = round(max(p.estimated_memory_gb for p in items), 2)
        waves.append(
            WaveStep(
                wave_index=wave_idx,
                partitions=tuple(items),
                total_gb=total_gb,
                wall_seconds=wall,
                estimated_cost_usd=cost,
                max_memory_gb=max_mem,
            )
        )
        wave_idx += 1

    return ExecutionPlan(
        strategy="naive_sequential_by_table",
        workers=1,
        waves=tuple(waves),
        total_wall_seconds=round(sum(w.wall_seconds for w in waves), 2),
        total_cost_usd=round(sum(w.estimated_cost_usd for w in waves), 4),
        peak_wave_gb=round(max((w.total_gb for w in waves), default=0.0), 3),
        oom_partitions=sum(1 for p in ordered if p.oom_risk),
    )


def _build_balanced_waves(
    partitions: list[AffectedPartition],
    max_wave_gb: float,
    workers: int,
) -> list[list[AffectedPartition]]:
    """Pack skewed partitions into balanced bounded waves to minimize idle worker time.

    Uses a Best-Fit / Min-Load hybrid:
    - Oversized single partitions (>= max_wave_gb) run isolated in their own wave.
    - Normal partitions are assigned to the feasible wave (total_gb + size_gb <= max_wave_gb)
      that yields the smallest resulting LPT wave makespan, balancing hot and cold partitions
      instead of clustering all hot partitions together.
    """
    sorted_parts = sorted(
        partitions,
        key=lambda p: (p.estimated_seconds, p.size_gb, p.table, p.partition_date),
        reverse=True,
    )
    bins: list[list[AffectedPartition]] = []
    bin_gb: list[float] = []
    bin_loads: list[list[float]] = []
    slot_count = max(1, workers)

    for part in sorted_parts:
        if part.size_gb >= max_wave_gb:
            bins.append([part])
            bin_gb.append(part.size_gb)
            loads = [0.0] * slot_count
            loads[0] = part.estimated_seconds
            bin_loads.append(loads)
            continue

        best_idx = -1
        best_score: tuple[float, float] | None = None
        for idx in range(len(bins)):
            if bin_gb[idx] + part.size_gb > max_wave_gb:
                continue
            loads = bin_loads[idx]
            min_slot = min(range(slot_count), key=loads.__getitem__)
            projected_max = max(max(loads), loads[min_slot] + part.estimated_seconds)
            # Prefer minimizing wave makespan delta first, then filling tighter bins.
            delta = projected_max - max(loads)
            score = (delta, bin_gb[idx] + part.size_gb)
            if best_score is None or score < best_score:
                best_score = score
                best_idx = idx

        if best_idx == -1:
            bins.append([part])
            bin_gb.append(part.size_gb)
            loads = [0.0] * slot_count
            loads[0] = part.estimated_seconds
            bin_loads.append(loads)
        else:
            bins[best_idx].append(part)
            bin_gb[best_idx] += part.size_gb
            loads = bin_loads[best_idx]
            min_slot = min(range(slot_count), key=loads.__getitem__)
            loads[min_slot] += part.estimated_seconds

    return bins


def build_optimized_plan(
    affected: list[AffectedPartition],
    topo_order: list[str],
    policy: SimulationPolicy,
) -> ExecutionPlan:
    """Optimized plan: group by DAG depth and pack partitions into balanced bounded waves.

    Tables at the same DAG depth have no dependencies on each other, so their partitions
    can execute concurrently across worker slots while keeping each wave's total volume
    under `policy.max_wave_gb` (oversized single partitions run solo to avoid stalling).
    """
    if not affected:
        return ExecutionPlan(
            strategy="depth_wave_balanced_lpt",
            workers=max(1, policy.workers),
            waves=(),
            total_wall_seconds=0.0,
            total_cost_usd=0.0,
            peak_wave_gb=0.0,
            oom_partitions=0,
        )

    rank = {name: idx for idx, name in enumerate(topo_order)}
    by_depth: dict[int, list[AffectedPartition]] = defaultdict(list)
    for part in affected:
        by_depth[part.depth].append(part)

    waves: list[WaveStep] = []
    wave_idx = 0
    max_wave_gb = max(policy.max_wave_gb, 0.1)

    for depth in sorted(by_depth):
        bins = _build_balanced_waves(by_depth[depth], max_wave_gb, policy.workers)
        for items in bins:
            # Deterministic presentation order inside each wave.
            ordered_items = sorted(
                items,
                key=lambda p: (rank.get(p.table, 999), p.partition_date),
            )
            total_gb = sum(p.size_gb for p in ordered_items)
            wall = _parallel_wave_wall_seconds(ordered_items, policy.workers)
            cost = round(sum(p.estimated_cost_usd for p in ordered_items), 4)
            max_mem = round(max(p.estimated_memory_gb for p in ordered_items), 2)
            waves.append(
                WaveStep(
                    wave_index=wave_idx,
                    partitions=tuple(ordered_items),
                    total_gb=round(total_gb, 3),
                    wall_seconds=wall,
                    estimated_cost_usd=cost,
                    max_memory_gb=max_mem,
                )
            )
            wave_idx += 1

    return ExecutionPlan(
        strategy="depth_wave_balanced_lpt",
        workers=max(1, policy.workers),
        waves=tuple(waves),
        total_wall_seconds=round(sum(w.wall_seconds for w in waves), 2),
        total_cost_usd=round(sum(w.estimated_cost_usd for w in waves), 4),
        peak_wave_gb=round(max((w.total_gb for w in waves), default=0.0), 3),
        oom_partitions=sum(1 for p in affected if p.oom_risk),
    )
