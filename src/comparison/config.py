"""
config.py

Configuration for the isolated GA-vs-random-baseline comparison
experiment.

This is intentionally small. It does not duplicate SimulationConfig
or GAConfig -- those are reused as-is from the completed workflow
state. This dataclass only controls the comparison layer itself.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class ComparisonConfig:

    # Seed for the dedicated random.Random instance used to shuffle
    # the baseline trade order. Configurable so the baseline is
    # reproducible across runs.
    random_seed: int = 2026

    # Whether to additionally run the existing RiskRules/LiquidityRules
    # deterministic rule engines against both GA and random metrics.
    include_rule_analysis: bool = True

    # Optional path to also write the human-readable report to disk.
    output_path: Optional[str] = None

    verbose: bool = True
