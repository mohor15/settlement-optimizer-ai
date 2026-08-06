"""
persistence.py

Persists the GA-vs-random-baseline comparison experiment to disk as
a unique, timestamped run directory containing:

- comparison_report.md
- comparison_results.json
- comparison_results.csv
- experiment.log

This module only performs I/O (directory creation, stdout/stderr
capture, file writing). All content is built by
src.comparison.artifacts from an already-computed
GAVsRandomComparison -- no simulation, scoring, or GA logic lives
here.

Nothing in this module runs the GA or the random baseline
concurrently: it is called strictly after
run_ga_vs_random_comparison() has already completed sequentially
(see src/comparison/experiment.py), consistent with the FX engine's
global mutable state requiring single-threaded execution.
"""

import csv
import json
import sys
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterator

from src.comparison.artifacts import (
    CSV_FIELDNAMES,
    build_csv_rows,
    build_json_payload,
    build_markdown_report,
)
from src.comparison.config import ComparisonConfig
from src.comparison.experiment import GAVsRandomComparison


DEFAULT_RESULTS_BASE_DIR = "results/ga_vs_random"


# ============================================================
# RUN DIRECTORY
# ============================================================

def create_run_directory(
    base_dir: str = DEFAULT_RESULTS_BASE_DIR,
) -> Path:
    """
    Create results/ga_vs_random/YYYYMMDD_HHMMSS/ and return its path.

    Never overwrites a previous run: if a directory for the current
    second already exists, a numeric suffix is appended instead.
    """

    base = Path(base_dir)
    base.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    candidate = base / timestamp
    suffix = 1

    while candidate.exists():
        candidate = base / f"{timestamp}_{suffix}"
        suffix += 1

    candidate.mkdir(parents=True)

    return candidate


# ============================================================
# STDOUT/STDERR CAPTURE
# ============================================================

class _Tee:
    """Writes to multiple underlying streams at once."""

    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    def isatty(self):
        return False


@contextmanager
def tee_stdio(log_path: Path) -> Iterator[None]:
    """
    Duplicate everything written to stdout/stderr into the file at
    log_path for the duration of the `with` block, while still
    printing normally to the console.
    """

    log_file = open(log_path, "w", encoding="utf-8")

    original_stdout = sys.stdout
    original_stderr = sys.stderr

    sys.stdout = _Tee(original_stdout, log_file)
    sys.stderr = _Tee(original_stderr, log_file)

    try:
        yield
    finally:
        sys.stdout = original_stdout
        sys.stderr = original_stderr
        log_file.close()


# ============================================================
# WRITE ARTIFACTS
# ============================================================

def _write_markdown(
    *,
    completed_state: Dict[str, Any],
    comparison: GAVsRandomComparison,
    comparison_config: ComparisonConfig,
    run_dir: Path,
    timestamp: str,
) -> Path:

    text = build_markdown_report(
        completed_state=completed_state,
        comparison=comparison,
        comparison_config=comparison_config,
        run_dir=str(run_dir),
        timestamp=timestamp,
    )

    path = run_dir / "comparison_report.md"
    path.write_text(text, encoding="utf-8")

    return path


def _write_json(
    *,
    completed_state: Dict[str, Any],
    comparison: GAVsRandomComparison,
    comparison_config: ComparisonConfig,
    run_dir: Path,
    timestamp: str,
) -> Path:

    payload = build_json_payload(
        completed_state=completed_state,
        comparison=comparison,
        comparison_config=comparison_config,
        run_dir=str(run_dir),
        timestamp=timestamp,
    )

    path = run_dir / "comparison_results.json"
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

    return path


def _write_csv(
    *,
    comparison: GAVsRandomComparison,
    run_dir: Path,
) -> Path:

    rows = build_csv_rows(comparison)

    path = run_dir / "comparison_results.csv"

    with open(path, "w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    return path


def write_experiment_outputs(
    *,
    completed_state: Dict[str, Any],
    comparison: GAVsRandomComparison,
    comparison_config: ComparisonConfig,
    run_dir: Path,
) -> Dict[str, Path]:
    """
    Write comparison_report.md, comparison_results.json, and
    comparison_results.csv into run_dir. experiment.log is written
    separately via the tee_stdio() context manager, since it must
    capture the entire run's stdout/stderr, not just the final
    comparison.
    """

    timestamp = datetime.now().isoformat(timespec="seconds")

    markdown_path = _write_markdown(
        completed_state=completed_state,
        comparison=comparison,
        comparison_config=comparison_config,
        run_dir=run_dir,
        timestamp=timestamp,
    )

    json_path = _write_json(
        completed_state=completed_state,
        comparison=comparison,
        comparison_config=comparison_config,
        run_dir=run_dir,
        timestamp=timestamp,
    )

    csv_path = _write_csv(comparison=comparison, run_dir=run_dir)

    return {
        "comparison_report.md": markdown_path,
        "comparison_results.json": json_path,
        "comparison_results.csv": csv_path,
    }
