"""
population.py

Represents a population of chromosomes used by the
Genetic Algorithm.

Responsibilities
----------------
- Create the initial population
- Store chromosomes
- Provide helper methods

This module does NOT perform:

- Fitness evaluation
- Selection
- Crossover
- Mutation
"""

import random
from dataclasses import dataclass, field
from typing import List

from src.optimization.chromosome import Chromosome


@dataclass(slots=True)
class Population:
    """
    Represents one GA population.
    """

    chromosomes: List[Chromosome] = field(
        default_factory=list
    )

    # =====================================================
    # POPULATION CREATION
    # =====================================================

    @classmethod
    def initialize(
        cls,
        trade_ids: List[str],
        population_size: int,
        random_seed: int = 42,
    ) -> "Population":
        """
        Create an initial random population.

        Parameters
        ----------
        trade_ids
            List of trade IDs.

        population_size
            Number of chromosomes.

        random_seed
            Seed for reproducibility.
        """

        random.seed(random_seed)

        chromosomes = []

        for _ in range(population_size):

            ordering = trade_ids.copy()

            random.shuffle(ordering)

            chromosomes.append(
                Chromosome(
                    trade_order=ordering
                )
            )

        return cls(chromosomes)

    # =====================================================
    # MANAGEMENT
    # =====================================================

    def add(
        self,
        chromosome: Chromosome,
    ) -> None:
        """
        Add a chromosome.
        """

        self.chromosomes.append(
            chromosome
        )

    def extend(
        self,
        chromosomes: List[Chromosome],
    ) -> None:
        """
        Add multiple chromosomes.
        """

        self.chromosomes.extend(
            chromosomes
        )

    def clear(self) -> None:
        """
        Remove every chromosome.
        """

        self.chromosomes.clear()

    # =====================================================
    # BEST / WORST
    # =====================================================

    @property
    def best(self) -> Chromosome:
        """
        Highest-fitness chromosome.
        """

        return max(
            self.chromosomes,
            key=lambda c: c.fitness,
        )

    @property
    def worst(self) -> Chromosome:
        """
        Lowest-fitness chromosome.
        """

        return min(
            self.chromosomes,
            key=lambda c: c.fitness,
        )

    @property
    def average_fitness(self) -> float:
        """
        Average population fitness.
        """

        if not self.chromosomes:
            return 0.0

        return (
            sum(
                c.fitness
                for c in self.chromosomes
            )
            / len(self.chromosomes)
        )

    # =====================================================
    # ITERATION
    # =====================================================

    def __len__(self) -> int:

        return len(self.chromosomes)

    def __iter__(self):

        return iter(self.chromosomes)

    def __getitem__(
        self,
        index: int,
    ) -> Chromosome:

        return self.chromosomes[index]

    # =====================================================
    # REPRESENTATION
    # =====================================================

    def __repr__(self) -> str:

        return (
            f"Population("
            f"size={len(self)}, "
            f"best_fitness={self.best.fitness:.2f}"
            f")"
            if self.chromosomes
            else "Population(size=0)"
        )