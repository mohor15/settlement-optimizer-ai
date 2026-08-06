"""
visualizer.py

Visualization utilities for settlement simulation and
Genetic Algorithm optimization.

Provides publication-quality plots for simulation metrics,
GA convergence, liquidity, and settlement performance.
"""

from pathlib import Path
from typing import List, Optional

import matplotlib.pyplot as plt

from src.simulation.state import SimulationState


class SimulationVisualizer:
    """
    Creates plots from completed simulation runs.
    """

    def __init__(
        self,
        output_dir: str = "outputs/plots",
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    # =====================================================
    # INTERNAL
    # =====================================================

    def _save(
        self,
        filename: str,
    ) -> None:

        plt.tight_layout()

        plt.savefig(
            self.output_dir / filename,
            dpi=300,
        )

        plt.close()

    # =====================================================
    # SETTLEMENT STATUS
    # =====================================================

    def settlement_summary(
        self,
        state: SimulationState,
    ) -> None:

        metrics = state.metrics

        labels = [
            "Settled",
            "Failed",
            "Delayed",
        ]

        values = [
            metrics.settled_trades,
            metrics.failed_trades,
            metrics.delayed_trades,
        ]

        plt.figure(figsize=(7,5))

        plt.bar(labels, values)

        plt.title("Settlement Outcomes")

        plt.ylabel("Trades")

        self._save("settlement_summary.png")

    # =====================================================
    # CASH FLOW
    # =====================================================

    def cash_flow(
        self,
        state: SimulationState,
    ) -> None:

        ledger = state.ledger

        labels = [
            "Cash In",
            "Cash Out",
            "Borrowed",
        ]

        values = [
            ledger.total_cash_inflow,
            ledger.total_cash_outflow,
            ledger.borrowed_cash,
        ]

        plt.figure(figsize=(7,5))

        plt.bar(labels, values)

        plt.title("Cash Flow")

        plt.ylabel("Amount")

        self._save("cash_flow.png")

    # =====================================================
    # LIQUIDITY
    # =====================================================

    def liquidity(
        self,
        state: SimulationState,
    ) -> None:

        ledger = state.ledger

        labels = [
            "Peak Usage",
            "Peak Borrowing",
        ]

        values = [
            ledger.peak_cash_usage,
            ledger.peak_borrowed_cash,
        ]

        plt.figure(figsize=(7,5))

        plt.bar(labels, values)

        plt.title("Liquidity Usage")

        self._save("liquidity_usage.png")

    # =====================================================
    # PENALTIES
    # =====================================================

    def penalties(
        self,
        state: SimulationState,
    ) -> None:

        metrics = state.metrics

        labels = [
            "Penalty",
            "Borrow Cost",
        ]

        values = [
            metrics.total_penalty,
            metrics.borrowing_cost,
        ]

        plt.figure(figsize=(7,5))

        plt.bar(labels, values)

        plt.title("Financial Costs")

        self._save("financial_costs.png")

    # =====================================================
    # GA CONVERGENCE
    # =====================================================

    def ga_convergence(
        self,
        best_history: List[float],
        average_history: Optional[List[float]] = None,
    ) -> None:

        plt.figure(figsize=(8,5))

        plt.plot(
            best_history,
            label="Best Fitness",
        )

        if average_history is not None:

            plt.plot(
                average_history,
                label="Average Fitness",
            )

        plt.xlabel("Generation")

        plt.ylabel("Fitness")

        plt.title("GA Convergence")

        plt.legend()

        self._save("ga_convergence.png")

    # =====================================================
    # FITNESS DISTRIBUTION
    # =====================================================

    def fitness_distribution(
        self,
        fitness_values: List[float],
    ) -> None:

        plt.figure(figsize=(7,5))

        plt.hist(
            fitness_values,
            bins=20,
        )

        plt.xlabel("Fitness")

        plt.ylabel("Chromosomes")

        plt.title("Population Fitness Distribution")

        self._save("fitness_distribution.png")

    # =====================================================
    # COMPLETE REPORT
    # =====================================================

    def generate_all(
        self,
        state: SimulationState,
        best_history: Optional[List[float]] = None,
        average_history: Optional[List[float]] = None,
        fitness_values: Optional[List[float]] = None,
    ) -> None:

        self.settlement_summary(state)

        self.cash_flow(state)

        self.liquidity(state)

        self.penalties(state)

        if best_history is not None:
            self.ga_convergence(
                best_history,
                average_history,
            )

        if fitness_values is not None:
            self.fitness_distribution(
                fitness_values,
            )