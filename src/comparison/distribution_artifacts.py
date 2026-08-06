"""
distribution_artifacts.py

Builds the content for the persisted distribution-experiment
artifacts (ga_vs_random_distribution.csv, distribution_summary.json,
distribution_report.md) from an already-computed
GAVsRandomDistribution plus its summary statistics and
interpretation. This module performs NO simulation, scoring, or LLM
work -- it only formats data that src.comparison.distribution_experiment
/ distribution_stats / distribution_interpretation have already
produced.
"""

import dataclasses
import math
from typing import Any, Dict, List, Optional

from src.comparison.distribution_config import DistributionConfig
from src.comparison.distribution_experiment import (
    GAVsRandomDistribution,
    RandomRunResult,
)
from src.comparison.distribution_interpretation import (
    build_distribution_interpretation,
)
from src.comparison.distribution_stats import (
    DISTRIBUTION_METRICS,
    MetricDistributionSummary,
    build_distribution_summary,
)


# ============================================================
# CSV
# ============================================================

CSV_FIELDNAMES = [
    "run_id",
    "type",
    "random_seed",
    "fitness",
    "settlement_rate",
    "settled_trades",
    "failed_trades",
    "delayed_trades",
    "missed_deadlines",
    "liquidity_shortages",
    "dependency_blocks",
    "peak_cash_usage",
    "cash_buffer",
    "liquidity_ratio",
    "borrowed_cash",
    "total_penalty",
    "market_stress_events",
]


def _metrics_csv_row(
    *,
    run_id: int,
    row_type: str,
    random_seed: Optional[int],
    fitness: float,
    metrics,
) -> Dict[str, Any]:

    return {
        "run_id": run_id,
        "type": row_type,
        "random_seed": random_seed if random_seed is not None else "N/A",
        "fitness": fitness,
        "settlement_rate": metrics.settlement_rate,
        "settled_trades": metrics.settled_trades,
        "failed_trades": metrics.failed_trades,
        "delayed_trades": metrics.delayed_trades,
        "missed_deadlines": metrics.missed_deadlines,
        "liquidity_shortages": metrics.liquidity_shortages,
        "dependency_blocks": metrics.dependency_blocks,
        "peak_cash_usage": metrics.peak_cash_usage,
        "cash_buffer": metrics.cash_buffer,
        "liquidity_ratio": metrics.liquidity_ratio,
        "borrowed_cash": metrics.borrowed_cash,
        "total_penalty": metrics.total_penalty,
        "market_stress_events": metrics.market_stress_events,
    }


def build_distribution_csv_rows(
    distribution: GAVsRandomDistribution,
) -> List[Dict[str, Any]]:
    """
    Row 1 is always the GA result. Rows 2..N+1 are the random
    baselines, in run order (run_id 1..N).
    """

    rows = [
        _metrics_csv_row(
            run_id=0,
            row_type="GA",
            random_seed=None,
            fitness=distribution.ga_chromosome.fitness,
            metrics=distribution.ga_metrics,
        )
    ]

    for run in distribution.random_runs:
        rows.append(
            _metrics_csv_row(
                run_id=run.run_id,
                row_type="RANDOM",
                random_seed=run.random_seed,
                fitness=run.chromosome.fitness,
                metrics=run.metrics,
            )
        )

    return rows


# ============================================================
# EXPERIMENT METADATA
# ============================================================

def build_distribution_metadata(
    *,
    completed_state: Dict[str, Any],
    distribution: GAVsRandomDistribution,
    distribution_config: DistributionConfig,
    run_dir: str,
    timestamp: str,
) -> Dict[str, Any]:

    ga_config = completed_state.get("ga_config")
    scheduler_memory = completed_state.get("scheduler_memory") or {}

    return {
        "timestamp": timestamp,
        "run_directory": run_dir,
        "number_of_trades": len(completed_state.get("trades") or []),
        "ga_configuration": (
            dataclasses.asdict(ga_config) if ga_config is not None else None
        ),
        "num_random_baselines": distribution.num_random_baselines,
        "base_random_seed": distribution.base_random_seed,
        "frozen_market_event_count": distribution.frozen_market_event_count,
        "market_scenario_reused": scheduler_memory.get("market_scenario_reused"),
        "frozen_market_scenario_fingerprint": distribution.ga_scenario_fingerprint,
    }


