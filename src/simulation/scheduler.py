"""
scheduler.py

Responsible for selecting the order in which trades are
considered for settlement.

The Scheduler does NOT settle trades.

It simply produces an ordered sequence of trades.

Later, the Genetic Algorithm will replace or augment
this scheduler with optimized schedules.
"""

from enum import Enum
from typing import List

from src.data.schemas import Trade
from src.data.enums import Priority


class SchedulingStrategy(Enum):
    """
    Supported scheduling strategies.
    """

    FIFO = "FIFO"

    PRIORITY = "PRIORITY"

    EARLIEST_DEADLINE = "EARLIEST_DEADLINE"


class Scheduler:
    """
    Produces an ordered list of trades according to a
    scheduling strategy.
    """

    def __init__(
        self,
        strategy: SchedulingStrategy = SchedulingStrategy.FIFO,
    ):
        self.strategy = strategy

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------

    def schedule(
        self,
        trades: List[Trade],
    ) -> List[Trade]:
        """
        Return a new ordered list of trades.

        The original list is never modified.
        """

        if self.strategy == SchedulingStrategy.FIFO:
            return self._fifo(trades)

        if self.strategy == SchedulingStrategy.PRIORITY:
            return self._priority(trades)

        if self.strategy == SchedulingStrategy.EARLIEST_DEADLINE:
            return self._earliest_deadline(trades)

        raise ValueError(
            f"Unknown scheduling strategy: {self.strategy}"
        )

    # --------------------------------------------------
    # Scheduling Strategies
    # --------------------------------------------------

    def _fifo(
        self,
        trades: List[Trade],
    ) -> List[Trade]:
        """
        First-In First-Out.

        Assumes trades are already in arrival order.
        """

        return list(trades)

    def _priority(
        self,
        trades: List[Trade],
    ) -> List[Trade]:
        """
        Highest business priority first.

        HIGH > MEDIUM > LOW
        """

        priority_rank = {
            Priority.HIGH: 3,
            Priority.MEDIUM: 2,
            Priority.LOW: 1,
        }

        return sorted(
            trades,
            key=lambda trade: (
                -priority_rank[trade.priority],
                trade.deadline,
            ),
        )

    def _earliest_deadline(
        self,
        trades: List[Trade],
    ) -> List[Trade]:
        """
        Earliest Deadline First (EDF).
        """

        return sorted(
            trades,
            key=lambda trade: trade.deadline,
        )