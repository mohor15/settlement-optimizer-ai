from dataclasses import dataclass

from src.data.enums import EventType
from src.simulation.events import MarketEvent


@dataclass(slots=True)
class TimelineSummary:
    timeline_text: str
    lifecycle_events: list[str]

    # IMPORTANT:
    #
    # This must contain the original canonical MarketEvent
    # objects so that the frozen market scenario can be reused
    # during GA reoptimization.
    #
    # Do NOT convert these into descriptions or strings.
    market_events: list[MarketEvent]

    executive_summary: str


class TimelineRules:

    @staticmethod
    def evaluate(simulation_state):
        event_log = simulation_state.event_log

        # =====================================================
        # 1. COMPLETE TIMELINE
        # =====================================================
        timeline_text = event_log.to_text()

        # =====================================================
        # 2. SEPARATE LIFECYCLE EVENTS FROM MATERIAL EVENTS
        # =====================================================
        lifecycle_events = []
        material_market_events = []

        lifecycle_event_types = {
            EventType.MARKET_OPEN,
            EventType.MARKET_CLOSE,
        }

        # IMPORTANT:
        #
        # get_market_events() returns canonical MarketEvent
        # objects.
        #
        # We preserve those objects in material_market_events.
        #
        # We only extract descriptions for lifecycle_events
        # because lifecycle_events are used as readable text.
        #
        for event in event_log.get_market_events():
            if event.event_type in lifecycle_event_types:
                lifecycle_events.append(str(event.description).strip())
            else:
                # PRESERVE THE COMPLETE EVENT OBJECT.
                material_market_events.append(event)

        # =====================================================
        # 3. REMOVE DUPLICATE LIFECYCLE DESCRIPTIONS
        # =====================================================
        lifecycle_events = list(dict.fromkeys(lifecycle_events))

        # =====================================================
        # 4. COUNT SETTLEMENT OUTCOMES
        # =====================================================
        settled = len(event_log.filter_by_type(EventType.SETTLED))
        failed = len(event_log.filter_by_type(EventType.FAILED))
        delayed = len(event_log.filter_by_type(EventType.DELAYED))
        dependency = len(event_log.filter_by_type(EventType.DEPENDENCY_BLOCKED))

        # =====================================================
        # 5. BUILD EXECUTIVE SUMMARY
        # =====================================================
        lines = []

        if any("open" in event.lower() for event in lifecycle_events):
            lines.append("Market opened.")

        lines.append(f"{settled} settlement instructions were completed.")

        if dependency:
            lines.append(f"{dependency} temporary dependency blocks occurred during processing.")
            lines.append("Dependency constraints were subsequently resolved.")

        if delayed:
            lines.append(f"{delayed} settlement delays occurred.")

        if failed:
            lines.append(f"{failed} settlement failures occurred.")
        else:
            lines.append("No settlement failures occurred.")

        if any("close" in event.lower() for event in lifecycle_events):
            lines.append("Market closed.")

        # =====================================================
        # 6. RETURN TIMELINE SUMMARY
        # =====================================================
        return TimelineSummary(
            timeline_text=timeline_text,
            lifecycle_events=lifecycle_events,
            market_events=material_market_events,
            executive_summary="\n".join(lines),
        )
