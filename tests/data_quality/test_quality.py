"""Data quality contract tests for DAG specs and partition stats."""

from __future__ import annotations

import unittest

from src.quality.validators import validate_dag, validate_partition_stats
from src.utils.models import PartitionStat, TableSpec


class TestQualityValidators(unittest.TestCase):
    def test_valid_dag_and_gold_sla_warning(self) -> None:
        specs = {
            "raw": TableSpec("raw", "bronze", "ing"),
            "mart": TableSpec("mart", "gold", "bi", upstream=("raw",), sla_minutes=None),
        }
        res = validate_dag(specs)
        self.assertTrue(res.is_valid)
        self.assertEqual(len(res.warnings), 1)

    def test_unknown_upstream_fails(self) -> None:
        specs = {"mart": TableSpec("mart", "gold", "bi", upstream=("ghost",))}
        res = validate_dag(specs)
        self.assertFalse(res.is_valid)
        self.assertTrue(any("ghost" in e for e in res.errors))

    def test_duplicate_and_negative_partition_stats_fail(self) -> None:
        specs = {"raw": TableSpec("raw", "bronze", "ing")}
        stats = [
            PartitionStat("raw", "2026-12-01", 1.0, 10),
            PartitionStat("raw", "2026-12-01", -2.0, -5),
        ]
        res = validate_partition_stats(stats, specs)
        self.assertFalse(res.is_valid)
        self.assertGreaterEqual(len(res.errors), 3)


if __name__ == "__main__":
    unittest.main()
