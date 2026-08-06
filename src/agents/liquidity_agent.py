"""
liquidity_agent.py

Produces a liquidity assessment.

The LLM NEVER computes liquidity risk.

Python performs the simulation, calculates validated metrics,
and determines the liquidity risk level through LiquidityRules.

The LLM ONLY explains the deterministic result.

The frozen market scenario is created by the Scheduler and
must never be overwritten by the Liquidity Agent.
"""

import json

from src.agents.state import AgentState
from src.agents.llm import get_llm
from src.agents.prompts import LIQUIDITY_PROMPT

from src.analytics.metrics_engine import MetricsEngine
from src.rules.liquidity_rules import LiquidityRules
from src.rules.timeline_rules import TimelineRules


def liquidity_agent(state: AgentState):
    print(">>> Liquidity started")

    # =====================================================
    # 1. RECEIVE OPTIMIZED SETTLEMENT SIMULATION
    # =====================================================
    chromosome = state["best_chromosome"]

    print()
    print("=" * 80)
    print("LIQUIDITY AGENT INPUT: OPTIMIZED CHROMOSOME")
    print("=" * 80)
    print(f"Number of trades in chromosome : {len(chromosome.trade_order)}")
    print()
    print("Optimized trade order:")
    print(chromosome.trade_order)
    print("=" * 80)

    # =====================================================
    # 2. REUSE VALIDATED SIMULATION FROM SCHEDULER
    # =====================================================
    print()
    print(">>> Using validated simulation from Scheduler.")

    simulation_state = state["simulation_state"]

    if simulation_state is None:
        raise RuntimeError("Liquidity Agent cannot run because simulation_state is missing.")

    metrics = simulation_state.analysis_metrics

    if metrics is None:
        raise RuntimeError("Liquidity Agent cannot run because validated analysis_metrics are missing.")

    print()
    print(">>> Reusing frozen market scenario.")
    print()
    print(">>> Settlement simulation completed.")

    # =====================================================
    # 3. PRINT VALIDATED SIMULATION OUTPUT
    # =====================================================
    print()
    print("=" * 80)
    print("LIQUIDITY AGENT INPUT: VALIDATED SIMULATION METRICS")
    print("=" * 80)
    print(f"Settlement Rate       : {metrics.settlement_rate:.2f}%")
    print(f"Settled Trades        : {metrics.settled_trades}")
    print(f"Failed Trades         : {metrics.failed_trades}")
    print(f"Delayed Trades        : {metrics.delayed_trades}")
    print(f"Liquidity Ratio       : {metrics.liquidity_ratio:.2f}")
    print(f"Cash Buffer           : {metrics.cash_buffer:,.2f}")
    print(f"Borrowed Cash         : {metrics.borrowed_cash:,.2f}")
    print(f"Liquidity Shortages   : {metrics.liquidity_shortages}")
    print(f"Penalty               : {metrics.total_penalty:,.2f}")
    print("=" * 80)

    # =====================================================
    # 4. PRESERVE VALIDATED SIMULATION
    # =====================================================
    state["simulation_state"] = simulation_state

    # =====================================================
    # 5. BUILD DETERMINISTIC TIMELINE
    # =====================================================
    print()
    print(">>> Building deterministic timeline...")

    timeline_summary = TimelineRules.evaluate(simulation_state)

    state["timeline_summary"] = timeline_summary
    state["event_timeline"] = timeline_summary.timeline_text

    print()
    print(">>> Frozen market scenario preserved.")
    print(f"Frozen market event count: {len(state.get('market_events', []))}")

    # =====================================================
    # 6. DETERMINISTIC LIQUIDITY ASSESSMENT
    # =====================================================
    print()
    print(">>> LiquidityRules evaluating validated metrics...")

    liquidity_result = LiquidityRules.evaluate(metrics)

    # =====================================================
    # 7. CREATE LIQUIDITY METRICS VIEW
    # =====================================================
    liquidity_metrics = MetricsEngine.liquidity_view(metrics)

    # =====================================================
    # 8. PRINT DETERMINISTIC RESULT
    # =====================================================
    print()
    print("=" * 80)
    print("LIQUIDITY RULE ENGINE OUTPUT")
    print("=" * 80)
    print(f"Liquidity Risk Level : {liquidity_result.risk_level}")
    print()
    print("Liquidity Reasons:")
    for reason in liquidity_result.reasons:
        print(f" - {reason}")
    print()
    print("Recommendation:")
    print(liquidity_result.recommendation)
    print("=" * 80)

    # =====================================================
    # 9. PRINT LLM INPUT
    # =====================================================
    print()
    print("=" * 80)
    print("LIQUIDITY AGENT → LLM INPUT")
    print("=" * 80)
    print(json.dumps(liquidity_metrics, indent=4))
    print()
    print("Deterministic Risk Level:")
    print(liquidity_result.risk_level)
    print()
    print("Deterministic Reasons:")
    for reason in liquidity_result.reasons:
        print(f" - {reason}")
    print("=" * 80)

    # =====================================================
    # 10. BUILD LLM PROMPT
    # =====================================================
    prompt = f"""
{LIQUIDITY_PROMPT}

You are the Treasury Liquidity Specialist.

Python has already completed the liquidity assessment.
The liquidity metrics are VALIDATED.
The liquidity risk level has ALREADY been determined.

=================================================
LIQUIDITY METRICS
=================

{json.dumps(liquidity_metrics, indent=4)}

=================================================
RULE ENGINE RESULT
==================

Liquidity Risk Level

{liquidity_result.risk_level}

Reasons

{chr(10).join("- " + r for r in liquidity_result.reasons)}

Recommendation

{liquidity_result.recommendation}

=================================================
YOUR TASK
=========

DO NOT write a report.
Return ONLY structured findings.

Use EXACTLY this format.

Liquidity Risk Level

<repeat the supplied level>

Key Drivers

* Driver 1
* Driver 2
* Driver 3

Recommendation

<repeat the supplied recommendation>

Rules

DO NOT perform calculations.
DO NOT estimate values.
DO NOT invent metrics.
DO NOT summarize the simulation.
DO NOT repeat every numerical metric.

ONLY explain the primary reasons why this liquidity
risk level was assigned.

Maximum 120 words.
"""

    # =====================================================
    # 11. CALL LLM
    # =====================================================
    print()
    print(">>> Liquidity Agent sending validated liquidity context to LLM...")

    llm = get_llm()
    response = llm.invoke(prompt)

    liquidity_explanation = response.content.strip()

    # =====================================================
    # 12. PRINT LLM OUTPUT
    # =====================================================
    print()
    print("=" * 80)
    print("LIQUIDITY AGENT LLM OUTPUT")
    print("=" * 80)
    print(liquidity_explanation)
    print("=" * 80)

    # =====================================================
    # 13. STORE LIQUIDITY MEMORY
    # =====================================================
    state["liquidity_memory"] = {
        "risk_level": liquidity_result.risk_level,
        "reasons": liquidity_result.reasons,
        "recommendation": liquidity_result.recommendation,
        "analysis": liquidity_explanation,
        "metrics": liquidity_metrics,
    }

    # =====================================================
    # 14. UPDATE ANALYSIS
    # =====================================================
    state["analysis"] += (
        "\n\n=== LIQUIDITY ANALYSIS ===\n" + liquidity_explanation
    )

    # =====================================================
    # 15. COMPLETION
    # =====================================================
    state["liquidity_complete"] = True
    state["messages"].append("Liquidity analysis completed.")

    print()
    print(">>> Liquidity finished")

    return state
