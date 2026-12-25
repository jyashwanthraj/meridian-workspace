"""Unit tests for naive and optimized wave execution planners."""

from __future__ import annotations

import unittest

from src.transformation.optimizer import build_naive_plan, build_optimized_plan
from src.utils.models import AffectedPartition, SimulationPolicy


class TestOptimizer(unittest.TestCase):
    def setUp(self) -> None:
        self.parts = [
            AffectedPartition(
                "a", "bronze", f"2026-12-0{i}", 5.0, 100, 5.0, 10.0, 20.0, 0.5, False, 0
            )
            for i in range(1, 5)
        ] + [
            AffectedPartition(
                "b", "silver", f"2026-12-0{i}", 12.0, 200, 18.0, 24.0, 60.0, 1.0, False, 1
            )
            for i in range(1, 5)
        ]

    def test_optimized_faster_than_naive_and_conserves_partitions(self) -> None:
        naive = build_naive_plan(self.parts, ["a", "b"])
        opt = build_optimized_plan(
            self.parts, ["a", "b"], SimulationPolicy(workers=4, max_wave_gb=25.0)
        )
        self.assertLess(opt.total_wall_seconds, naive.total_wall_seconds)
        self.assertAlmostEqual(opt.total_cost_usd, naive.total_cost_usd, places=4)

        opt_count = sum(len(w.partitions) for w in opt.waves)
        self.assertEqual(opt_count, len(self.parts))

    def test_respects_depth_ordering(self) -> None:
        opt = build_optimized_plan(
            self.parts, ["a", "b"], SimulationPolicy(workers=2, max_wave_gb=20.0)
        )
        max_depth_seen = -1
        for wave in opt.waves:
            depths = {p.depth for p in wave.partitions}
            self.assertEqual(len(depths), 1)
            depth = next(iter(depths))
            self.assertGreaterEqual(depth, max_depth_seen)
            max_depth_seen = depth

    def test_oversized_partition_isolated(self) -> None:
        huge = AffectedPartition(
            "b", "silver", "2026-12-09", 99.0, 999, 99.0, 150.0, 400.0, 9.0, True, 1
        )
        opt = build_optimized_plan(
            [huge] + self.parts[:2], ["a", "b"], SimulationPolicy(workers=4, max_wave_gb=40.0)
        )
        huge_waves = [
            w for w in opt.waves if any(p.partition_date == "2026-12-09" for p in w.partitions)
        ]
        self.assertEqual(len(huge_waves), 1)
        self.assertEqual(len(huge_waves[0].partitions), 1)


if __name__ == "__main__":
    unittest.main()
