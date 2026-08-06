"""
scheduler.py

Trade scheduling engine.

The Scheduler is responsible for determining the
execution order of pending trades.

It delegates all business scoring logic to
PriorityRules.

Responsibilities
----------------
- Score pending trades
- Rank trades
- Return execution order

The Scheduler does NOT:
- settle trades
- update liquidity
- update metrics
- modify trade state
"""

from typing import List

from src.data.schemas import Trade
from src.simulation.state import SimulationState
from src.scheduler.priority_rules import PriorityRules


class TradeScheduler:
    """
    Rule-based trade scheduler.
    """

    def __init__(self):

        self.rules = PriorityRules()

    # =====================================================
    # PUBLIC API
    # =====================================================

    def get_execution_order(
        self,
        trades: List[Trade],
        state: SimulationState,
    ) -> List[Trade]:
        """
        Return trades sorted by execution priority.
        """

        return sorted(
            trades,
            key=lambda trade: self.rules.total_score(
                trade,
                state,
            ),
            reverse=True,
        )

    # =====================================================
    # OPTIONAL
    # =====================================================

    def score_trade(
        self,
        trade: Trade,
        state: SimulationState,
    ) -> float:
        """
        Return the computed scheduling score
        for a single trade.
        """

        return self.rules.total_score(
            trade,
            state,
        )