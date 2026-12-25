"""Unit tests for the BackfillSim simulation engine."""

from __future__ import annotations

import unittest

from src.transformation.simulator import _compute_gini, simulate_backfill
from src.utils.models import PartitionStat, SimulationPolicy, TableSpec


class TestSimulator(unittest.TestCase):
    def setUp(self) -> None:
        self.specs = {
            "raw_orders": TableSpec("raw_orders", "bronze", "ing"),
            "stg_orders": TableSpec(
                "stg_orders",
                "silver",
                "ae",
                upstream=("raw_orders",),
                lookback_days=1,
                shuffle_multiplier=1.5,
                memory_gb_per_input_gb=2.0,
                sla_minutes=5.0,
            ),
            "mart_rev": TableSpec(
                "mart_rev",
                "gold",
                "bi",
                upstream=("stg_orders",),
                compute_rate_per_gb=0.2,
                memory_gb_per_input_gb=3.0,
                sla_minutes=10.0,
            ),
        }
        self.stats = [
            PartitionStat("raw_orders", "2026-12-01", 2.0, 100, 10.0),
            PartitionStat("raw_orders", "2026-12-02", 2.0, 100, 10.0),
            PartitionStat("stg_orders", "2026-12-01", 2.0, 100, 20.0),
            PartitionStat("stg_orders", "2026-12-02", 2.0, 100, 20.0),
            PartitionStat("stg_orders", "2026-12-03", 2.0, 100, 20.0),
            PartitionStat("mart_rev", "2026-12-01", 1.0, 50, 5.0),
            PartitionStat("mart_rev", "2026-12-02", 1.0, 50, 5.0),
            PartitionStat("mart_rev", "2026-12-03", 1.0, 50, 5.0),
        ]

    def test_lookback_expands_downstream_dates(self) -> None:
        report = simulate_backfill(
            self.specs,
            self.stats,
            trigger_table="raw_orders",
            start_date="2026-12-01",
            end_date="2026-12-02",
        )
        # 2 raw + 3 stg (lookback=1) + 3 mart
        self.assertEqual(report.total_partitions, 8)
        self.assertEqual(report.decision, "GO")

    def test_oom_risk_triggers_nogo(self) -> None:
        stats = list(self.stats) + [
            PartitionStat("stg_orders", "2026-12-04", 25.0, 1000, 300.0)
        ]
        # Note: expand window to include 2026-12-03 -> stg lookback hits 2026-12-04
        stats.append(PartitionStat("raw_orders", "2026-12-03", 2.0, 100, 10.0))
        report = simulate_backfill(
            self.specs,
            stats,
            trigger_table="raw_orders",
            start_date="2026-12-01",
            end_date="2026-12-03",
            policy=SimulationPolicy(worker_memory_gb=32.0),
        )
        self.assertEqual(report.decision, "NO_GO")
        self.assertGreaterEqual(report.optimized_plan.oom_partitions, 1)

    def test_spot_discount_lowers_cost(self) -> None:
        on_demand = simulate_backfill(
            self.specs,
            self.stats,
            trigger_table="raw_orders",
            start_date="2026-12-01",
            end_date="2026-12-02",
            policy=SimulationPolicy(spot_discount=0.0),
        )
        spot = simulate_backfill(
            self.specs,
            self.stats,
            trigger_table="raw_orders",
            start_date="2026-12-01",
            end_date="2026-12-02",
            policy=SimulationPolicy(spot_discount=0.3),
        )
        self.assertLess(spot.total_cost_usd, on_demand.total_cost_usd)
        self.assertNotEqual(spot.run_id, on_demand.run_id)

    def test_invalid_date_range_raises(self) -> None:
        with self.assertRaises(ValueError):
            simulate_backfill(
                self.specs,
                self.stats,
                trigger_table="raw_orders",
                start_date="2026-12-05",
                end_date="2026-12-01",
            )

    def test_gini_uniform_vs_skewed(self) -> None:
        self.assertAlmostEqual(_compute_gini([10.0, 10.0, 10.0, 10.0]), 0.0, places=4)
        self.assertGreater(_compute_gini([1.0, 1.0, 1.0, 50.0]), 0.6)


if __name__ == "__main__":
    unittest.main()
