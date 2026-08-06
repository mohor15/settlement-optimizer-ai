"""
ledger.py

Represents the financial ledger used during settlement.

Responsibilities:

- Track available cash
- Track borrowing
- Track borrowing cost
- Track cumulative cash inflow
- Track cumulative cash outflow
- Track peak liquidity usage

The Ledger does not know whether trades settled.
Trade lifecycle is handled by SimulationState.
"""

from dataclasses import dataclass, field

from src.config.simulation_config import SimulationConfig


@dataclass(slots=True)
class Ledger:

    # =====================================================
    # INITIAL STATE
    # =====================================================

    initial_cash: float = 35_000_000.0

    available_cash: float = field(

        init=False

    )

    # =====================================================
    # BORROWING
    # =====================================================

    borrowed_cash: float = 0.0

    borrowing_cost: float = 0.0

    # =====================================================
    # CASH FLOW
    # =====================================================

    total_cash_inflow: float = 0.0

    total_cash_outflow: float = 0.0

    # =====================================================
    # PEAK STATISTICS
    # =====================================================

    peak_cash_usage: float = 0.0

    peak_borrowed_cash: float = 0.0

    # =====================================================
    # INITIALIZATION
    # =====================================================

    def __post_init__(self):

        if self.initial_cash < 0:

            raise ValueError(

                "Initial cash cannot be negative."

            )

        self.available_cash = (

            self.initial_cash

        )

    # =====================================================
    # INTERNAL HELPERS
    # =====================================================

    def _update_peak_usage(self):

        cash_used = max(

            0.0,

            self.initial_cash

            - self.available_cash

        )

        self.peak_cash_usage = max(

            self.peak_cash_usage,

            cash_used,

        )

    # -----------------------------------------------------

    def _update_peak_borrowing(self):

        self.peak_borrowed_cash = max(

            self.peak_borrowed_cash,

            self.borrowed_cash,

        )

    # =====================================================
    # CASH OPERATIONS
    # =====================================================

    def debit_cash(

        self,

        amount: float,

    ) -> None:

        if amount < 0:

            raise ValueError(

                "Debit amount cannot be negative."

            )

        if amount > self.available_cash:

            raise ValueError(

                "Insufficient available cash."

            )

        self.available_cash -= amount

        self.total_cash_outflow += amount

        self._update_peak_usage()

    # -----------------------------------------------------

    def credit_cash(

        self,

        amount: float,

    ) -> None:

        if amount < 0:

            raise ValueError(

                "Credit amount cannot be negative."

            )

        self.available_cash += amount

        self.total_cash_inflow += amount

    # =====================================================
    # BORROWING
    # =====================================================

    def borrow(

        self,

        amount: float,

        interest_rate: float = 0.0006,

    ) -> None:

        if amount <= 0:

            raise ValueError(

                "Borrow amount must be positive."

            )

        if interest_rate < 0:

            raise ValueError(

                "Interest rate cannot be negative."

            )

        self.borrowed_cash += amount

        self.available_cash += amount

        self.borrowing_cost += (

            amount

            * interest_rate

        )

        self._update_peak_borrowing()

    # =====================================================
    # REPAYMENT
    # =====================================================

    def repay(

        self,

        amount: float,

    ) -> None:

        if amount <= 0:

            raise ValueError(

                "Repayment amount must be positive."

            )

        repayment = min(

            amount,

            self.borrowed_cash,

        )

        if repayment > self.available_cash:

            raise ValueError(

                "Insufficient cash for repayment."

            )

        self.borrowed_cash -= repayment

        self.available_cash -= repayment

    # =====================================================
    # DERIVED METRICS
    # =====================================================

    @property
    def net_cash_position(self):

        return (

            self.available_cash

            - self.borrowed_cash

        )

    # -----------------------------------------------------

    @property
    def total_cash_used(self):

        return max(

            0.0,

            self.initial_cash

            - self.available_cash

        )

    # =====================================================
    # CONFIG CONSTRUCTION
    # =====================================================

    @classmethod
    def from_config(

        cls,

        config: SimulationConfig,

    ) -> "Ledger":

        return cls(

            initial_cash=(

                config.initial_cash

            )

        )