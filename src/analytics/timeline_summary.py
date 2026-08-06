"""
timeline_summary.py

Produces deterministic timeline summaries from
the simulator event log.

The LLM never interprets raw timeline text.
"""

from collections import Counter


class TimelineSummary:

    @staticmethod
    def build(simulation_state):

        event_log = simulation_state.event_log

        trade_events = event_log.trade_events

        market_events = event_log.market_events

        summary = {}

        # ----------------------------------------
        # Counts
        # ----------------------------------------

        settled = [
            e for e in trade_events
            if "SETTLED" in e.event_type
        ]

        delayed = [
            e for e in trade_events
            if "DELAY" in e.event_type
        ]

        blocked = [
            e for e in trade_events
            if "DEPENDENCY" in e.event_type
        ]

        summary["settled_trades"] = len(settled)

        summary["delayed_events"] = len(delayed)

        summary["dependency_events"] = len(blocked)

        # ----------------------------------------
        # Market events
        # ----------------------------------------

        summary["market_events"] = len(market_events)

        summary["market_event_types"] = sorted(
            list(
                Counter(
                    e.event_type
                    for e in market_events
                ).keys()
            )
        )

        # ----------------------------------------
        # Timeline boundaries
        # ----------------------------------------

        all_events = sorted(

            trade_events + market_events,

            key=lambda e: (
                e.day,
                e.time_slot
            )

        )

        if all_events:

            first = all_events[0]

            last = all_events[-1]

            summary["first_event"] = (

                f"Day {first.day} | {first.time_slot}"

            )

            summary["last_event"] = (

                f"Day {last.day} | {last.time_slot}"

            )

        else:

            summary["first_event"] = "None"

            summary["last_event"] = "None"

        return summary