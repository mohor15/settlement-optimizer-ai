"""
mutation.py

Mutation operators for the Genetic Algorithm.

Responsibilities
----------------
- Mutate chromosomes
- Maintain valid trade schedules

This module does NOT perform:

- Selection
- Crossover
- Fitness evaluation
- Simulation
"""

import random
from abc import ABC, abstractmethod

from src.optimization.chromosome import Chromosome


# ==========================================================
# BASE CLASS
# ==========================================================

class MutationStrategy(ABC):
    """
    Abstract base class for mutation strategies.
    """

    @abstractmethod
    def mutate(
        self,
        chromosome: Chromosome,
    ) -> None:
        """
        Mutate the chromosome in-place.
        """
        pass


# ==========================================================
# SWAP MUTATION
# ==========================================================

class SwapMutation(MutationStrategy):
    """
    Swap Mutation.

    Randomly exchanges two trades in the schedule.

    Example

    Before

    T1 T2 T3 T4 T5

    After

    T1 T4 T3 T2 T5
    """

    def __init__(
        self,
        mutation_rate: float = 0.10,
    ):
        if not (0.0 <= mutation_rate <= 1.0):
            raise ValueError(
                "Mutation rate must be between 0 and 1."
            )

        self.mutation_rate = mutation_rate

    # ------------------------------------------------------

    def mutate(
        self,
        chromosome: Chromosome,
    ) -> None:

        # Skip mutation
        if random.random() > self.mutation_rate:
            return

        size = chromosome.size

        if size < 2:
            return

        i, j = random.sample(
            range(size),
            2,
        )

        chromosome.trade_order[i], chromosome.trade_order[j] = (
            chromosome.trade_order[j],
            chromosome.trade_order[i],
        )