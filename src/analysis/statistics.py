"""
statistics.py

Utility functions for computing statistics from a completed
settlement simulation.

Unlike reporter.py, this module returns structured data
instead of printing reports.
"""

from typing import Dict

from src.simulation.state import SimulationState


class Statistics:
    """
    Computes statistics from a completed simulation.
    """

    @staticmethod
    def trade_statistics(
        state: SimulationState,
    ) -> Dict[str, float]:
        """
        Basic trade statistics.
        """

        metrics = state.metrics

        return {
            "total_trades": metrics.total_trades,
            "settled_trades": metrics.settled_trades,
            "failed_trades": metrics.failed_trades,
            "delayed_trades": metrics.delayed_trades,
            "settlement_rate": metrics.settlement_rate,
            "failure_rate": metrics.failure_rate,
        }

    @staticmethod
    def liquidity_statistics(
        state: SimulationState,
    ) -> Dict[str, float]:
        """
        Liquidity-related statistics.
        """

        ledger = state.ledger

        return {
            "initial_cash": ledger.initial_cash,
            "available_cash": ledger.available_cash,
            "borrowed_cash": ledger.borrowed_cash,
            "borrowing_cost": ledger.borrowing_cost,
            "peak_cash_usage": ledger.peak_cash_usage,
            "peak_borrowed_cash": ledger.peak_borrowed_cash,
            "cash_inflow": ledger.total_cash_inflow,
            "cash_outflow": ledger.total_cash_outflow,
            "net_cash_position": ledger.net_cash_position,
        }

    @staticmethod
    def penalty_statistics(
        state: SimulationState,
    ) -> Dict[str, float]:
        """
        Penalty-related statistics.
        """

        metrics = state.metrics

        return {
            "total_penalty": metrics.total_penalty,
            "average_penalty": metrics.average_penalty,
            "missed_deadlines": metrics.missed_deadlines,
        }

    @staticmethod
    def constraint_statistics(
        state: SimulationState,
    ) -> Dict[str, float]:
        """
        Constraint-related statistics.
        """

        metrics = state.metrics

        return {
            "dependency_blocks": metrics.dependency_blocks,
            "liquidity_shortages": metrics.liquidity_shortages,
        }

    @staticmethod
    def full_summary(
        state: SimulationState,
    ) -> Dict:
        """
        Return every available statistic.
        """

        return {
            "trades": Statistics.trade_statistics(state),
            "liquidity": Statistics.liquidity_statistics(state),
            "penalties": Statistics.penalty_statistics(state),
            "constraints": Statistics.constraint_statistics(state),
        }