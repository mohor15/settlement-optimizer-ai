"""
priority_rules.py

Scoring rules used by the settlement scheduler.

Every pending trade receives a priority score.

Higher score
    ↓
Higher execution priority.

The scheduler itself never contains business rules.
All scoring logic lives here.
"""

from src.data.schemas import Trade
from src.data.enums import (
    Priority,
    TradeType,
)
from src.simulation.state import SimulationState


class PriorityRules:
    """
    Computes scheduling scores for trades.
    """

    # =====================================================
    # INDIVIDUAL SCORES
    # =====================================================

    @staticmethod
    def priority_score(
        trade: Trade,
    ) -> float:
        """
        Business priority score.
        """

        mapping = {
            Priority.HIGH: 100,
            Priority.MEDIUM: 60,
            Priority.LOW: 20,
        }

        return mapping[trade.priority]

    # -----------------------------------------------------

    @staticmethod
    def deadline_score(
        trade: Trade,
    ) -> float:
        """
        Earlier deadlines receive higher scores.

        Deadlines are in minutes after market open.
        """

        return max(
            0,
            480 - trade.deadline,
        )

    # -----------------------------------------------------

    @staticmethod
    def penalty_score(
        trade: Trade,
    ) -> float:
        """
        Normalize penalty.

        Caps contribution at 100.
        """

        return min(
            trade.penalty / 1000,
            100,
        )

    # -----------------------------------------------------

    @staticmethod
    def amount_score(
        trade: Trade,
    ) -> float:
        """
        Slight preference for larger trades.
        """

        return min(
            trade.amount / 1_000_000,
            50,
        )

    # -----------------------------------------------------

    @staticmethod
    def liquidity_score(
        trade: Trade,
    ) -> float:
        """
        SELL trades generate liquidity.

        Give them a bonus.
        """

        if trade.trade_type == TradeType.SELL:
            return 30

        return 0

    # -----------------------------------------------------

    @staticmethod
    def dependency_score(
        trade: Trade,
        state: SimulationState,
    ) -> float:
        """
        Reward trades whose dependencies
        have already been satisfied.
        """

        if not trade.dependencies:
            return 20

        settled = state.settled_trade_ids

        satisfied = sum(
            dep in settled
            for dep in trade.dependencies
        )

        return (
            satisfied
            / len(trade.dependencies)
        ) * 20

    # =====================================================
    # FINAL SCORE
    # =====================================================

    @classmethod
    def total_score(
        cls,
        trade: Trade,
        state: SimulationState,
    ) -> float:
        """
        Compute the overall scheduling score.
        """

        return (

            cls.priority_score(trade)

            + cls.deadline_score(trade)

            + cls.penalty_score(trade)

            + cls.amount_score(trade)

            + cls.liquidity_score(trade)

            + cls.dependency_score(
                trade,
                state,
            )

        )