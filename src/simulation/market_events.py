"""
market_events.py

Generates dynamic market events during the simulation.

These events simulate unexpected situations
that occur while the market is open.
"""

import random

from src.data.enums import EventType

from src.simulation.events import (
    MarketEvent,
)


class MarketEventGenerator:
    """
    Generates random market events.
    """

    def __init__(
        self,
        seed: int = 42,
    ):

        random.seed(seed)

    # -----------------------------------------------------

    def generate_event(
        self,
        current_time: int,
    ) -> MarketEvent | None:
        """
        Possibly generate a market event.

        Returns
        -------
        MarketEvent | None
        """

        probability = random.random()

        # ----------------------------------------
        # 1%
        # ----------------------------------------

        if probability < 0.01:

            return MarketEvent(

                timestamp=current_time,

                event_type=EventType.MARKET_SHOCK,

                severity=random.uniform(
                    0.5,
                    1.0,
                ),

                description=(
                    "Unexpected market volatility."
                ),
            )

        # ----------------------------------------
        # 1%
        # ----------------------------------------

        if probability < 0.02:

            return MarketEvent(

                timestamp=current_time,

                event_type=EventType.FX_SPIKE,

                severity=random.uniform(
                    0.3,
                    0.8,
                ),

                description=(
                    "Large FX movement detected."
                ),
            )

        # ----------------------------------------
        # 1%
        # ----------------------------------------

        if probability < 0.03:

            return MarketEvent(

                timestamp=current_time,

                event_type=EventType.COUNTERPARTY_FAILURE,

                severity=random.uniform(
                    0.6,
                    1.0,
                ),

                description=(
                    "Major counterparty unavailable."
                ),
            )

        # ----------------------------------------
        # 1%
        # ----------------------------------------

        if probability < 0.04:

            return MarketEvent(

                timestamp=current_time,

                event_type=EventType.CUSTODIAN_DELAY,

                severity=random.uniform(
                    0.2,
                    0.6,
                ),

                description=(
                    "Custodian processing delay."
                ),
            )

        return None