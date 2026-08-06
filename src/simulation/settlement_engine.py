"""
settlement_engine.py

Executes settlement for individual trades.

The SettlementEngine assumes that:

- Scheduling has already been performed.
- Dependencies have already been validated.
- Liquidity has already been approved.

Its responsibility is to execute settlement,
update the simulation state, and record outcomes.
"""

from src.data.enums import (
    TradeType,
    SettlementStatus,
    EventType,
)

from src.data.schemas import Trade
from src.simulation.state import SimulationState
from src.simulation.liquidity_manager import LiquidityDecision


class SettlementEngine:
    """
    Executes individual trade settlements.
    """

    # =====================================================
    # PUBLIC API
    # =====================================================

    def settle_trade(
        self,
        trade: Trade,
        decision: LiquidityDecision,
        state: SimulationState,
    ) -> None:
        """
        Execute a successful settlement.
        """

        ledger = state.ledger
        clock = state.clock
        metrics = state.metrics

        # -----------------------------------------
        # Cash Movement
        # -----------------------------------------

        if trade.trade_type == TradeType.BUY:

            ledger.debit_cash(trade.amount)

        else:

            ledger.credit_cash(trade.amount)

        # -----------------------------------------
        # Trade Status
        # -----------------------------------------

        trade.status = SettlementStatus.SETTLED

        trade.settled_at = clock.current_time

        trade.failure_reason = ""

        # -----------------------------------------
        # Metrics
        # -----------------------------------------

        metrics.settled_trades += 1

        metrics.borrowed_cash = ledger.borrowed_cash

        metrics.borrowing_cost = ledger.borrowing_cost

        metrics.peak_cash_usage = ledger.peak_cash_usage

        metrics.peak_borrowed_cash = ledger.peak_borrowed_cash

        metrics.total_cash_inflow = ledger.total_cash_inflow

        metrics.total_cash_outflow = ledger.total_cash_outflow

        # -----------------------------------------
        # Event
        # -----------------------------------------

        state.event_log.create_event(

            timestamp=clock.current_time,

            event_type=EventType.SETTLED,

            trade_id=trade.trade_id,

            message="Trade settled successfully.",

            borrowed=decision.borrowed,

            borrow_amount=decision.borrow_amount,

            borrowing_cost=decision.borrowing_cost,

            available_cash=ledger.available_cash,
        )

    # =====================================================
    # FAILURE
    # =====================================================

    def fail_trade(
        self,
        trade: Trade,
        reason: str,
        state: SimulationState,
    ) -> None:
        """
        Record a failed settlement.
        """

        metrics = state.metrics

        trade.status = SettlementStatus.FAILED

        trade.failure_reason = reason

        metrics.failed_trades += 1

        metrics.total_penalty += trade.penalty

        state.event_log.create_event(

            timestamp=state.clock.current_time,

            event_type=EventType.SETTLEMENT_FAILED,

            trade_id=trade.trade_id,

            message=reason,

            penalty=trade.penalty,
        )

    # =====================================================
    # DELAY
    # =====================================================

    def delay_trade(
        self,
        trade: Trade,
        reason: str,
        state: SimulationState,
    ) -> None:
        """
        Mark a trade as delayed.
        """

        trade.status = SettlementStatus.DELAYED

        metrics = state.metrics

        metrics.delayed_trades += 1

        state.event_log.create_event(

            timestamp=state.clock.current_time,

            event_type=EventType.DELAYED,

            trade_id=trade.trade_id,

            message=reason,
        )