"""Integration tests for full CLI pipeline: generate -> simulate -> audit."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.__main__ import main


class TestPipelineIntegration(unittest.TestCase):
    def test_end_to_end_cli_and_idempotent_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            samples = tmp_path / "samples"
            gold = tmp_path / "gold"

            self.assertEqual(
                main(["generate", "--out-dir", str(samples), "--days", "15", "--seed", "7"]),
                0,
            )
            dag = samples / "pipeline_dag.json"
            stats = samples / "partition_stats.csv"
            self.assertTrue(dag.exists())
            self.assertTrue(stats.exists())

            code = main(
                [
                    "simulate",
                    "--dag",
                    str(dag),
                    "--stats",
                    str(stats),
                    "--table",
                    "raw_orders",
                    "--start",
                    "2026-12-01",
                    "--end",
                    "2026-12-10",
                    "--workers",
                    "4",
                    "--max-wave-gb",
                    "25",
                    "--out-dir",
                    str(gold),
                ]
            )
            # Either GO/WARN (0) or NO_GO (2) is valid depending on seeded spike size.
            self.assertIn(code, (0, 2))

            reports = list(gold.glob("report_*.json"))
            md_reports = list(gold.glob("report_*.md"))
            self.assertEqual(len(reports), 1)
            self.assertEqual(len(md_reports), 1)

            payload = json.loads(reports[0].read_text(encoding="utf-8"))
            self.assertGreater(payload["total_partitions"], 0)
            self.assertGreater(payload["speedup_factor"], 1.0)

            # Re-run same simulation: audit ledger should remain idempotent (1 row).
            main(
                [
                    "simulate",
                    "--dag",
                    str(dag),
                    "--stats",
                    str(stats),
                    "--table",
                    "raw_orders",
                    "--start",
                    "2026-12-01",
                    "--end",
                    "2026-12-10",
                    "--workers",
                    "4",
                    "--max-wave-gb",
                    "25",
                    "--out-dir",
                    str(gold),
                ]
            )
            self.assertEqual(
                main(["audit", "--db", str(gold / "backfill_audit.db")]),
                0,
            )


if __name__ == "__main__":
    unittest.main()
