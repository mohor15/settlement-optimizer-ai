"""
crossover.py

Crossover operators for the Genetic Algorithm.

Responsibilities
----------------
- Combine two parent chromosomes
- Produce valid offspring chromosomes

This module does NOT perform:

- Selection
- Mutation
- Fitness evaluation
- Simulation
"""

import random
from abc import ABC, abstractmethod

from src.optimization.chromosome import Chromosome


# ==========================================================
# BASE CLASS
# ==========================================================

class CrossoverStrategy(ABC):
    """
    Abstract base class for crossover strategies.
    """

    @abstractmethod
    def crossover(
        self,
        parent1: Chromosome,
        parent2: Chromosome,
    ) -> Chromosome:
        """
        Produce one child chromosome.
        """
        pass


# ==========================================================
# ORDERED CROSSOVER (OX)
# ==========================================================

class OrderedCrossover(CrossoverStrategy):
    """
    Ordered Crossover (OX).

    Preserves relative ordering while ensuring that every
    trade appears exactly once.
    """

    def crossover(
        self,
        parent1: Chromosome,
        parent2: Chromosome,
    ) -> Chromosome:

        size = parent1.size

        # Random crossover points
        start, end = sorted(
            random.sample(range(size), 2)
        )

        child = [None] * size

        # ---------------------------------------------
        # Copy middle segment from Parent 1
        # ---------------------------------------------
        child[start:end + 1] = (
            parent1.trade_order[start:end + 1]
        )

        # ---------------------------------------------
        # Fill remaining positions using Parent 2
        # ---------------------------------------------
        parent2_index = 0

        for child_index in range(size):

            if child[child_index] is not None:
                continue

            while (
                parent2.trade_order[parent2_index]
                in child
            ):
                parent2_index += 1

            child[child_index] = (
                parent2.trade_order[parent2_index]
            )

        return Chromosome(
            trade_order=child
        )