# ============================================================
# JSON PAYLOAD
# ============================================================

def _summary_to_dict(summary: MetricDistributionSummary) -> Dict[str, Any]:
    return dataclasses.asdict(summary)


def build_distribution_json_payload(
    *,
    completed_state: Dict[str, Any],
    distribution: GAVsRandomDistribution,
    distribution_config: DistributionConfig,
    run_dir: str,
    timestamp: str,
) -> Dict[str, Any]:

    metadata = build_distribution_metadata(
        completed_state=completed_state,
        distribution=distribution,
        distribution_config=distribution_config,
        run_dir=run_dir,
        timestamp=timestamp,
    )

    fairness = distribution.fairness_validation

    fairness_payload = {
        "checks": [
            {
                "name": check.name,
                "passed": check.passed,
                "result": "PASS" if check.passed else "FAIL",
                "detail": check.detail,
            }
            for check in fairness.checks
        ],
        "all_passed": fairness.all_passed,
    }

    summaries = build_distribution_summary(distribution)
    interpretation = build_distribution_interpretation(distribution, summaries)

    return {
        "experiment_metadata": metadata,
        "fairness_validation": fairness_payload,
        "ga_fitness": distribution.ga_chromosome.fitness,
        "distribution_summary": {
            metric_name: _summary_to_dict(summary)
            for metric_name, summary in summaries.items()
        },
        "interpretation": interpretation,
    }


# ============================================================
# MARKDOWN REPORT
# ============================================================

def _format_value(value: Any) -> str:

    if value is None:
        return "N/A"

    if isinstance(value, bool):
        return str(value)

    if isinstance(value, float):
        if math.isinf(value):
            return "inf" if value > 0 else "-inf"
        return f"{value:,.4f}"

    return str(value)


def _trade_order_preview(trade_order: List[str], limit: int = 6) -> str:

    preview = ", ".join(trade_order[:limit])

    if len(trade_order) > limit:
        preview += ", ..."

    return "[" + preview + "]"


def _ranked_rows(distribution: GAVsRandomDistribution) -> List[Dict[str, Any]]:

    entries = [
        {
            "type": "GA",
            "fitness": distribution.ga_chromosome.fitness,
            "trade_order": distribution.ga_chromosome.trade_order,
        }
    ]

    for run in distribution.random_runs:
        entries.append(
            {
                "type": f"RANDOM (run {run.run_id}, seed={run.random_seed})",
                "fitness": run.chromosome.fitness,
                "trade_order": run.chromosome.trade_order,
            }
        )

    entries.sort(key=lambda entry: entry["fitness"], reverse=True)

    for rank, entry in enumerate(entries, start=1):
        entry["rank"] = rank

    return entries


