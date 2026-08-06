"""
selection.py

Parent selection strategies for the Genetic Algorithm.

Responsibilities
----------------
- Select parent chromosomes
- Support multiple selection strategies

This module does NOT perform:

- Crossover
- Mutation
- Fitness evaluation
- Simulation
"""

import random
from abc import ABC, abstractmethod

from src.optimization.population import Population
from src.optimization.chromosome import Chromosome


# ==========================================================
# BASE CLASS
# ==========================================================

class SelectionStrategy(ABC):
    """
    Abstract base class for parent selection.
    """

    @abstractmethod
    def select(
        self,
        population: Population,
    ) -> Chromosome:
        """
        Select one parent chromosome.
        """
        pass


# ==========================================================
# TOURNAMENT SELECTION
# ==========================================================

class TournamentSelection(SelectionStrategy):
    """
    Standard tournament selection.

    Randomly samples k chromosomes and returns the
    chromosome with the highest fitness.
    """

    def __init__(
        self,
        tournament_size: int = 3,
    ):
        if tournament_size < 2:
            raise ValueError(
                "Tournament size must be at least 2."
            )

        self.tournament_size = tournament_size

    def select(
        self,
        population: Population,
    ) -> Chromosome:

        contestants = random.sample(
            population.chromosomes,
            self.tournament_size,
        )

        winner = max(
            contestants,
            key=lambda chromosome: chromosome.fitness,
        )

        return winner.copy()


# ==========================================================
# ELITE SELECTION
# ==========================================================

class EliteSelection(SelectionStrategy):
    """
    Always returns the best chromosome.

    Mainly used for elitism.
    """

    def select(
        self,
        population: Population,
    ) -> Chromosome:

        return population.best.copy()


# ==========================================================
# RANDOM SELECTION
# ==========================================================

class RandomSelection(SelectionStrategy):
    """
    Random parent selection.

    Useful for debugging or benchmarking.
    """

    def select(
        self,
        population: Population,
    ) -> Chromosome:

        return random.choice(
            population.chromosomes
        ).copy()