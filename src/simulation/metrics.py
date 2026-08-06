"""
metrics.py

Defines the raw summary metrics produced by one settlement
simulation run.

SimulationMetrics is the primary internal metrics object
consumed by:

- Genetic Algorithm
- Agentic AI
- Dashboards
- Reports
- MetricsEngine
"""

from dataclasses import dataclass


@dataclass(slots=True)
class SimulationMetrics:
    """
    Raw summary statistics for one simulation run.

    This object stores simulation-level counters and
    financial aggregates.

    Derived percentages and analytical views are computed
    separately by MetricsEngine.
    """

    # =====================================================
    # TRADE VOLUME
    # =====================================================

    total_trades: int = 0

    settled_trades: int = 0

    failed_trades: int = 0

    delayed_trades: int = 0

    # =====================================================
    # FINANCIAL METRICS
    # =====================================================

    total_penalty: float = 0.0

    borrowed_cash: float = 0.0

    borrowing_cost: float = 0.0

    # =====================================================
    # LIQUIDITY METRICS
    # =====================================================

    peak_cash_usage: float = 0.0

    peak_borrowed_cash: float = 0.0

    total_cash_inflow: float = 0.0

    total_cash_outflow: float = 0.0

    # =====================================================
    # TIME METRICS
    # =====================================================

    missed_deadlines: int = 0

    average_settlement_time: float = 0.0

    average_delay: float = 0.0

    # =====================================================
    # CONSTRAINT METRICS
    # =====================================================

    liquidity_shortages: int = 0

    dependency_blocks: int = 0

    unresolved_dependency_blocks: int = 0

    # =====================================================
    # DERIVED METRICS
    # =====================================================

    @property
    def settlement_rate(self) -> float:
        """
        Percentage of trades that settled successfully.
        """

        if self.total_trades == 0:
            return 0.0

        return (
            self.settled_trades
            / self.total_trades
        ) * 100.0

    # -----------------------------------------------------

    @property
    def failure_rate(self) -> float:
        """
        Percentage of trades that failed.
        """

        if self.total_trades == 0:
            return 0.0

        return (
            self.failed_trades
            / self.total_trades
        ) * 100.0

    # -----------------------------------------------------

    @property
    def delay_rate(self) -> float:
        """
        Percentage of trades that were delayed.
        """

        if self.total_trades == 0:
            return 0.0

        return (
            self.delayed_trades
            / self.total_trades
        ) * 100.0

    # -----------------------------------------------------

    @property
    def average_penalty(self) -> float:
        """
        Average penalty per failed trade.
        """

        if self.failed_trades == 0:
            return 0.0

        return (
            self.total_penalty
            / self.failed_trades
        )

    # -----------------------------------------------------

    @property
    def average_borrowing_cost(self) -> float:
        """
        Average borrowing cost relative to borrowed cash.
        """

        if self.borrowed_cash == 0:
            return 0.0

        return (
            self.borrowing_cost
            / self.borrowed_cash
        )

    # =====================================================
    # DEBUG SUMMARY
    # =====================================================

    def summary(self) -> None:
        """
        Print a formatted summary of the simulation.
        """

        print("=" * 70)
        print("SETTLEMENT SIMULATION SUMMARY")
        print("=" * 70)

        print("\nTRADE VOLUME")
        print("-" * 70)

        print(
            f"Total Trades           : "
            f"{self.total_trades}"
        )

        print(
            f"Settled Trades         : "
            f"{self.settled_trades}"
        )

        print(
            f"Failed Trades          : "
            f"{self.failed_trades}"
        )

        print(
            f"Delayed Trades         : "
            f"{self.delayed_trades}"
        )

        print("\nSUCCESS METRICS")
        print("-" * 70)

        print(
            f"Settlement Rate        : "
            f"{self.settlement_rate:.2f}%"
        )

        print(
            f"Failure Rate           : "
            f"{self.failure_rate:.2f}%"
        )

        print(
            f"Delay Rate             : "
            f"{self.delay_rate:.2f}%"
        )

        print("\nFINANCIAL METRICS")
        print("-" * 70)

        print(
            f"Penalty Cost           : "
            f"${self.total_penalty:,.2f}"
        )

        print(
            f"Borrowed Cash          : "
            f"${self.borrowed_cash:,.2f}"
        )

        print(
            f"Borrowing Cost         : "
            f"${self.borrowing_cost:,.2f}"
        )

        print("\nLIQUIDITY")
        print("-" * 70)

        print(
            f"Peak Cash Usage        : "
            f"${self.peak_cash_usage:,.2f}"
        )

        print(
            f"Peak Borrowing         : "
            f"${self.peak_borrowed_cash:,.2f}"
        )

        print(
            f"Cash Inflow            : "
            f"${self.total_cash_inflow:,.2f}"
        )

        print(
            f"Cash Outflow           : "
            f"${self.total_cash_outflow:,.2f}"
        )

        print("\nTIME")
        print("-" * 70)

        print(
            f"Missed Deadlines       : "
            f"{self.missed_deadlines}"
        )

        print(
            f"Average Settlement Time: "
            f"{self.average_settlement_time:.2f} min"
        )

        print(
            f"Average Delay          : "
            f"{self.average_delay:.2f} min"
        )

        print("\nCONSTRAINTS")
        print("-" * 70)

        print(
            f"Liquidity Shortages    : "
            f"{self.liquidity_shortages}"
        )

        print(
            f"Dependency Blocks      : "
            f"{self.dependency_blocks}"
        )

        print(
            f"Unresolved Dependency  : "
            f"{self.unresolved_dependency_blocks}"
        )

        print("=" * 70)