"""
distribution_stats.py

Deterministic summary statistics for the GA-vs-many-random-baselines
distribution experiment. Every number here is computed directly from
the fitness/metrics values already produced by
src.comparison.distribution_experiment -- nothing is estimated,
assumed, or LLM-generated.
"""

import math
import statistics
from dataclasses import dataclass
from typing import Dict, List, Optional

from src.comparison.distribution_experiment import GAVsRandomDistribution
from src.comparison.metrics_comparison import LOWER_IS_BETTER


# Metrics reported in distribution_summary.json / distribution_report.md.
# "fitness" is handled specially (it lives on the Chromosome, not on
# SettlementMetrics).
DISTRIBUTION_METRICS = [
    "fitness",
    "peak_cash_usage",
    "cash_buffer",
    "liquidity_ratio",
    "dependency_blocks",
    "borrowed_cash",
    "total_penalty",
]


@dataclass(slots=True)
class MetricDistributionSummary:

    metric_name: str

    ga_value: float

    random_count: int

    random_mean: Optional[float]

    random_median: Optional[float]

    random_std: Optional[float]

    random_min: Optional[float]

    random_max: Optional[float]

    excluded_infinite_count: int

    ga_better_count: int

    ga_percentile: float

    # Signed so that POSITIVE always means "GA better than the
    # random-baseline mean", regardless of whether the metric is
    # lower-is-better or higher-is-better.
    effect_size: Optional[float]


def _ga_beats(metric_name: str, ga_value: float, random_value: float) -> bool:

    if metric_name in LOWER_IS_BETTER:
        return ga_value < random_value

    return ga_value > random_value


def _extract_values(distribution: GAVsRandomDistribution, metric_name: str):

    if metric_name == "fitness":
        ga_value = float(distribution.ga_chromosome.fitness)
        random_values = [
            float(run.chromosome.fitness) for run in distribution.random_runs
        ]
    else:
        ga_value = float(getattr(distribution.ga_metrics, metric_name))
        random_values = [
            float(getattr(run.metrics, metric_name))
            for run in distribution.random_runs
        ]

    return ga_value, random_values


def summarize_metric(
    distribution: GAVsRandomDistribution,
    metric_name: str,
) -> MetricDistributionSummary:

    ga_value, random_values = _extract_values(distribution, metric_name)

    random_count = len(random_values)

    ga_better_count = sum(
        1
        for value in random_values
        if _ga_beats(metric_name, ga_value, value)
    )

    ga_percentile = (
        (ga_better_count / random_count) * 100.0 if random_count else 0.0
    )

    finite_values = [value for value in random_values if math.isfinite(value)]
    excluded_infinite_count = random_count - len(finite_values)

    if finite_values:
        random_mean = statistics.mean(finite_values)
        random_median = statistics.median(finite_values)
        random_std = (
            statistics.stdev(finite_values) if len(finite_values) > 1 else 0.0
        )
        random_min = min(finite_values)
        random_max = max(finite_values)
    else:
        random_mean = random_median = random_std = random_min = random_max = None

    effect_size = None

    if (
        random_mean is not None
        and random_std not in (None, 0.0)
        and math.isfinite(ga_value)
    ):
        raw_z = (ga_value - random_mean) / random_std
        # Flip sign for lower-is-better metrics so positive always
        # means "GA better than the random-baseline mean".
        effect_size = -raw_z if metric_name in LOWER_IS_BETTER else raw_z

    return MetricDistributionSummary(
        metric_name=metric_name,
        ga_value=ga_value,
        random_count=random_count,
        random_mean=random_mean,
        random_median=random_median,
        random_std=random_std,
        random_min=random_min,
        random_max=random_max,
        excluded_infinite_count=excluded_infinite_count,
        ga_better_count=ga_better_count,
        ga_percentile=ga_percentile,
        effect_size=effect_size,
    )


def build_distribution_summary(
    distribution: GAVsRandomDistribution,
) -> Dict[str, MetricDistributionSummary]:

    return {
        metric_name: summarize_metric(distribution, metric_name)
        for metric_name in DISTRIBUTION_METRICS
    }
