"""
report_context_builder.py

Builds a structured context for the Analyst Agent.

The Analyst only receives validated,
deterministic evidence.

No raw simulator logs are passed directly to the LLM.
"""


class ReportContextBuilder:

    @staticmethod
    def build(state):

        scheduler = state["scheduler_memory"]
        liquidity = state["liquidity_memory"]
        risk = state["risk_memory"]
        critic = state["critic_memory"]

        metrics = state["simulation_state"].analysis_metrics

        # -------------------------------------------------
        # Timeline
        # -------------------------------------------------

        timeline = (
            state["timeline_summary"].timeline_text
            if state.get("timeline_summary")
            else state.get("event_timeline", "")
        )

        # -------------------------------------------------
        # Convert market events into readable text
        # (avoid dumping raw Python objects)
        # -------------------------------------------------

        events = state.get("market_events", [])

        event_lines = []

        for event in events:

            if hasattr(event, "description"):
                event_lines.append(f"- {event.description}")

            else:
                event_lines.append(f"- {str(event)}")

        market_events_text = "\n".join(event_lines)

        if not market_events_text:
            market_events_text = "No market events recorded."

        # -------------------------------------------------
        # DEBUG
        # -------------------------------------------------

        print("\n================ REPORT CONTEXT DEBUG ================\n")

        print("Timeline length :", len(timeline))
        print("Market events   :", len(events))

        print("\nFirst 500 chars of timeline:\n")
        print(timeline[:500])

        print("\nMarket events preview:\n")
        print(market_events_text[:500])

        print("\n======================================================\n")

        # -------------------------------------------------
        # Build Context
        # -------------------------------------------------

        context = f"""
=================================================
EXECUTIVE METRICS
=================================================

Settlement Rate : {metrics.settlement_rate:.2f}%

Settled Trades : {metrics.settled_trades}

Failed Trades : {metrics.failed_trades}

Delayed Trades : {metrics.delayed_trades}

Liquidity Ratio : {metrics.liquidity_ratio:.2f}

Cash Buffer : {metrics.cash_buffer:,.2f}

Borrowed Cash : {metrics.borrowed_cash:,.2f}

Penalty : {metrics.total_penalty:,.2f}


=================================================
SCHEDULER SUMMARY
=================================================

Overall Fitness : {scheduler["overall_fitness"]:.2f}

Settlement Score : {scheduler["settlement_score"]:.2f}

Liquidity Score : {scheduler["liquidity_score"]:.2f}

Risk Score : {scheduler["risk_score"]:.2f}

Penalty Score : {scheduler["penalty_score"]:.2f}

Borrowing Score : {scheduler["borrowing_score"]:.2f}

Dependency Score : {scheduler["dependency_score"]:.2f}


=================================================
LIQUIDITY FINDINGS
=================================================

Liquidity Risk Level

{liquidity["risk_level"]}

Key Drivers

{chr(10).join("- " + r for r in liquidity["reasons"])}

Recommendation

{liquidity["recommendation"]}


=================================================
RISK FINDINGS
=================================================

Operational Risk Level

{risk["risk_level"]}

Key Drivers

{chr(10).join("- " + r for r in risk["reasons"])}

Recommendation

{risk["recommendation"]}


=================================================
GOVERNANCE REVIEW
=================================================

Decision

{critic["decision"]}

Reasons

{chr(10).join("- " + r for r in critic["reasons"])}


=================================================
MARKET EVENTS
=================================================

Total Market Events : {len(events)}

Recorded Events

{market_events_text}


=================================================
EVENT TIMELINE
=================================================

{timeline}
"""

        print(f"[DEBUG] Final report context size : {len(context)} characters")

        return context