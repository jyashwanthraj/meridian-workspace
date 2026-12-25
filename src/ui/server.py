"""Zero-dependency HTTP server powering the BackfillSim web UI."""

from __future__ import annotations

import json
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from src.ingestion.catalog import (
    generate_sample_catalog,
    load_partition_stats,
    load_table_specs,
)
from src.loading.reporter import (
    list_audit_runs,
    record_audit_run,
    write_json_report,
    write_markdown_report,
)
from src.quality.validators import validate_dag, validate_partition_stats
from src.transformation.simulator import simulate_backfill
from src.utils.models import SimulationPolicy

STATIC_DIR = Path(__file__).resolve().parent / "static"


class BackfillSimState:
    """Shared configuration paths for the UI server."""

    def __init__(self, samples_dir: Path, gold_dir: Path) -> None:
        self.samples_dir = samples_dir
        self.gold_dir = gold_dir

    @property
    def dag_path(self) -> Path:
        return self.samples_dir / "pipeline_dag.json"

    @property
    def stats_path(self) -> Path:
        return self.samples_dir / "partition_stats.csv"

    @property
    def audit_db(self) -> Path:
        return self.gold_dir / "backfill_audit.db"


def make_handler(state: BackfillSimState) -> type[BaseHTTPRequestHandler]:
    """Create a request handler bound to the given BackfillSimState."""

    class BackfillSimHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            # Keep server output concise.
            return

        def _send_json(self, payload: dict[str, Any], status: int = HTTPStatus.OK) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, html_bytes: bytes) -> None:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html_bytes)

        def _read_json_body(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                return {}
            body = self.rfile.read(length).decode("utf-8")
            return json.loads(body) if body else {}

        def do_GET(self) -> None:  # noqa: N802
            route = urlparse(self.path).path

            if route in ("/", "/index.html"):
                index_file = STATIC_DIR / "index.html"
                if not index_file.exists():
                    self._send_json({"error": "UI index.html not found."}, HTTPStatus.NOT_FOUND)
                    return
                self._send_html(index_file.read_bytes())
                return

            if route == "/api/health":
                self._send_json({"status": "ok"})
                return

            if route == "/api/catalog":
                if not state.dag_path.exists() or not state.stats_path.exists():
                    generate_sample_catalog(state.samples_dir)
                specs = load_table_specs(state.dag_path)
                stats = load_partition_stats(state.stats_path)
                dates = sorted({s.partition_date for s in stats})
                self._send_json(
                    {
                        "tables": [asdict(s) for s in specs.values()],
                        "min_date": dates[0] if dates else "",
                        "max_date": dates[-1] if dates else "",
                        "total_stat_rows": len(stats),
                        "default_policy": asdict(SimulationPolicy()),
                    }
                )
                return

            if route == "/api/audit":
                runs = list_audit_runs(state.audit_db)
                self._send_json({"runs": runs})
                return

            self._send_json({"error": f"Unknown endpoint: {route}"}, HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:  # noqa: N802
            route = urlparse(self.path).path

            try:
                body = self._read_json_body()
            except json.JSONDecodeError as exc:
                self._send_json({"error": f"Invalid JSON body: {exc}"}, HTTPStatus.BAD_REQUEST)
                return

            if route == "/api/generate":
                days = int(body.get("days", 30))
                seed = int(body.get("seed", 42))
                start_date = str(body.get("start_date", "2026-12-01"))
                if days < 1 or days > 365:
                    self._send_json(
                        {"error": "days must be between 1 and 365."}, HTTPStatus.BAD_REQUEST
                    )
                    return
                generate_sample_catalog(
                    state.samples_dir,
                    num_days=days,
                    start_date=start_date,
                    seed=seed,
                )
                self._send_json({"status": "generated", "days": days, "seed": seed})
                return

            if route == "/api/simulate":
                if not state.dag_path.exists() or not state.stats_path.exists():
                    generate_sample_catalog(state.samples_dir)
                specs = load_table_specs(state.dag_path)
                dag_check = validate_dag(specs)
                if not dag_check.is_valid:
                    self._send_json(
                        {"error": "Invalid DAG", "details": list(dag_check.errors)},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return

                stats = load_partition_stats(state.stats_path)
                stats_check = validate_partition_stats(stats, specs)
                if not stats_check.is_valid:
                    self._send_json(
                        {"error": "Invalid partition stats", "details": list(stats_check.errors)},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return

                defaults = SimulationPolicy()
                try:
                    trigger_table = str(body.get("table", ""))
                    start_date = str(body.get("start", ""))
                    end_date = str(body.get("end", ""))
                    policy = SimulationPolicy(
                        workers=max(1, int(body.get("workers", defaults.workers))),
                        worker_memory_gb=max(
                            1.0, float(body.get("worker_memory_gb", defaults.worker_memory_gb))
                        ),
                        max_wave_gb=max(0.1, float(body.get("max_wave_gb", defaults.max_wave_gb))),
                        max_partitions_warn=int(
                            body.get("max_partitions_warn", defaults.max_partitions_warn)
                        ),
                        max_partitions_nogo=int(
                            body.get("max_partitions_nogo", defaults.max_partitions_nogo)
                        ),
                        max_cost_warn_usd=float(
                            body.get("max_cost_warn_usd", defaults.max_cost_warn_usd)
                        ),
                        max_cost_nogo_usd=float(
                            body.get("max_cost_nogo_usd", defaults.max_cost_nogo_usd)
                        ),
                        retry_probability=max(
                            0.0, float(body.get("retry_probability", defaults.retry_probability))
                        ),
                        spot_discount=min(
                            0.9, max(0.0, float(body.get("spot_discount", defaults.spot_discount)))
                        ),
                        read_throughput_gb_per_sec=max(
                            0.01,
                            float(
                                body.get(
                                    "read_throughput_gb_per_sec",
                                    defaults.read_throughput_gb_per_sec,
                                )
                            ),
                        ),
                    )
                    report = simulate_backfill(
                        specs,
                        stats,
                        trigger_table=trigger_table,
                        start_date=start_date,
                        end_date=end_date,
                        policy=policy,
                    )
                except (KeyError, ValueError, TypeError) as exc:
                    self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                    return

                write_json_report(report, state.gold_dir / f"report_{report.run_id}.json")
                write_markdown_report(report, state.gold_dir / f"report_{report.run_id}.md")
                record_audit_run(report, state.audit_db)
                self._send_json({"report": asdict(report)})
                return

            self._send_json({"error": f"Unknown endpoint: {route}"}, HTTPStatus.NOT_FOUND)

    return BackfillSimHandler


def create_server(
    host: str = "127.0.0.1",
    port: int = 8080,
    samples_dir: Path = Path("data/samples"),
    gold_dir: Path = Path("data/gold"),
) -> ThreadingHTTPServer:
    """Create a configured ThreadingHTTPServer instance."""
    state = BackfillSimState(samples_dir=samples_dir, gold_dir=gold_dir)
    handler = make_handler(state)
    return ThreadingHTTPServer((host, port), handler)
