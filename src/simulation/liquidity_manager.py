"""
liquidity_manager.py

Responsible for liquidity decisions.

The LiquidityManager decides whether a trade can be
settled using:

1. Existing cash
2. Borrowed cash
3. Borrowing policy
4. Market stress conditions
"""

from dataclasses import dataclass

from src.simulation.fx_engine import FXEngine
from src.config.simulation_config import SimulationConfig
from src.data.schemas import Trade
from src.data.enums import TradeType
from src.simulation.ledger import Ledger


# =====================================================
# DECISION OBJECT
# =====================================================

@dataclass(slots=True)
class LiquidityDecision:

    can_settle: bool

    borrowed: bool

    borrow_amount: float

    borrowing_cost: float

    reason: str


# =====================================================
# LIQUIDITY MANAGER
# =====================================================

class LiquidityManager:

    def __init__(

        self,

        borrowing_rate: float = 0.0006,

        borrowing_enabled: bool = True,

    ):

        self.base_borrowing_rate = (

            borrowing_rate

        )

        self.borrowing_rate = (

            borrowing_rate

        )

        self.borrowing_enabled = (

            borrowing_enabled

        )

        # Additional funding required because
        # of market stress.

        self.extra_buffer = 0.0

        # Maximum percentage of current cash
        # that may be borrowed.

        self.max_borrow_multiplier = 0.75

    # =================================================
    # CONSTRUCTION
    # =================================================

    @classmethod
    def from_config(

        cls,

        config: SimulationConfig,

    ):

        return cls(

            borrowing_rate=(

                config.borrowing_rate

            ),

            borrowing_enabled=(

                config.borrowing_enabled

            ),

        )

    # =================================================
    # MAIN DECISION
    # =================================================

    def evaluate(

        self,

        trade: Trade,

        ledger: Ledger,

    ) -> LiquidityDecision:

        required_cash = self.required_cash(

            trade

        )

        available_cash = (

            ledger.available_cash

        )

        # ------------------------------------------------
        # ENOUGH LIQUIDITY
        # ------------------------------------------------

        if available_cash >= required_cash:

            return LiquidityDecision(

                can_settle=True,

                borrowed=False,

                borrow_amount=0.0,

                borrowing_cost=0.0,

                reason=(

                    "Sufficient liquidity."

                ),

            )

        # ------------------------------------------------
        # BORROWING DISABLED
        # ------------------------------------------------

        if not self.borrowing_enabled:

            return LiquidityDecision(

                can_settle=False,

                borrowed=False,

                borrow_amount=0.0,

                borrowing_cost=0.0,

                reason=(

                    "Borrowing disabled."

                ),

            )

        # ------------------------------------------------
        # FUNDING GAP
        # ------------------------------------------------

        shortfall = (

            required_cash

            - available_cash

        )

        borrowing_cost = (

            self.calculate_borrowing_cost(

                shortfall

            )

        )

        # ------------------------------------------------
        # HARD BORROWING CAP
        # ------------------------------------------------

        max_borrow = max(

            5_000_000.0,

            available_cash

            * self.max_borrow_multiplier,

        )

        if shortfall > max_borrow:

            return LiquidityDecision(

                can_settle=False,

                borrowed=False,

                borrow_amount=0.0,

                borrowing_cost=borrowing_cost,

                reason=(

                    "Borrowing limit exceeded."

                ),

            )

        # ------------------------------------------------
        # BORROWING POLICY
        # ------------------------------------------------

        if not self.should_borrow(

            trade,

            shortfall,

            borrowing_cost,

        ):

            return LiquidityDecision(

                can_settle=False,

                borrowed=False,

                borrow_amount=0.0,

                borrowing_cost=borrowing_cost,

                reason=(

                    "Borrowing policy rejected funding."

                ),

            )

        # ------------------------------------------------
        # EXECUTE BORROWING
        # ------------------------------------------------

        

        return LiquidityDecision(

            can_settle=True,

            borrowed=True,

            borrow_amount=shortfall,

            borrowing_cost=borrowing_cost,

            reason=(

                "Borrowing approved."

            ),

        )

    # =================================================
    # BORROWING POLICY
    # =================================================

    def should_borrow(

        self,

        trade: Trade,

        shortfall: float,

        borrowing_cost: float,

    ) -> bool:

        # ------------------------------------------------
        # SEVERE STRESS
        # ------------------------------------------------
        usd_trade_amount = FXEngine.to_usd(amount=trade.amount, currency=trade.currency)
        

        if self.extra_buffer >= 0.35:

            if shortfall > trade.amount * 0.20:

                return False

            if borrowing_cost > trade.penalty * 0.50:

                return False

        # ------------------------------------------------
        # MODERATE STRESS
        # ------------------------------------------------

        elif self.extra_buffer >= 0.15:

            if shortfall > trade.amount * 0.30:

                return False

            if borrowing_cost > trade.penalty * 0.65:

                return False

        # ------------------------------------------------
        # NORMAL MARKET
        # ------------------------------------------------

        else:

            if (

                borrowing_cost

                > trade.penalty * 0.85

            ):

                return False

        return True

    # =================================================
    # REQUIRED CASH
    # =================================================

    def required_cash(

        self,

        trade: Trade,

    ) -> float:

        # SELL trades generate liquidity.

        if trade.trade_type == TradeType.SELL:

            return 0.0

        usd_amount = FXEngine.to_usd(

            amount=trade.amount,

            currency=trade.currency,

        )

        return usd_amount * (

            1.0 + self.extra_buffer

        )

    # =================================================
    # BORROWING COST
    # =================================================

    def calculate_borrowing_cost(

        self,

        amount: float,

    ) -> float:

        if amount < 0:

            raise ValueError(

                "Borrow amount cannot be negative."

            )

        return (

            amount

            * self.borrowing_rate

        )

    # =================================================
    # RESET
    # =================================================

    def reset_market_conditions(self):

        self.extra_buffer = 0.0

        self.borrowing_rate = (

            self.base_borrowing_rate

        )