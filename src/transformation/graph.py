"""DAG topology utilities: adjacency, cycle detection, and downstream closure."""

from __future__ import annotations

from collections import deque

from src.utils.models import TableSpec


class CycleError(ValueError):
    """Raised when the pipeline DAG contains a cycle."""


def build_downstream_map(specs: dict[str, TableSpec]) -> dict[str, tuple[str, ...]]:
    """Invert upstream edges into sorted downstream adjacency lists."""
    downstream: dict[str, list[str]] = {name: [] for name in specs}
    for spec in specs.values():
        for parent in spec.upstream:
            if parent in downstream:
                downstream[parent].append(spec.name)
    return {name: tuple(sorted(children)) for name, children in downstream.items()}


def topological_order(specs: dict[str, TableSpec]) -> list[str]:
    """Return a deterministic topological ordering of all tables using Kahn's algorithm."""
    in_degree: dict[str, int] = {name: 0 for name in specs}
    downstream = build_downstream_map(specs)
    for spec in specs.values():
        for parent in spec.upstream:
            if parent in specs:
                in_degree[spec.name] += 1

    queue = deque(sorted(name for name, deg in in_degree.items() if deg == 0))
    order: list[str] = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for child in downstream[node]:
            in_degree[child] -= 1
            if in_degree[child] == 0:
                queue.append(child)

    if len(order) != len(specs):
        unresolved = sorted(set(specs) - set(order))
        raise CycleError(f"Cycle detected in pipeline DAG involving: {', '.join(unresolved)}")

    return order


def downstream_closure(specs: dict[str, TableSpec], trigger_table: str) -> dict[str, int]:
    """Return mapping of trigger table + all downstream tables to their minimum DAG depth."""
    if trigger_table not in specs:
        raise KeyError(f"Unknown table '{trigger_table}'. Available: {', '.join(sorted(specs))}")

    downstream = build_downstream_map(specs)
    depths: dict[str, int] = {trigger_table: 0}
    queue = deque([trigger_table])

    while queue:
        current = queue.popleft()
        next_depth = depths[current] + 1
        for child in downstream[current]:
            if child not in depths or next_depth < depths[child]:
                depths[child] = next_depth
                queue.append(child)

    return depths
