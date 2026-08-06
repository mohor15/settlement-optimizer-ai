"""
distribution_persistence.py

Persists the GA-vs-many-random-baselines distribution experiment to
disk as a unique, timestamped run directory containing:

- ga_vs_random_distribution.csv
- distribution_summary.json
- distribution_report.md
- fitness_distribution.png
- liquidity_ratio_distribution.png
- peak_cash_usage_distribution.png
- dependency_blocks_distribution.png
- cash_buffer_distribution.png
- experiment.log

Directory creation and stdout/stderr capture are reused as-is from
src.comparison.persistence (create_run_directory / tee_stdio) -- that
module is not modified. This file only adds the distribution-specific
CSV/JSON/Markdown/plot writers.
"""

import csv
import json
from pathlib import Path
from typing import Any, Dict

from src.comparison.distribution_artifacts import (
    CSV_FIELDNAMES,
    build_distribution_csv_rows,
    build_distribution_json_payload,
    build_distribution_markdown_report,
)
from src.comparison.distribution_config import DistributionConfig
from src.comparison.distribution_experiment import GAVsRandomDistribution
from src.comparison.distribution_plots import write_distribution_plots
from src.comparison.persistence import create_run_directory, tee_stdio


def _write_markdown(
    *,
    completed_state: Dict[str, Any],
    distribution: GAVsRandomDistribution,
    distribution_config: DistributionConfig,
    run_dir: Path,
    timestamp: str,
) -> Path:

    text = build_distribution_markdown_report(
        completed_state=completed_state,
        distribution=distribution,
        distribution_config=distribution_config,
        run_dir=str(run_dir),
        timestamp=timestamp,
    )

    path = run_dir / "distribution_report.md"
    path.write_text(text, encoding="utf-8")

    return path


def _write_json(
    *,
    completed_state: Dict[str, Any],
    distribution: GAVsRandomDistribution,
    distribution_config: DistributionConfig,
    run_dir: Path,
    timestamp: str,
) -> Path:

    payload = build_distribution_json_payload(
        completed_state=completed_state,
        distribution=distribution,
        distribution_config=distribution_config,
        run_dir=str(run_dir),
        timestamp=timestamp,
    )

    path = run_dir / "distribution_summary.json"
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

    return path


def _write_csv(
    *,
    distribution: GAVsRandomDistribution,
    run_dir: Path,
) -> Path:

    rows = build_distribution_csv_rows(distribution)

    path = run_dir / "ga_vs_random_distribution.csv"

    with open(path, "w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    return path


def write_distribution_outputs(
    *,
    completed_state: Dict[str, Any],
    distribution: GAVsRandomDistribution,
    distribution_config: DistributionConfig,
    run_dir: Path,
    timestamp: str,
) -> Dict[str, Path]:
    """
    Write ga_vs_random_distribution.csv, distribution_summary.json,
    distribution_report.md, and all five histogram PNGs into run_dir.
    experiment.log is written separately via tee_stdio().
    """

    written: Dict[str, Path] = {}

    written["ga_vs_random_distribution.csv"] = _write_csv(
        distribution=distribution,
        run_dir=run_dir,
    )

    written["distribution_summary.json"] = _write_json(
        completed_state=completed_state,
        distribution=distribution,
        distribution_config=distribution_config,
        run_dir=run_dir,
        timestamp=timestamp,
    )

    written["distribution_report.md"] = _write_markdown(
        completed_state=completed_state,
        distribution=distribution,
        distribution_config=distribution_config,
        run_dir=run_dir,
        timestamp=timestamp,
    )

    written.update(write_distribution_plots(distribution, run_dir))

    return written


__all__ = [
    "create_run_directory",
    "tee_stdio",
    "write_distribution_outputs",
]
