"""Simple config loader and structured logger helpers."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from src.utils.models import SimulationPolicy


def setup_logger(name: str = "backfillsim", level: str = "INFO") -> logging.Logger:
    """Configure a clean stdout logger without duplicating handlers."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s")
        )
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    return logger


def load_policy_overrides(path: Path | None = None) -> SimulationPolicy:
    """Load default SimulationPolicy (optionally parsed from a simple key: value YAML subset)."""
    if path is None or not path.exists():
        return SimulationPolicy()

    parsed: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        parsed[key.strip()] = value.strip()

    defaults = SimulationPolicy()
    return SimulationPolicy(
        workers=int(parsed.get("workers", defaults.workers)),
        worker_memory_gb=float(parsed.get("worker_memory_gb", defaults.worker_memory_gb)),
        max_wave_gb=float(parsed.get("max_wave_gb", defaults.max_wave_gb)),
        max_partitions_warn=int(parsed.get("max_partitions_warn", defaults.max_partitions_warn)),
        max_partitions_nogo=int(parsed.get("max_partitions_nogo", defaults.max_partitions_nogo)),
        max_cost_warn_usd=float(parsed.get("max_cost_warn_usd", defaults.max_cost_warn_usd)),
        max_cost_nogo_usd=float(parsed.get("max_cost_nogo_usd", defaults.max_cost_nogo_usd)),
        retry_probability=float(parsed.get("retry_probability", defaults.retry_probability)),
        spot_discount=float(parsed.get("spot_discount", defaults.spot_discount)),
        read_throughput_gb_per_sec=float(
            parsed.get("read_throughput_gb_per_sec", defaults.read_throughput_gb_per_sec)
        ),
    )
