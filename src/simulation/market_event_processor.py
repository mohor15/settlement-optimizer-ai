"""
market_event_processor.py

Applies frozen market events to the simulator.

Market events:

- Do not generate new randomness.
- Are deterministic once generated.
- Modify simulation conditions.
"""

from src.data.enums import (

    EventType,

    SettlementStatus,

)

from src.simulation.fx_engine import FXEngine


class MarketEventProcessor:

    def process(

        self,

        event,

        simulator,

    ) -> None:

        ledger = (

            simulator.state.ledger

        )

        # =================================================
        # MARKET STRESS
        # =================================================

        if (

            event.event_type

            == EventType.MARKET_STRESS

        ):

            region = (

                event.metadata.get(

                    "region"

                )

            )

            if region is None:

                raise ValueError(

                    "Market stress event missing region."

                )

            simulator.affected_region = (

                region

            )

            freeze_ratio = (

                0.60

                * event.severity

            )

            ledger.available_cash *= max(

                0.0,

                1.0 - freeze_ratio,

            )

            simulator.liquidity_manager.extra_buffer = (

                0.75

                * event.severity

            )

            simulator.liquidity_manager.borrowing_rate *= (

                1.0

                + 2.5

                * event.severity

            )

        # =================================================
        # CUSTODIAN OUTAGE
        # =================================================

        elif (

            event.event_type

            == EventType.CUSTODIAN_OUTAGE

        ):

            custodian = (

                event.metadata.get(

                    "custodian"

                )

            )

            if custodian is None:

                raise ValueError(

                    "Custodian outage missing custodian."

                )

            simulator.affected_custodian = (

                custodian

            )

            simulator.liquidity_manager.borrowing_rate *= (

                1.50

            )

            simulator.liquidity_manager.extra_buffer += (

                0.20

            )

        # =================================================
        # FX EVENTS
        # =================================================

        elif event.event_type in {

            EventType.FX_DELAY,

            EventType.FX_SHOCK,

        }:

            currency = (

                event.metadata.get(

                    "currency"

                )

            )

            shock = (

                event.metadata.get(

                    "shock_percentage"

                )

            )

            if currency is None:

                raise ValueError(

                    "FX event missing currency."

                )

            if shock is None:

                raise ValueError(

                    "FX event missing shock_percentage."

                )

            FXEngine.apply_shock(

                currency=currency,

                shock_percentage=shock,

            )

            simulator.liquidity_manager.extra_buffer += (

                0.15

            )

            simulator.liquidity_manager.borrowing_rate *= (

                1.30

            )

        # =================================================
        # LIQUIDITY INJECTION
        # =================================================

        elif (

            event.event_type

            == EventType.LIQUIDITY_INJECTION

        ):

            injection = (

                simulator.config.initial_cash

                * 0.10

                * event.severity

            )

            ledger.available_cash += (

                injection

            )

            region = (

                event.metadata.get(

                    "region"

                )

            )

            if (

                region is not None

                and region

                == simulator.affected_region

            ):

                simulator.affected_region = None

            simulator.liquidity_manager.extra_buffer *= (

                0.40

            )

            simulator.liquidity_manager.borrowing_rate = (

                simulator.config.borrowing_rate

            )

        # =================================================
        # MARKET RECOVERY
        # =================================================

        elif (

            event.event_type

            == EventType.MARKET_RECOVERY

        ):

            simulator.affected_region = None

            simulator.affected_custodian = None

            simulator.block_all_counterparties = False

            simulator.delay_all_custodians = False

            simulator.liquidity_manager.reset_market_conditions()

            FXEngine.reset_shocks()

        # =================================================
        # ADAPTIVE MARKET SHOCK
        # =================================================

        elif (

            event.event_type

            == EventType.MARKET_SHOCK

        ):

            simulator.block_all_counterparties = True

            simulator.liquidity_manager.extra_buffer += (

                0.20

                * event.severity

            )

        # =================================================
        # COUNTERPARTY FAILURE
        # =================================================

        elif (

            event.event_type

            == EventType.COUNTERPARTY_FAILURE

        ):

            counterparty = (

                event.metadata.get(

                    "counterparty"

                )

            )

            if counterparty is None:

                raise ValueError(

                    "Counterparty failure missing counterparty."

                )

            simulator.failed_counterparty = (

                counterparty

            )

        # =================================================
        # CUSTODIAN DELAY
        # =================================================

        elif (

            event.event_type

            == EventType.CUSTODIAN_DELAY

        ):

            custodian = (

                event.metadata.get(

                    "custodian"

                )

            )

            if custodian is None:

                raise ValueError(

                    "Custodian delay missing custodian."

                )

            simulator.delayed_custodian = (

                custodian

            )

        # =================================================
        # NETWORK DELAY
        # =================================================

        elif (

            event.event_type

            == EventType.NETWORK_DELAY

        ):

            simulator.network_delay_active = True

        # =================================================
        # UNKNOWN
        # =================================================

        else:

            raise ValueError(

                f"Unsupported market event: "

                f"{event.event_type}"

            )