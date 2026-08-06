"""
src.comparison

Isolated GA-vs-random-order comparison experiment.

This package is entirely additive: it imports and reuses existing,
battle-tested components (FitnessEvaluator, RiskRules,
LiquidityRules) and never modifies, wraps, or monkeypatches the
production workflow. Nothing in this package imports GAEngine.
"""

from src.comparison.config import ComparisonConfig
from src.comparison.distribution_config import DistributionConfig
from src.comparison.distribution_experiment import (
    GAVsRandomDistribution,
    run_ga_vs_random_distribution,
)
from src.comparison.experiment import (
    GAVsRandomComparison,
    run_ga_vs_random_comparison,
)
from src.comparison.persistence import create_run_directory, write_experiment_outputs
from src.comparison.report import print_comparison_report

__all__ = [
    "ComparisonConfig",
    "GAVsRandomComparison",
    "run_ga_vs_random_comparison",
    "print_comparison_report",
    "create_run_directory",
    "write_experiment_outputs",
    "DistributionConfig",
    "GAVsRandomDistribution",
    "run_ga_vs_random_distribution",
]
