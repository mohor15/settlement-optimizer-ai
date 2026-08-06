"""
validator.py

Business rule validation for the settlement simulation.

The SettlementValidator determines whether a trade is
eligible for settlement from a business-rule perspective.

Responsibilities
----------------
- Validate dependencies
- Validate settlement deadline
- Validate trade lifecycle state

The validator NEVER performs liquidity checks.
Liquidity decisions belong exclusively to the
LiquidityManager.
"""

from src.data.enums import SettlementStatus
from src.data.schemas import Trade
from src.simulation.state import SimulationState


class SettlementValidator:
    """
    Encapsulates business rule validation.

    This class does NOT make settlement decisions.
    It only validates whether a trade is eligible
    from a business-rule perspective.
    """

    def __init__(
        self,
        state: SimulationState,
    ):
        self.state = state

    # =====================================================
    # DEPENDENCY VALIDATION
    # =====================================================

    def dependencies_satisfied(
        self,
        trade: Trade,
    ) -> bool:
        """
        Return True if every dependency has
        already settled.
        """

        for dependency in trade.dependencies:

            if dependency not in self.state.settled_trade_ids:
                return False

        return True

    # =====================================================
    # DEADLINE VALIDATION
    # =====================================================

    def deadline_valid(
        self,
        trade: Trade,
    ) -> bool:
        """
        Return True if the trade deadline
        has not yet passed.
        """

        return not self.state.clock.has_passed_deadline(
            trade.deadline
        )

    # =====================================================
    # STATUS VALIDATION
    # =====================================================

    def status_valid(
        self,
        trade: Trade,
    ) -> bool:
        """
        Only pending trades may settle.
        """

        return trade.status == SettlementStatus.PENDING

    # =====================================================
    # COMPLETE VALIDATION
    # =====================================================

    def validate(
        self,
        trade: Trade,
    ) -> tuple[bool, str]:
        """
        Validate whether a trade satisfies
        all business rules.

        Returns
        -------
        tuple[bool, str]
            (is_valid, reason)
        """

        if not self.status_valid(trade):

            return (
                False,
                "Trade is not pending.",
            )

        if not self.dependencies_satisfied(trade):

            return (
                False,
                "Dependencies not satisfied.",
            )

        if not self.deadline_valid(trade):

            return (
                False,
                "Settlement deadline exceeded.",
            )

        return (
            True,
            "OK",
        )