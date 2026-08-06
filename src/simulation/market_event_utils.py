"""
market_event_utils.py

Utilities for safely converting market-event representations
back into canonical MarketEvent objects.
"""

from typing import Any

from src.data.enums import EventType
from src.simulation.events import MarketEvent


# ============================================================
# EVENT TYPE NORMALIZATION
# ============================================================

def normalize_event_type(
    event_type: Any,
) -> EventType:

    """
    Convert an event-type representation into EventType.

    Supported:

        EventType.MARKET_STRESS
        "MARKET_STRESS"
        "market_stress"
        "Market Stress"

    Arbitrary descriptions are NOT accepted as event types.
    """

    # --------------------------------------------------------
    # Already canonical
    # --------------------------------------------------------

    if isinstance(
        event_type,
        EventType,
    ):

        return event_type

    # --------------------------------------------------------
    # String representation
    # --------------------------------------------------------

    if isinstance(
        event_type,
        str,
    ):

        normalized = (

            event_type

            .strip()

            .upper()

            .replace(
                " ",
                "_",
            )

            .replace(
                "-",
                "_",
            )

        )

        # Enum member name
        if normalized in EventType.__members__:

            return EventType[
                normalized
            ]

        # Enum value
        for member in EventType:

            member_value = str(
                member.value
            ).strip().upper()

            if member_value == normalized:

                return member

    raise ValueError(

        "Unknown event type: "

        f"{event_type!r}. "

        "Expected an EventType, valid event type name, "

        "or valid event type value."

    )


# ============================================================
# SINGLE EVENT NORMALIZATION
# ============================================================

def normalize_market_event(
    event: Any,
) -> MarketEvent:

    """
    Convert one event into a canonical MarketEvent.

    Supported:

    1. MarketEvent
    2. Dictionary representation

    String-only events are intentionally NOT accepted.

    Why?

    A string such as:

        "MARKET_STRESS"

    does not contain:

        - timestamp
        - severity
        - description
        - metadata

    Therefore, silently reconstructing such an event
    would destroy the original frozen market scenario.
    """

    # --------------------------------------------------------
    # Already canonical
    # --------------------------------------------------------

    if isinstance(
        event,
        MarketEvent,
    ):

        return event

    # --------------------------------------------------------
    # Dictionary representation
    # --------------------------------------------------------

    if isinstance(
        event,
        dict,
    ):

        raw_event_type = event.get(
            "event_type"
        )

        if raw_event_type is None:

            raise ValueError(

                "Market event dictionary is missing "

                "'event_type'."

            )

        event_type = normalize_event_type(
            raw_event_type
        )

        metadata = event.get(
            "metadata",
            {},
        )

        if metadata is None:

            metadata = {}

        if not isinstance(
            metadata,
            dict,
        ):

            raise TypeError(

                "Market event metadata must be a dictionary."

            )

        return MarketEvent(

            timestamp=int(

                event.get(

                    "timestamp",

                    0,

                )

            ),

            event_type=event_type,

            severity=float(

                event.get(

                    "severity",

                    1.0,

                )

            ),

            description=str(

                event.get(

                    "description",

                    "",

                )

            ),

            metadata=dict(

                metadata

            ),

        )

    # --------------------------------------------------------
    # Unsupported representation
    # --------------------------------------------------------

    raise TypeError(

        "Cannot normalize market event of type "

        f"{type(event).__name__}. "

        "Expected MarketEvent or dictionary."

    )


# ============================================================
# COLLECTION NORMALIZATION
# ============================================================

def normalize_market_events(
    events,
) -> list[MarketEvent]:

    """
    Normalize an entire market-event collection.

    The returned list always contains canonical
    MarketEvent objects.
    """

    if events is None:

        return []

    if not isinstance(
        events,
        (list, tuple),
    ):

        raise TypeError(

            "Market events must be a list or tuple."

        )

    return [

        normalize_market_event(

            event

        )

        for event in events

    ]