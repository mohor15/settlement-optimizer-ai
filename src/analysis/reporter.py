"""
reporter.py

Generates human-readable reports from settlement simulations.

Responsibilities
----------------
- Print simulation summary
- Print ledger summary
- Print settlement statistics
- Print top failed trades
- Print event statistics

This module contains NO simulation logic.
"""

from collections import Counter

from src.simulation.state import SimulationState
from src.data.enums import SettlementStatus


class SimulationReporter:
    """
    Generates reports from a completed simulation.
    """

    def __init__(
        self,
        state: SimulationState,
    ):
        self.state = state

    # =====================================================
    # PUBLIC REPORT
    # =====================================================

    def generate_report(
        self,
    ) -> None:

        print("\n" + "=" * 80)
        print("SETTLEMENT SIMULATION REPORT")
        print("=" * 80)

        self._trade_summary()

        self._financial_summary()

        self._event_summary()

        self._failed_trade_summary()

        print("=" * 80)

    # =====================================================
    # TRADE SUMMARY
    # =====================================================

    def _trade_summary(
        self,
    ) -> None:

        metrics = self.state.metrics

        print("\nTRADE SUMMARY")
        print("-" * 80)

        print(f"Total Trades          : {metrics.total_trades}")
        print(f"Settled               : {metrics.settled_trades}")
        print(f"Failed                : {metrics.failed_trades}")
        print(f"Delayed               : {metrics.delayed_trades}")

        print(
            f"Settlement Rate       : "
            f"{metrics.settlement_rate:.2f}%"
        )

    # =====================================================
    # FINANCIAL SUMMARY
    # =====================================================

    def _financial_summary(
        self,
    ) -> None:

        ledger = self.state.ledger

        print("\nFINANCIAL SUMMARY")
        print("-" * 80)

        print(
            f"Available Cash        : "
            f"${ledger.available_cash:,.2f}"
        )

        print(
            f"Borrowed Cash         : "
            f"${ledger.borrowed_cash:,.2f}"
        )

        print(
            f"Borrowing Cost        : "
            f"${ledger.borrowing_cost:,.2f}"
        )

        print(
            f"Peak Cash Usage       : "
            f"${ledger.peak_cash_usage:,.2f}"
        )

        print(
            f"Peak Borrowing        : "
            f"${ledger.peak_borrowed_cash:,.2f}"
        )

    # =====================================================
    # EVENT SUMMARY
    # =====================================================

    def _event_summary(
        self,
    ) -> None:

        print("\nEVENT SUMMARY")
        print("-" * 80)

        counter = Counter(
            event.event_type.value
            for event in self.state.event_log
        )

        for event_type, count in sorted(counter.items()):

            print(
                f"{event_type:<25} {count}"
            )

    # =====================================================
    # FAILED TRADES
    # =====================================================

    def _failed_trade_summary(
        self,
    ) -> None:

        failed = [

            trade

            for trade in self.state.trades.values()

            if trade.status
            == SettlementStatus.FAILED
        ]

        if not failed:

            print("\nFAILED TRADES")
            print("-" * 80)
            print("None")

            return

        print("\nFAILED TRADES")
        print("-" * 80)

        for trade in failed[:10]:

            print(
                f"{trade.trade_id:<10}"
                f"{trade.failure_reason}"
            )