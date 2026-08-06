"""
risk_agent.py

Produces a settlement risk assessment.

The LLM NEVER computes risk.

Python computes the operational risk level.

The LLM ONLY explains the deterministic result.

The agent prints its inputs and outputs for transparency
and debugging.
"""

import json

from src.agents.state import AgentState
from src.agents.llm import get_llm
from src.agents.prompts import RISK_PROMPT

from src.analytics.metrics_engine import MetricsEngine

from src.rules.risk_rules import RiskRules


def risk_agent(state: AgentState):

    print(">>> Risk started")

    # =====================================================
    # 1. RECEIVE VALIDATED SIMULATION METRICS
    # =====================================================

    metrics = (
        state["simulation_state"]
        .analysis_metrics
    )

    print()
    print("=" * 80)
    print("RISK AGENT INPUT: VALIDATED SIMULATION METRICS")
    print("=" * 80)

    print(
        f"Settlement Rate : "
        f"{metrics.settlement_rate:.2f}%"
    )

    print(
        f"Settled Trades  : "
        f"{metrics.settled_trades}"
    )

    print(
        f"Failed Trades   : "
        f"{metrics.failed_trades}"
    )

    print(
        f"Delayed Trades  : "
        f"{metrics.delayed_trades}"
    )

    print(
        f"Missed Deadlines : "
        f"{metrics.missed_deadlines}"
    )

    print(
        f"Liquidity Shortages : "
        f"{metrics.liquidity_shortages}"
    )

    print(
        f"Dependency Blocks : "
        f"{metrics.dependency_blocks}"
    )

    print(
        f"Market Stress Events : "
        f"{metrics.market_stress_events}"
    )

    print("=" * 80)

    # =====================================================
    # 2. DETERMINISTIC RISK EVALUATION
    # =====================================================

    print()
    print(
        ">>> RiskRules evaluating validated metrics..."
    )

    risk_result = RiskRules.evaluate(
        metrics
    )

    # =====================================================
    # 3. CREATE RISK METRICS VIEW
    # =====================================================

    risk_metrics = (
        MetricsEngine.risk_view(
            metrics
        )
    )

    # =====================================================
    # 4. PRINT DETERMINISTIC RISK RESULT
    # =====================================================

    print()
    print("=" * 80)
    print("RISK RULE ENGINE OUTPUT")
    print("=" * 80)

    print(
        f"Operational Risk Level : "
        f"{risk_result.risk_level}"
    )

    print()
    print("Risk Reasons:")

    for reason in risk_result.reasons:

        print(
            f" - {reason}"
        )

    print()
    print("Recommendation:")

    print(
        risk_result.recommendation
    )

    print("=" * 80)

    # =====================================================
    # 5. PRINT METRICS SENT TO LLM
    # =====================================================

    print()
    print("=" * 80)
    print("RISK AGENT → LLM INPUT")
    print("=" * 80)

    print(
        json.dumps(
            risk_metrics,
            indent=4
        )
    )

    print("=" * 80)

    # =====================================================
    # 6. BUILD PROMPT
    # =====================================================

    prompt = f"""
{RISK_PROMPT}

You are the Settlement Risk Specialist.

Python has already completed the operational risk assessment.

The settlement metrics are VALIDATED.

The operational risk level has ALREADY been determined.

=================================================
SETTLEMENT RISK METRICS
=================================================

{json.dumps(risk_metrics, indent=4)}

=================================================
RULE ENGINE RESULT
=================================================

Operational Risk Level

{risk_result.risk_level}

Reasons

{chr(10).join("- " + r for r in risk_result.reasons)}

Recommendation

{risk_result.recommendation}

=================================================
YOUR TASK
=================================================

DO NOT write a report.

Return ONLY structured findings.

Use EXACTLY this format.

Operational Risk Level

<repeat the supplied level>

Key Drivers

- Driver 1

- Driver 2

- Driver 3

Recommendation

<repeat the supplied recommendation>

Rules

DO NOT perform calculations.

DO NOT estimate values.

DO NOT invent metrics.

DO NOT summarize the simulation.

DO NOT repeat every numerical metric.

ONLY explain the primary reasons why this operational
risk level was assigned.

Maximum 120 words.
"""

    # =====================================================
    # 7. LLM EXPLANATION
    # =====================================================

    print()
    print(
        ">>> Risk agent sending validated "
        "risk context to LLM..."
    )

    llm = get_llm()

    response = (
        llm.invoke(
            prompt
        )
    )

    risk_explanation = (
        response.content
        .strip()
    )

    # =====================================================
    # 8. PRINT LLM OUTPUT
    # =====================================================

    print()
    print("=" * 80)
    print("RISK AGENT LLM OUTPUT")
    print("=" * 80)

    print(
        risk_explanation
    )

    print("=" * 80)

    # =====================================================
    # 9. STRUCTURED MEMORY
    # =====================================================

    state["risk_memory"] = {

        "risk_level":
            risk_result.risk_level,

        "reasons":
            risk_result.reasons,

        "recommendation":
            risk_result.recommendation,

        "analysis":
            risk_explanation,

        "metrics":
            risk_metrics,

    }

    # =====================================================
    # 10. COMPATIBILITY
    # =====================================================

    state["analysis"] += (

        "\n\n=== RISK ANALYSIS ===\n"

        + risk_explanation

    )

    # =====================================================
    # 11. COMPLETION STATE
    # =====================================================

    state["risk_complete"] = True

    state["messages"].append(

        "Risk analysis completed."

    )

    print()
    print(">>> Risk finished")

    return state