"""
scenario.py

Defines different market scenarios.

Initially we support only the Normal Market scenario.
More scenarios will be added later.
"""

from dataclasses import dataclass


@dataclass
class MarketScenario:
    """
    Defines how the market behaves during trade generation.
    """

    name: str

    liquidity_multiplier: float

    dependency_probability: float

    penalty_multiplier: float

    high_priority_ratio: float


NORMAL_MARKET = MarketScenario(
    name="Normal Market",

    liquidity_multiplier=1.0,

    dependency_probability=0.20,

    penalty_multiplier=1.0,

    high_priority_ratio=0.20,
)