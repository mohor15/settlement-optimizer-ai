"""
distribution_config.py

Configuration for the GA-vs-many-random-baselines distribution
experiment. Kept entirely separate from ComparisonConfig (used by
the existing, unmodified single-random-baseline comparison in
src/comparison/config.py) so nothing about that already-working
experiment is touched.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class DistributionConfig:

    # Number of independent random trade orderings to evaluate under
    # the identical frozen market scenario.
    num_random_baselines: int = 30

    # Base seed for the random orderings. Run i (1-indexed) uses
    # seed = base_random_seed + (i - 1), so every run is reproducible
    # and no two runs within one experiment share a seed.
    base_random_seed: int = 2026

    include_rule_analysis: bool = True

    output_path: Optional[str] = None

    verbose: bool = True