def build_distribution_markdown_report(
    *,
    completed_state: Dict[str, Any],
    distribution: GAVsRandomDistribution,
    distribution_config: DistributionConfig,
    run_dir: str,
    timestamp: str,
) -> str:

    metadata = build_distribution_metadata(
        completed_state=completed_state,
        distribution=distribution,
        distribution_config=distribution_config,
        run_dir=run_dir,
        timestamp=timestamp,
    )

    fairness = distribution.fairness_validation

    summaries = build_distribution_summary(distribution)
    interpretation = build_distribution_interpretation(distribution, summaries)

    fitness_summary = summaries["fitness"]

    lines: List[str] = []

    lines.append("=" * 50)
    lines.append("GA VS RANDOM DISTRIBUTION COMPARISON")
    lines.append("=" * 50)
    lines.append("")

    # --------------------------------------------------------
    # EXPERIMENT CONFIGURATION
    # --------------------------------------------------------
    lines.append("## EXPERIMENT CONFIGURATION")
    lines.append("")
    lines.append(f"- Timestamp: {metadata['timestamp']}")
    lines.append(f"- Number of trades: {metadata['number_of_trades']}")
    lines.append("- GA configuration:")
    for key, value in (metadata["ga_configuration"] or {}).items():
        lines.append(f"  - {key}: {value}")
    lines.append(f"- Number of random baselines: {metadata['num_random_baselines']}")
    lines.append(f"- Base random seed: {metadata['base_random_seed']}")
    lines.append(
        f"- Number of frozen market events: {metadata['frozen_market_event_count']}"
    )
    lines.append(f"- Scenario reused (by GA workflow): {metadata['market_scenario_reused']}")
    lines.append(
        "- Frozen market scenario fingerprint: "
        f"{metadata['frozen_market_scenario_fingerprint']}"
    )
    lines.append("")

    # --------------------------------------------------------
    # FAIRNESS VALIDATION
    # --------------------------------------------------------
    lines.append("## FAIRNESS VALIDATION")
    lines.append("")
    lines.append("| Check | Result | Detail |")
    lines.append("|---|---|---|")
    for check in fairness.checks:
        result = "PASS" if check.passed else "FAIL"
        lines.append(f"| {check.name} | {result} | {check.detail} |")
    lines.append("")
    lines.append(f"**All fairness checks passed: {fairness.all_passed}**")
    lines.append("")

    # --------------------------------------------------------
    # SUMMARY STATISTICS
    # --------------------------------------------------------
    lines.append("## SUMMARY STATISTICS")
    lines.append("")
    lines.append(
        "| Metric | GA | Random Mean | Random Median | Random Std | "
        "Random Min | Random Max | GA Percentile | GA Better Count | "
        "Effect Size |"
    )
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for metric_name in DISTRIBUTION_METRICS:
        summary = summaries[metric_name]
        lines.append(
            f"| {metric_name} "
            f"| {_format_value(summary.ga_value)} "
            f"| {_format_value(summary.random_mean)} "
            f"| {_format_value(summary.random_median)} "
            f"| {_format_value(summary.random_std)} "
            f"| {_format_value(summary.random_min)} "
            f"| {_format_value(summary.random_max)} "
            f"| {summary.ga_percentile:.1f}% "
            f"| {summary.ga_better_count}/{summary.random_count} "
            f"| {_format_value(summary.effect_size)} |"
        )
    lines.append("")
    lines.append(
        "Effect size is a signed z-score, `(GA - random_mean) / "
        "random_std`, flipped in sign for lower-is-better metrics so "
        "that **positive always means GA performed better than the "
        "random-baseline mean**. `N/A` where random_std is zero/undefined "
        "or the GA value is not finite."
    )
    lines.append("")

    # --------------------------------------------------------
    # RANKED TABLE
    # --------------------------------------------------------
    lines.append("## RANKED TABLE")
    lines.append("")
    lines.append("| Rank | Type | Fitness | Trade Ordering |")
    lines.append("|---|---|---|---|")
    for entry in _ranked_rows(distribution):
        lines.append(
            f"| {entry['rank']} "
            f"| {entry['type']} "
            f"| {entry['fitness']:.4f} "
            f"| {_trade_order_preview(entry['trade_order'])} |"
        )
    lines.append("")
    lines.append(
        "Trade orderings above are truncated to the first 6 trade "
        "IDs for readability; full orderings are available in "
        "experiment.log."
    )
    lines.append("")

    # --------------------------------------------------------
    # FITNESS HEADLINE
    # --------------------------------------------------------
    lines.append("## FITNESS: GA VS RANDOM DISTRIBUTION")
    lines.append("")
    lines.append(f"- GA fitness = {fitness_summary.ga_value:.2f}")
    lines.append(
        f"- Random mean = {_format_value(fitness_summary.random_mean)}"
    )
    if fitness_summary.random_mean is not None:
        lines.append(
            f"- Difference (GA - random mean) = "
            f"{fitness_summary.ga_value - fitness_summary.random_mean:+.2f}"
        )
    lines.append(f"- Effect size = {_format_value(fitness_summary.effect_size)}")
    lines.append(
        f"- GA better than {fitness_summary.ga_better_count}/"
        f"{fitness_summary.random_count} random orderings "
        f"({fitness_summary.ga_percentile:.0f}%)"
    )
    lines.append("")

    # --------------------------------------------------------
    # INTERPRETATION
    # --------------------------------------------------------
    lines.append("## INTERPRETATION")
    lines.append("")
    for line in interpretation["headline_lines"]:
        lines.append(f"- {line}")
    lines.append("")
    for metric_name in DISTRIBUTION_METRICS:
        lines.append(f"- {interpretation['metric_sentences'][metric_name]}")
    lines.append("")

    return "\n".join(lines)
