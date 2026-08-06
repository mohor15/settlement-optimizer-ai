"""
simulator.py

Main settlement simulation engine.

The simulator executes trades according to the ordering
provided by the Genetic Algorithm.

Responsibilities
----------------
- Advance simulation time
- Process frozen market events
- Validate dependencies
- Check liquidity
- Execute settlements
- Record events
- Update metrics

The simulator does NOT generate market scenarios.

The market scenario is generated once by the optimization
layer and then reused for every chromosome.

Every simulation run is isolated:

    Same trade templates
        +
    Same frozen market events
        +
    Different execution order
        =
    Fair chromosome comparison
"""

from copy import deepcopy

from src.config.simulation_config import SimulationConfig

from src.data.enums import (
    EventType,
    SettlementStatus,
    TradeType,
)

from src.analytics.metrics_engine import MetricsEngine

from src.simulation.market_event_processor import (
    MarketEventProcessor,
)

from src.simulation.fx_engine import FXEngine

from src.simulation.clock import SimulationClock

from src.simulation.ledger import Ledger

from src.simulation.state import SimulationState

from src.simulation.events import SimulationEvent

from src.simulation.dependency_manager import (
    DependencyManager,
)

from src.simulation.liquidity_manager import (
    LiquidityManager,
)


class SettlementSimulator:

    # =====================================================
    # INITIALIZATION
    # =====================================================

    def __init__(
        self,
        config: SimulationConfig,
        market_events=None,
    ):

        self.config = config

        # -------------------------------------------------
        # CENTRAL SIMULATION STATE
        # -------------------------------------------------

        self.state = SimulationState()

        self.state.clock = (
            SimulationClock.from_config(config)
        )

        self.state.ledger = (
            Ledger.from_config(config)
        )

        # -------------------------------------------------
        # FROZEN MARKET SCENARIO
        # -------------------------------------------------

        # This is the original scenario shared by every
        # chromosome evaluation.
        #
        # It must NEVER be consumed or mutated directly.

        self.state.set_market_events(
            deepcopy(list(market_events or []))
        )

        # -------------------------------------------------
        # DOMAIN COMPONENTS
        # -------------------------------------------------

        self.dependency_manager = (
            DependencyManager()
        )

        self.liquidity_manager = (
            LiquidityManager.from_config(config)
        )

        # Preserve the original configured borrowing rate.
        # Market events may temporarily modify the active rate.

        self.base_borrowing_rate = (
            self.liquidity_manager.borrowing_rate
        )

        self.market_processor = (
            MarketEventProcessor()
        )

        # -------------------------------------------------
        # EXECUTION ORDER
        # -------------------------------------------------

        self.execution_order = []

        # -------------------------------------------------
        # IMMUTABLE TRADE TEMPLATES
        # -------------------------------------------------

        self.trade_templates = {}

        # -------------------------------------------------
        # WORKING EVENT QUEUE
        # -------------------------------------------------

        self.scheduled_events = []

        # -------------------------------------------------
        # ACTIVE MARKET RESTRICTIONS
        # -------------------------------------------------

        self.affected_region = None
        self.affected_custodian = None

        self.block_all_counterparties = False
        self.delay_all_custodians = False

        # -------------------------------------------------
        # REOPTIMIZATION FLAG
        # -------------------------------------------------

        self.need_reoptimization = False

    # =====================================================
    # TRADE LOADING
    # =====================================================

    def load_trades(
        self,
        trades,
    ) -> None:

        """
        Load trades into the simulator.

        Two copies are maintained:

        1. trade_templates
           Fresh immutable templates.

        2. state.trades
           Runtime copies whose lifecycle changes.
        """

        # -------------------------------------------------
        # STORE IMMUTABLE TRADE TEMPLATES
        # -------------------------------------------------

        self.trade_templates = {

            trade.trade_id: deepcopy(trade)

            for trade in trades

        }

        # -------------------------------------------------
        # INITIAL RUNTIME COPIES
        # -------------------------------------------------

        self.state.trades.clear()

        self.state.add_trades(

            [

                deepcopy(trade)

                for trade in trades

            ]

        )

        # -------------------------------------------------
        # EXECUTION ORDER
        # -------------------------------------------------

        self.execution_order = [

            trade.trade_id

            for trade in trades

        ]

        # -------------------------------------------------
        # TOTAL TRADE COUNT
        # -------------------------------------------------

        self.state.metrics.total_trades = (

            len(self.execution_order)

        )

    # =====================================================
    # MAIN SIMULATION
    # =====================================================

    def run(
        self,
    ) -> SimulationState:

        """
        Execute one complete simulation run.
        """

        # -------------------------------------------------
        # RESET RUN-SPECIFIC STATE
        # -------------------------------------------------

        self._reset_runtime_state()

        # -------------------------------------------------
        # MARKET OPEN
        # -------------------------------------------------

        self.state.event_log.add_event(

            SimulationEvent(

                timestamp=self.state.clock.current_time,

                event_type=EventType.MARKET_OPEN,

                message="Market opened.",

            )

        )

        # -------------------------------------------------
        # MAIN SIMULATION LOOP
        # -------------------------------------------------

        while (

            self.state.clock.market_is_open

            or

            self.scheduled_events

        ):

            self._process_current_minute()

            self.state.clock.tick(

                self.config.clock_tick_minutes

            )

        # -------------------------------------------------
        # MARKET CLOSE
        # -------------------------------------------------

        self.state.event_log.add_event(

            SimulationEvent(

                timestamp=self.state.clock.current_time,

                event_type=EventType.MARKET_CLOSE,

                message="Market closed.",

            )

        )

        # -------------------------------------------------
        # FINALIZE
        # -------------------------------------------------

        self._finalize_metrics()

        # -------------------------------------------------
        # ANALYTICAL METRICS
        # -------------------------------------------------

        self.state.analysis_metrics = (

            MetricsEngine.compute(self.state)

        )

        # Keep both simulator and state synchronized.

        self.state.need_reoptimization = (

            self.need_reoptimization

        )

        return self.state

    # =====================================================
    # RUNTIME RESET
    # =====================================================

    def _reset_runtime_state(
        self,
    ) -> None:

        """
        Reset all state that belongs to one simulation run.

        The frozen market scenario and trade templates
        remain unchanged.
        """

        # -------------------------------------------------
        # RESET CORE STATE
        # -------------------------------------------------

        self.state.reset_runtime_state()

        # -------------------------------------------------
        # RESTORE TRADE TEMPLATES
        # -------------------------------------------------

        self.state.trades.clear()

        for trade_id in self.execution_order:

            if trade_id not in self.trade_templates:

                raise RuntimeError(

                    f"Missing trade template "
                    f"for trade '{trade_id}'."

                )

            self.state.add_trade(

                deepcopy(

                    self.trade_templates[trade_id]

                )

            )

        # -------------------------------------------------
        # RESTORE TRADE COUNT
        # -------------------------------------------------

        self.state.metrics.total_trades = (

            len(self.execution_order)

        )

        # -------------------------------------------------
        # RESET MARKET RESTRICTIONS
        # -------------------------------------------------

        self.affected_region = None
        self.affected_custodian = None

        self.block_all_counterparties = False
        self.delay_all_custodians = False

        # -------------------------------------------------
        # RESET REOPTIMIZATION FLAG
        # -------------------------------------------------

        self.need_reoptimization = False
        self.state.need_reoptimization = False

        # -------------------------------------------------
        # RESET LIQUIDITY MANAGER
        # -------------------------------------------------

        self.liquidity_manager.extra_buffer = 0.0

        self.liquidity_manager.borrowing_rate = (

            self.base_borrowing_rate

        )

        # -------------------------------------------------
        # RESET FX STATE
        # -------------------------------------------------

        FXEngine.reset_shocks()

        # -------------------------------------------------
        # CREATE WORKING EVENT QUEUE
        # -------------------------------------------------

        self.scheduled_events = (

            deepcopy(self.state.market_events)

        )

        self.scheduled_events.sort(

            key=lambda event: event.timestamp

        )

    # =====================================================
    # MARKET EVENT PROCESSING
    # =====================================================

    def _process_market_event(
        self,
    ) -> None:

        if not self.config.enable_market_events:

            return

        current_time = (

            self.state.clock.current_time

        )

        # Process all events whose timestamp has arrived.

        while (

            self.scheduled_events

            and

            self.scheduled_events[0].timestamp
            <= current_time

        ):

            event = (

                self.scheduled_events.pop(0)

            )

            print()

            print(">>> Processing market event:")

            print(

                f" Type:      "
                f"{event.event_type.value}"

            )

            print(

                f" Timestamp: "
                f"{event.timestamp}"

            )

            print(

                f" Current:   "
                f"{current_time}"

            )

            print(

                f" Severity:  "
                f"{event.severity:.2f}"

            )

            # -------------------------------------------------
            # APPLY EVENT
            # -------------------------------------------------

            self.market_processor.process(

                event,

                self,

            )

            # -------------------------------------------------
            # RECORD EVENT
            # -------------------------------------------------

            self.state.event_log.add_market_event(

                event

            )

            # -------------------------------------------------
            # REOPTIMIZATION TRIGGER
            # -------------------------------------------------

            self._check_reoptimization_trigger(

                event.event_type

            )

            # -------------------------------------------------
            # OUTPUT
            # -------------------------------------------------

            self._print_market_event(event)

            # -------------------------------------------------
            # SPECIAL EVENT OUTPUT
            # -------------------------------------------------

            if (

                event.event_type
                == EventType.MARKET_RECOVERY

            ):

                print()

                print(

                    ">>> Market recovered."

                )

                print(

                    ">>> Delayed trades will "
                    "automatically retry."

                )

            elif (

                event.event_type
                == EventType.LIQUIDITY_INJECTION

            ):

                print()

                print(

                    ">>> Liquidity conditions improved."

                )

                print(

                    ">>> Settlement engine can "
                    "resume normal funding."

                )

    # =====================================================
    # REOPTIMIZATION TRIGGERS
    # =====================================================

    def _check_reoptimization_trigger(
        self,
        event_type: EventType,
    ) -> None:

        disruptive_events = {

            EventType.MARKET_STRESS,

            EventType.CUSTODIAN_OUTAGE,

            EventType.FX_DELAY,

            EventType.FX_SHOCK,

            EventType.MARKET_SHOCK,

            EventType.COUNTERPARTY_FAILURE,

            EventType.CUSTODIAN_DELAY,

            EventType.NETWORK_DELAY,

        }

        if event_type in disruptive_events:

            self.need_reoptimization = True

            self.state.need_reoptimization = True

    # =====================================================
    # MARKET EVENT OUTPUT
    # =====================================================

    def _print_market_event(
        self,
        event,
    ) -> None:

        print()

        print("=" * 60)

        print("MARKET EVENT")

        print(event.event_type.value)

        description = getattr(

            event,

            "description",

            getattr(

                event,

                "message",

                "Market event processed."

            )

        )

        print(description)

        print(

            f"Severity : "
            f"{event.severity:.2f}"

        )

        print("=" * 60)

    # =====================================================
    # CURRENT TIME PROCESSING
    # =====================================================

    def _process_current_minute(
        self,
    ) -> None:

        # -------------------------------------------------
        # MARKET EVENTS FIRST
        # -------------------------------------------------

        self._process_market_event()

        # -------------------------------------------------
        # NOTHING LEFT TO SETTLE
        # -------------------------------------------------

        if self.state.pending_count == 0:

            return

        current_time = (

            self.state.clock.current_time

        )

        # -------------------------------------------------
        # ATTEMPT ALL TRADES IN GA ORDER
        # -------------------------------------------------

        for trade_id in self.execution_order:

            trade = (

                self.state.get_trade(trade_id)

            )

            # Skip completed trades.

            if trade.status in {

                SettlementStatus.SETTLED,

                SettlementStatus.FAILED,

            }:

                continue

            self._attempt_settlement(trade)

    # =====================================================
    # SETTLEMENT ATTEMPT
    # =====================================================

    def _attempt_settlement(
        self,
        trade,
    ) -> None:

        # -------------------------------------------------
        # COMPLETED TRADE
        # -------------------------------------------------

        if trade.status in {

            SettlementStatus.SETTLED,

            SettlementStatus.FAILED,

        }:

            return

        # -------------------------------------------------
        # MARKET STRESS
        # -------------------------------------------------

        if (

            self.affected_region is not None

            and

            trade.region == self.affected_region

        ):

            self._delay_trade(

                trade,

                f"Market stress in {trade.region}.",

            )

            return

        # -------------------------------------------------
        # CUSTODIAN OUTAGE
        # -------------------------------------------------

        if (

            self.affected_custodian is not None

            and

            trade.custodian
            == self.affected_custodian

        ):

            self._delay_trade(

                trade,

                f"{trade.custodian} unavailable.",

            )

            return

        # -------------------------------------------------
        # DEADLINE
        # -------------------------------------------------

        if self.state.clock.has_passed_deadline(

            trade.deadline

        ):

            self._fail_trade(

                trade,

                "Missed deadline.",

                EventType.FAILED,

            )

            return

        # -------------------------------------------------
        # DEPENDENCY CHECK
        # -------------------------------------------------

        if not self.dependency_manager.can_settle(

            trade,

            self.state,

        ):

            self.state.metrics.dependency_blocks += 1

            return

        # -------------------------------------------------
        # LIQUIDITY CHECK
        # -------------------------------------------------

        decision = (

            self.liquidity_manager.evaluate(

                trade,

                self.state.ledger,

            )

        )

        # -------------------------------------------------
        # BORROWING TOO EXPENSIVE
        # -------------------------------------------------

        if (

            decision.borrowed

            and

            decision.borrowing_cost
            > trade.penalty * 0.6

        ):

            self._delay_trade(

                trade,

                "Borrowing too expensive.",

            )

            return

        # -------------------------------------------------
        # LIQUIDITY UNAVAILABLE
        # -------------------------------------------------

        if not decision.can_settle:

            self.state.metrics.liquidity_shortages += 1

            self._delay_trade(

                trade,

                decision.reason,

                EventType.LIQUIDITY_SHORTAGE,

            )

            return

        # -------------------------------------------------
        # APPLY BORROWING
        # -------------------------------------------------

        if decision.borrowed:

            self.state.ledger.borrow(

                amount=decision.borrow_amount,

                interest_rate=(

                    self.liquidity_manager.borrowing_rate

                ),

            )

        # -------------------------------------------------
        # FX CONVERSION
        # -------------------------------------------------

        usd_amount = FXEngine.to_usd(

            amount=trade.amount,

            currency=trade.currency,

        )

        # -------------------------------------------------
        # CASH MOVEMENT
        # -------------------------------------------------

        if trade.trade_type == TradeType.BUY:

            self.state.ledger.debit_cash(

                usd_amount

            )

        else:

            self.state.ledger.credit_cash(

                usd_amount

            )

        # -------------------------------------------------
        # SETTLEMENT LIFECYCLE
        # -------------------------------------------------

        trade.status = SettlementStatus.SETTLED

        trade.settled_at = (

            self.state.clock.current_time

        )

        trade.failure_reason = ""

        self.state.metrics.settled_trades += 1

        # -------------------------------------------------
        # BORROWING METRICS
        # -------------------------------------------------

        if decision.borrowed:

            self.state.metrics.borrowed_cash += (

                decision.borrow_amount

            )

            self.state.metrics.borrowing_cost += (

                decision.borrowing_cost

            )

            self.state.event_log.add_event(

                SimulationEvent(

                    timestamp=(

                        self.state.clock.current_time

                    ),

                    event_type=EventType.BORROWED,

                    trade_id=trade.trade_id,

                    message="Borrowed liquidity.",

                    metadata={

                        "borrow_amount": (

                            decision.borrow_amount

                        ),

                        "borrowing_cost": (

                            decision.borrowing_cost

                        ),

                    },

                )

            )

    # =====================================================
    # DELAY TRADE
    # =====================================================

    def _delay_trade(
        self,
        trade,
        reason: str,
        event_type: EventType = EventType.DELAYED,
    ) -> None:

        """
        Delay a trade.

        A trade is counted as delayed only once.
        """

        # -------------------------------------------------
        # FIRST DELAY
        # -------------------------------------------------

        if trade.status != SettlementStatus.DELAYED:

            trade.status = SettlementStatus.DELAYED

            trade.failure_reason = reason

            self.state.metrics.delayed_trades += 1

            self.state.event_log.add_event(

                SimulationEvent(

                    timestamp=(

                        self.state.clock.current_time

                    ),

                    event_type=event_type,

                    trade_id=trade.trade_id,

                    message=reason,

                )

            )

            return

        # -------------------------------------------------
        # REASON CHANGED
        # -------------------------------------------------

        if trade.failure_reason != reason:

            trade.failure_reason = reason

            self.state.event_log.add_event(

                SimulationEvent(

                    timestamp=(

                        self.state.clock.current_time

                    ),

                    event_type=event_type,

                    trade_id=trade.trade_id,

                    message=reason,

                )

            )

    # =====================================================
    # FAIL TRADE
    # =====================================================

    def _fail_trade(
        self,
        trade,
        reason: str,
        event_type: EventType = EventType.FAILED,
    ) -> None:

        if trade.status == SettlementStatus.FAILED:

            return

        trade.status = SettlementStatus.FAILED

        trade.failure_reason = reason

        self.state.metrics.failed_trades += 1

        self.state.metrics.total_penalty += (

            trade.penalty

        )

        self.state.event_log.add_event(

            SimulationEvent(

                timestamp=(

                    self.state.clock.current_time

                ),

                event_type=event_type,

                trade_id=trade.trade_id,

                message=reason,

            )

        )

    # =====================================================
    # FINAL METRICS
    # =====================================================

    def _finalize_metrics(
        self,
    ) -> None:

        """
        Final reconciliation at market close.

        Any trade that is not settled becomes failed.
        """

        for trade_id in self.execution_order:

            trade = (

                self.state.get_trade(trade_id)

            )

            if trade.status in {

                SettlementStatus.SETTLED,

                SettlementStatus.FAILED,

            }:

                continue

            self._fail_trade(

                trade,

                reason=(

                    "Market closed before settlement."

                ),

                event_type=EventType.FAILED,

            )

        self._validate_final_state()

    # =====================================================
    # FINAL STATE VALIDATION
    # =====================================================

    def _validate_final_state(
        self,
    ) -> None:

        settled = 0
        failed = 0
        unresolved = 0

        for trade_id in self.execution_order:

            trade = (

                self.state.get_trade(trade_id)

            )

            if trade.status == SettlementStatus.SETTLED:

                settled += 1

            elif trade.status == SettlementStatus.FAILED:

                failed += 1

            else:

                unresolved += 1

        total = (

            settled

            + failed

            + unresolved

        )

        if total != len(self.execution_order):

            raise RuntimeError(

                "Settlement reconciliation failed."

            )

        if unresolved != 0:

            raise RuntimeError(

                "Simulation ended with unresolved trades."

            )