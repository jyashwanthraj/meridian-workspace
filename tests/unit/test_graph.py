"""Unit tests for DAG topology utilities."""

from __future__ import annotations

import unittest

from src.transformation.graph import (
    CycleError,
    build_downstream_map,
    downstream_closure,
    topological_order,
)
from src.utils.models import TableSpec


class TestGraph(unittest.TestCase):
    def setUp(self) -> None:
        self.diamond = {
            "a": TableSpec("a", "bronze", "team"),
            "b": TableSpec("b", "silver", "team", upstream=("a",)),
            "c": TableSpec("c", "silver", "team", upstream=("a",)),
            "d": TableSpec("d", "gold", "team", upstream=("b", "c")),
        }

    def test_topological_order_diamond(self) -> None:
        order = topological_order(self.diamond)
        self.assertEqual(order[0], "a")
        self.assertEqual(order[-1], "d")
        self.assertEqual(set(order), {"a", "b", "c", "d"})

    def test_cycle_detection(self) -> None:
        cyclic = {
            "x": TableSpec("x", "bronze", "team", upstream=("y",)),
            "y": TableSpec("y", "silver", "team", upstream=("x",)),
        }
        with self.assertRaises(CycleError):
            topological_order(cyclic)

    def test_downstream_map_and_closure(self) -> None:
        downstream = build_downstream_map(self.diamond)
        self.assertEqual(downstream["a"], ("b", "c"))
        self.assertEqual(downstream["d"], ())
        self.assertEqual(downstream_closure(self.diamond, "b"), {"b": 0, "d": 1})

    def test_unknown_trigger_raises(self) -> None:
        with self.assertRaises(KeyError):
            downstream_closure(self.diamond, "missing")


if __name__ == "__main__":
    unittest.main()
