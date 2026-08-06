"""
events.py

Defines the event logging system used throughout the
settlement simulation.

Every important action performed during simulation
is recorded as a structured event.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from src.data.enums import EventType


# ============================================================
# SIMULATION EVENT
# ============================================================

@dataclass(slots=True)
class SimulationEvent:

    timestamp: int

    event_type: EventType

    trade_id: Optional[str] = None

    message: str = ""

    metadata: Dict[str, Any] = field(
        default_factory=dict
    )


# ============================================================
# MARKET EVENT
# ============================================================

@dataclass(slots=True)
class MarketEvent:

    timestamp: int

    event_type: EventType

    severity: float

    description: str

    metadata: Dict[str, Any] = field(
        default_factory=dict
    )


# ============================================================
# EVENT LOG
# ============================================================

class EventLog:

    def __init__(

        self,

    ):

        self.events: List[
            SimulationEvent
        ] = []

        self.market_events: List[
            MarketEvent
        ] = []

    # ========================================================
    # NORMAL EVENTS
    # ========================================================

    def add_event(

        self,

        event: SimulationEvent,

    ) -> None:

        if not isinstance(

            event,

            SimulationEvent,

        ):

            raise TypeError(

                "EventLog accepts only "

                "SimulationEvent objects."

            )

        self.events.append(

            event

        )

    # ========================================================
    # MARKET EVENTS
    # ========================================================

    def add_market_event(

        self,

        event: MarketEvent,

    ) -> None:

        if not isinstance(

            event,

            MarketEvent,

        ):

            raise TypeError(

                "EventLog accepts only "

                "MarketEvent objects "

                "for market events."

            )

        self.market_events.append(

            event

        )

        self.events.append(

            SimulationEvent(

                timestamp=event.timestamp,

                event_type=event.event_type,

                trade_id=None,

                message=event.description,

                metadata={

                    "severity": event.severity,

                    **event.metadata,

                },

            )

        )

    # ========================================================
    # CREATE EVENT
    # ========================================================

    def create_event(

        self,

        timestamp: int,

        event_type: EventType,

        trade_id: Optional[str] = None,

        message: str = "",

        metadata: Optional[
            Dict[str, Any]
        ] = None,

        **extra_metadata,

    ) -> None:

        combined_metadata = {}

        if metadata is not None:

            combined_metadata.update(

                metadata

            )

        combined_metadata.update(

            extra_metadata

        )

        self.add_event(

            SimulationEvent(

                timestamp=timestamp,

                event_type=event_type,

                trade_id=trade_id,

                message=message,

                metadata=combined_metadata,

            )

        )

    # ========================================================
    # CLEAR
    # ========================================================

    def clear(

        self,

    ) -> None:

        self.events.clear()

        self.market_events.clear()

    # ========================================================
    # FILTERS
    # ========================================================

    def get_events_for_trade(

        self,

        trade_id: str,

    ) -> List[SimulationEvent]:

        return [

            event

            for event in self.events

            if event.trade_id == trade_id

        ]

    # --------------------------------------------------------

    def filter_by_type(

        self,

        event_type: EventType,

    ) -> List[SimulationEvent]:

        """

        Return all simulation events matching
        the requested EventType.

        """

        return [

            event

            for event in self.events

            if event.event_type == event_type

        ]

    # ========================================================
    # MARKET EVENTS
    # ========================================================

    def get_market_events(

        self,

    ) -> List[MarketEvent]:

        return list(

            self.market_events

        )

    # ========================================================
    # SORTING
    # ========================================================

    def sorted_events(

        self,

    ) -> List[SimulationEvent]:

        return sorted(

            self.events,

            key=lambda event:

            event.timestamp,

        )

    # ========================================================
    # DEBUG
    # ========================================================

    def debug_summary(

        self,

    ) -> None:

        print()

        print(

            "=" * 60

        )

        print(

            "EVENT LOG SUMMARY"

        )

        print(

            "=" * 60

        )

        print(

            f"Total events        : "

            f"{len(self.events)}"

        )

        print(

            f"Market events       : "

            f"{len(self.market_events)}"

        )

        print(

            "=" * 60

        )

        print()

    # ========================================================
    # MAGIC METHODS
    # ========================================================

    def __len__(

        self,

    ):

        return len(

            self.events

        )

    # --------------------------------------------------------

    def __iter__(

        self,

    ):

        return iter(

            self.events

        )

    # ========================================================
    # TIMELINE
    # ========================================================

    def to_text(

        self,

    ) -> str:

        lines = []

        for event in self.sorted_events():

            trade = (

                f"[{event.trade_id}] "

                if event.trade_id

                else ""

            )

            lines.append(

                f"{event.timestamp:04d} | "

                f"{event.event_type.value} | "

                f"{trade}"

                f"{event.message}"

            )

        return "\n".join(

            lines

        )