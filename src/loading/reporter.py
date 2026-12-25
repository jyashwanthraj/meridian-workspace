"""Report writers (JSON, Markdown) and idempotent SQLite audit ledger."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from src.utils.models import SimulationReport


def write_json_report(report: SimulationReport, path: Path) -> Path:
    """Persist full simulation report as JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return path


def render_markdown_report(report: SimulationReport) -> str:
    """Render a concise executive Markdown summary for PR comments or runbooks."""
    lines = [
        f"# Backfill Simulation Report (`{report.run_id}`)",
        "",
        f"- **Decision:** `{report.decision}`",
        f"- **Trigger:** `{report.trigger_table}` ({report.start_date} to {report.end_date})",
        f"- **Affected tables ({len(report.affected_tables)}):** "
        + ", ".join(f"`{t}`" for t in report.affected_tables),
        f"- **Total partitions:** {report.total_partitions}",
        f"- **Total raw / effective GB:** {report.total_size_gb:.2f} GB / "
        f"{report.total_effective_gb:.2f} GB",
        f"- **Total rows:** {report.total_rows:,}",
        f"- **Estimated cost:** ${report.total_cost_usd:.2f}",
        "",
        "## Guardrail Findings",
    ]
    for reason in report.reasons:
        lines.append(f"- {reason}")

    lines.extend(
        [
            "",
            "## Skew Diagnostics",
            f"- **Gini:** {report.skew.gini:.4f}",
            f"- **p50 / p95 / max:** {report.skew.p50_gb:.2f} GB / "
            f"{report.skew.p95_gb:.2f} GB / {report.skew.max_gb:.2f} GB "
            f"(p95/p50 = {report.skew.p95_to_p50_ratio:.2f}x)",
            "- **Hot partitions:** "
            + (", ".join(f"`{h}`" for h in report.skew.hot_partitions[:5]) or "None"),
            "",
            "## Execution Plan Comparison",
            "",
            "| Strategy | Workers | Waves | Wall Time | Peak Wave GB | OOM Risk | Est. Cost |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            f"| `{report.naive_plan.strategy}` | {report.naive_plan.workers} | "
            f"{len(report.naive_plan.waves)} | "
            f"{report.naive_plan.total_wall_seconds / 60:.1f} min | "
            f"{report.naive_plan.peak_wave_gb:.2f} | {report.naive_plan.oom_partitions} | "
            f"${report.naive_plan.total_cost_usd:.2f} |",
            f"| `{report.optimized_plan.strategy}` | {report.optimized_plan.workers} | "
            f"{len(report.optimized_plan.waves)} | "
            f"{report.optimized_plan.total_wall_seconds / 60:.1f} min | "
            f"{report.optimized_plan.peak_wave_gb:.2f} | {report.optimized_plan.oom_partitions} | "
            f"${report.optimized_plan.total_cost_usd:.2f} |",
            "",
            f"**Projected speedup:** **{report.speedup_factor:.2f}x** faster wall-clock time.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_markdown_report(report: SimulationReport, path: Path) -> Path:
    """Write Markdown simulation summary to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown_report(report), encoding="utf-8")
    return path


def _init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS simulation_runs (
            run_id TEXT PRIMARY KEY,
            recorded_at TEXT NOT NULL,
            trigger_table TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            decision TEXT NOT NULL,
            total_partitions INTEGER NOT NULL,
            total_size_gb REAL NOT NULL,
            total_cost_usd REAL NOT NULL,
            naive_wall_seconds REAL NOT NULL,
            optimized_wall_seconds REAL NOT NULL,
            speedup_factor REAL NOT NULL,
            gini_skew REAL NOT NULL,
            oom_partitions INTEGER NOT NULL
        )
        """
    )


def record_audit_run(report: SimulationReport, db_path: Path) -> None:
    """Idempotently upsert a simulation run into the SQLite audit ledger."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(UTC).isoformat()
    with closing(sqlite3.connect(db_path)) as conn:
        _init_db(conn)
        conn.execute(
            """
            INSERT INTO simulation_runs (
                run_id, recorded_at, trigger_table, start_date, end_date, decision,
                total_partitions, total_size_gb, total_cost_usd,
                naive_wall_seconds, optimized_wall_seconds, speedup_factor,
                gini_skew, oom_partitions
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(run_id) DO UPDATE SET
                recorded_at = excluded.recorded_at,
                decision = excluded.decision,
                total_partitions = excluded.total_partitions,
                total_size_gb = excluded.total_size_gb,
                total_cost_usd = excluded.total_cost_usd,
                naive_wall_seconds = excluded.naive_wall_seconds,
                optimized_wall_seconds = excluded.optimized_wall_seconds,
                speedup_factor = excluded.speedup_factor,
                gini_skew = excluded.gini_skew,
                oom_partitions = excluded.oom_partitions
            """,
            (
                report.run_id,
                now,
                report.trigger_table,
                report.start_date,
                report.end_date,
                report.decision,
                report.total_partitions,
                report.total_size_gb,
                report.total_cost_usd,
                report.naive_plan.total_wall_seconds,
                report.optimized_plan.total_wall_seconds,
                report.speedup_factor,
                report.skew.gini,
                report.optimized_plan.oom_partitions,
            ),
        )
        conn.commit()


def list_audit_runs(db_path: Path) -> list[dict[str, object]]:
    """Return recorded audit ledger runs ordered newest first."""
    if not db_path.exists():
        return []
    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        _init_db(conn)
        rows = conn.execute(
            "SELECT * FROM simulation_runs ORDER BY recorded_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]
