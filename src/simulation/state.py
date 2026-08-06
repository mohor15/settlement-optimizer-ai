"""
state.py

Central simulation state.

SimulationState is the single source of truth for one
settlement simulation run.

The market scenario is frozen so that:

Same market scenario
+
Different chromosome/order
=
Fair GA fitness comparison.
"""

from copy import deepcopy

from dataclasses import dataclass, field

from typing import Dict, List

from src.data.schemas import Trade

from src.data.enums import SettlementStatus

from src.simulation.clock import SimulationClock

from src.simulation.ledger import Ledger

from src.simulation.metrics import SimulationMetrics

from src.simulation.events import EventLog


@dataclass(slots=True)
class SimulationState:

    # =====================================================
    # TRADES
    # =====================================================

    trades: Dict[str, Trade] = field(

        default_factory=dict

    )

    # =====================================================
    # CORE COMPONENTS
    # =====================================================

    clock: SimulationClock = field(

        default_factory=SimulationClock

    )

    ledger: Ledger = field(

        default_factory=Ledger

    )

    metrics: SimulationMetrics = field(

        default_factory=SimulationMetrics

    )

    analysis_metrics: object | None = None

    # =====================================================
    # REOPTIMIZATION
    # =====================================================

    need_reoptimization: bool = False

    # =====================================================
    # EVENT LOG
    # =====================================================

    event_log: EventLog = field(

        default_factory=EventLog

    )

    # =====================================================
    # FROZEN MARKET SCENARIO
    # =====================================================

    market_events: list = field(

        default_factory=list

    )

    # =====================================================
    # TRADE MANAGEMENT
    # =====================================================

    def add_trade(

        self,

        trade: Trade,

    ) -> None:

        self.trades[

            trade.trade_id

        ] = trade

    def add_trades(

        self,

        trades: List[Trade],

    ) -> None:

        for trade in trades:

            self.add_trade(

                trade

            )

    def get_trade(

        self,

        trade_id: str,

    ) -> Trade:

        if trade_id not in self.trades:

            raise KeyError(

                f"Trade '{trade_id}' does not exist."

            )

        return self.trades[

            trade_id

        ]

    # =====================================================
    # STATUS VIEWS
    # =====================================================

    @property

    def pending_trades(self):

        return [

            trade

            for trade in self.trades.values()

            if trade.status in {

                SettlementStatus.PENDING,

                SettlementStatus.DELAYED,

            }

        ]

    @property

    def settled_trades(self):

        return [

            trade

            for trade in self.trades.values()

            if (

                trade.status

                == SettlementStatus.SETTLED

            )

        ]

    @property

    def settled_trade_ids(self):

        return {

            trade.trade_id

            for trade in self.settled_trades

        }

    @property

    def failed_trades(self):

        return [

            trade

            for trade in self.trades.values()

            if (

                trade.status

                == SettlementStatus.FAILED

            )

        ]

    @property

    def delayed_trades(self):

        return [

            trade

            for trade in self.trades.values()

            if (

                trade.status

                == SettlementStatus.DELAYED

            )

        ]

    # =====================================================
    # COUNTERS
    # =====================================================

    @property

    def total_trades(self):

        return len(

            self.trades

        )

    @property

    def settled_count(self):

        return len(

            self.settled_trades

        )

    @property

    def failed_count(self):

        return len(

            self.failed_trades

        )

    @property

    def pending_count(self):

        return len(

            self.pending_trades

        )

    @property

    def delayed_count(self):

        return len(

            self.delayed_trades

        )

    # =====================================================
    # MARKET SCENARIO
    # =====================================================

    def set_market_events(

        self,

        market_events,

    ) -> None:

        self.market_events = deepcopy(

            list(market_events or [])

        )

    # =====================================================
    # RESET
    # =====================================================

    def reset_runtime_state(

        self,

    ):

        """
        Reset runtime state before a new simulation run.

        The frozen market scenario is preserved.
        """

        self.trades.clear()

        self.analysis_metrics = None

        self.event_log.clear()

        self.metrics = (

            SimulationMetrics()

        )

        self.clock.reset()

        self.need_reoptimization = False

        # IMPORTANT:
        #
        # self.market_events is intentionally
        # NOT cleared.
        #
        # It is the frozen scenario reused
        # by every chromosome evaluation.