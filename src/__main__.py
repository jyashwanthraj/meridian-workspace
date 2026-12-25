"""Command-line interface for BackfillSim."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.ingestion.catalog import (
    generate_sample_catalog,
    load_partition_stats,
    load_table_specs,
)
from src.loading.reporter import (
    list_audit_runs,
    record_audit_run,
    render_markdown_report,
    write_json_report,
    write_markdown_report,
)
from src.quality.validators import validate_dag, validate_partition_stats
from src.transformation.simulator import simulate_backfill
from src.utils.config import setup_logger
from src.utils.models import SimulationPolicy

DEFAULT_SAMPLES = Path("data/samples")
DEFAULT_GOLD = Path("data/gold")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="backfillsim",
        description="Partition-aware backfill blast-radius, skew, and replay-cost simulator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser(
        "generate",
        help="Generate sample medallion DAG and skewed partition stats.",
    )
    gen.add_argument("--out-dir", type=Path, default=DEFAULT_SAMPLES)
    gen.add_argument("--days", type=int, default=30)
    gen.add_argument("--start-date", default="2026-12-01")
    gen.add_argument("--seed", type=int, default=42)

    sim = sub.add_parser(
        "simulate",
        help="Simulate backfill blast radius and emit optimal wave plan.",
    )
    sim.add_argument("--dag", type=Path, default=DEFAULT_SAMPLES / "pipeline_dag.json")
    sim.add_argument("--stats", type=Path, default=DEFAULT_SAMPLES / "partition_stats.csv")
    sim.add_argument("--table", required=True, help="Trigger table name")
    sim.add_argument("--start", required=True, help="Start partition date (YYYY-MM-DD)")
    sim.add_argument("--end", required=True, help="End partition date (YYYY-MM-DD)")
    sim.add_argument("--workers", type=int, default=4)
    sim.add_argument("--worker-memory-gb", type=float, default=32.0)
    sim.add_argument("--max-wave-gb", type=float, default=40.0)
    sim.add_argument("--spot-discount", type=float, default=0.0)
    sim.add_argument("--out-dir", type=Path, default=DEFAULT_GOLD)

    aud = sub.add_parser("audit", help="Display recorded simulation runs from SQLite ledger.")
    aud.add_argument("--db", type=Path, default=DEFAULT_GOLD / "backfill_audit.db")

    srv = sub.add_parser("serve", help="Launch the local BackfillSim web UI.")
    srv.add_argument("--host", default="127.0.0.1")
    srv.add_argument("--port", type=int, default=8080)
    srv.add_argument("--samples-dir", type=Path, default=DEFAULT_SAMPLES)
    srv.add_argument("--out-dir", type=Path, default=DEFAULT_GOLD)

    return parser


def main(argv: list[str] | None = None) -> int:
    logger = setup_logger()
    args = _build_parser().parse_args(argv)

    if args.command == "generate":
        dag_path, stats_path = generate_sample_catalog(
            args.out_dir,
            num_days=args.days,
            start_date=args.start_date,
            seed=args.seed,
        )
        logger.info("Generated sample DAG: %s", dag_path)
        logger.info("Generated partition stats: %s", stats_path)
        return 0

    if args.command == "simulate":
        specs = load_table_specs(args.dag)
        dag_check = validate_dag(specs)
        for warning in dag_check.warnings:
            logger.warning("DAG warning: %s", warning)
        if not dag_check.is_valid:
            for err in dag_check.errors:
                logger.error("DAG error: %s", err)
            return 1

        stats = load_partition_stats(args.stats)
        stats_check = validate_partition_stats(stats, specs)
        for warning in stats_check.warnings:
            logger.warning("Stats warning: %s", warning)
        if not stats_check.is_valid:
            for err in stats_check.errors:
                logger.error("Stats error: %s", err)
            return 1

        policy = SimulationPolicy(
            workers=args.workers,
            worker_memory_gb=args.worker_memory_gb,
            max_wave_gb=args.max_wave_gb,
            spot_discount=args.spot_discount,
        )
        report = simulate_backfill(
            specs,
            stats,
            trigger_table=args.table,
            start_date=args.start,
            end_date=args.end,
            policy=policy,
        )

        json_path = write_json_report(report, args.out_dir / f"report_{report.run_id}.json")
        md_path = write_markdown_report(report, args.out_dir / f"report_{report.run_id}.md")
        record_audit_run(report, args.out_dir / "backfill_audit.db")

        print(render_markdown_report(report))
        logger.info("Saved JSON report: %s", json_path)
        logger.info("Saved Markdown report: %s", md_path)
        return 0 if report.decision != "NO_GO" else 2

    if args.command == "audit":
        runs = list_audit_runs(args.db)
        if not runs:
            print("No recorded simulation runs found.")
            return 0
        for row in runs:
            print(
                f"{row['run_id']} | {row['decision']:5s} | {row['trigger_table']} "
                f"[{row['start_date']}..{row['end_date']}] | "
                f"{row['total_partitions']} parts | ${row['total_cost_usd']:.2f} | "
                f"{row['speedup_factor']:.2f}x speedup"
            )
        return 0

    if args.command == "serve":
        from src.ui.server import create_server

        server = create_server(
            host=args.host,
            port=args.port,
            samples_dir=args.samples_dir,
            gold_dir=args.out_dir,
        )
        logger.info("BackfillSim UI listening at http://%s:%s", args.host, args.port)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            logger.info("Shutting down BackfillSim UI.")
        finally:
            server.server_close()
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
