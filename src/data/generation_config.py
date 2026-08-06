"""
generation_config.py

Configuration object used by the TradeGenerator.

Instead of passing many individual parameters to the generator,
all generation settings are stored in a single dataclass.

This keeps experiments reproducible and makes the code easier
to extend as new simulation parameters are introduced.
"""

from dataclasses import dataclass


@dataclass
class GenerationConfig:
    """
    Configuration parameters for synthetic trade generation.
    """

    # Number of trades to generate.
    num_trades: int = 50

    # Probability that a trade depends on previous trades.
    dependency_probability: float = 0.20

    # Maximum number of dependencies for a trade.
    max_dependencies: int = 3

    # Random seed for reproducibility.
    random_seed: int = 42