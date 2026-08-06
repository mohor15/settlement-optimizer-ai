"""
chromosome.py

Represents one candidate solution (chromosome) for the
Genetic Algorithm.

Besides the overall fitness, the chromosome now stores
individual optimization objectives.

This enables true multi-objective optimization while
remaining fully backward compatible with the GA.
"""

from dataclasses import dataclass
from typing import List
import random


@dataclass(slots=True)
class Chromosome:
    """
    Represents one settlement schedule.
    """

    # --------------------------------------------------
    # Trade Ordering
    # --------------------------------------------------

    trade_order: List[str]

    # --------------------------------------------------
    # Overall Fitness
    # --------------------------------------------------

    fitness: float = 0.0

    generation: int = 0

    # --------------------------------------------------
    # Individual Objective Scores
    # --------------------------------------------------

    settlement_score: float = 0.0

    liquidity_score: float = 0.0

    risk_score: float = 0.0

    penalty_score: float = 0.0

    borrowing_score: float = 0.0

    dependency_score: float = 0.0

    # =====================================================
    # COPY
    # =====================================================

    def copy(self) -> "Chromosome":

        return Chromosome(

            trade_order=self.trade_order.copy(),

            fitness=self.fitness,

            generation=self.generation,

            settlement_score=self.settlement_score,

            liquidity_score=self.liquidity_score,

            risk_score=self.risk_score,

            penalty_score=self.penalty_score,

            borrowing_score=self.borrowing_score,

            dependency_score=self.dependency_score,
        )

    # =====================================================
    # RANDOMIZATION
    # =====================================================

    def shuffle(self):

        random.shuffle(self.trade_order)

    # =====================================================
    # INFO
    # =====================================================

    @property
    def size(self):

        return len(self.trade_order)

    # =====================================================
    # SORTING
    # =====================================================

    def __lt__(self, other):

        return self.fitness < other.fitness

    # =====================================================
    # STRING
    # =====================================================

    def __repr__(self):

        preview = ", ".join(self.trade_order[:5])

        if self.size > 5:
            preview += ", ..."

        return (

            f"Chromosome("

            f"fitness={self.fitness:.2f}, "

            f"settlement={self.settlement_score:.2f}, "

            f"liquidity={self.liquidity_score:.2f}, "

            f"risk={self.risk_score:.2f}, "

            f"generation={self.generation}, "

            f"trades=[{preview}]"

            f")"

        )