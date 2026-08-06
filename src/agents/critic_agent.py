"""
critic_agent.py

Bank-grade Critic Agent.

The Critic NEVER makes business decisions.

The deterministic DecisionEngine evaluates the validated
simulation metrics and decides whether the settlement schedule
should be APPROVED or whether reoptimization is required.

The LLM ONLY explains why the deterministic decision is reasonable.
"""

from copy import deepcopy

from src.agents.state import AgentState
from src.agents.llm import get_llm
from src.analytics.decision_engine import DecisionEngine


def critic_agent(
    state: AgentState,
):

    print()
    print("=" * 80)
    print(">>> CRITIC STARTED")
    print("=" * 80)

    # =========================================================
    # 1. RECEIVE VALIDATED SIMULATION METRICS
    # =========================================================

    simulation_state = state.get(
        "simulation_state"
    )

    if simulation_state is None:

        raise RuntimeError(
            "Critic cannot run because simulation_state is missing."
        )

    metrics = simulation_state.analysis_metrics

    if metrics is None:

        raise RuntimeError(
            "Critic cannot run because validated "
            "analysis_metrics are missing."
        )

    # =========================================================
    # 2. PRINT VALIDATED METRICS
    # =========================================================

    print()
    print("=" * 80)
    print("CRITIC INPUT: VALIDATED SIMULATION METRICS")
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
        f"Liquidity Ratio : "
        f"{metrics.liquidity_ratio:.2f}"
    )

    print(
        f"Cash Buffer     : "
        f"{metrics.cash_buffer:,.2f}"
    )

    print(
        f"Borrowed Cash   : "
        f"{metrics.borrowed_cash:,.2f}"
    )

    print(
        f"Penalty         : "
        f"{metrics.total_penalty:,.2f}"
    )

    print("=" * 80)

    # =========================================================
    # 3. DETERMINISTIC DECISION
    # =========================================================

    print()
    print(
        ">>> DecisionEngine evaluating "
        "validated metrics..."
    )

    decision = DecisionEngine.evaluate(
        metrics
    )

    # =========================================================
    # 4. SAFE COPIES
    # =========================================================

    decision_reasons = deepcopy(
        decision.reasons
    )

    optimization_targets = deepcopy(
        decision.optimization_targets
    )

    # =========================================================
    # 5. STORE DECISION
    # =========================================================

    state["critic_decision"] = (
        decision.decision
    )

    state["optimization_targets"] = (
        optimization_targets
    )

    # =========================================================
    # 6. PRINT DECISION
    # =========================================================

    print()
    print("=" * 80)
    print("DECISION ENGINE OUTPUT")
    print("=" * 80)

    print(
        f"Decision : "
        f"{decision.decision}"
    )

    print(
        f"Passed   : "
        f"{decision.passed}"
    )

    print()
    print("Decision Reasons:")

    if decision_reasons:

        for reason in decision_reasons:

            print(
                f" - {reason}"
            )

    else:

        print(
            " - No decision reasons provided."
        )

    print()
    print("Optimization Targets:")

    if optimization_targets:

        for target in optimization_targets:

            print(
                f" - {target}"
            )

    else:

        print(
            " - None"
        )

    print("=" * 80)

    # =========================================================
    # 7. RECEIVE LIQUIDITY AND RISK SUMMARIES
    # =========================================================

    liquidity_memory = state.get(
        "liquidity_memory",
        {}
    )

    risk_memory = state.get(
        "risk_memory",
        {}
    )

    liquidity_risk_level = (
        liquidity_memory.get(
            "risk_level",
            "UNKNOWN"
        )
    )

    liquidity_reasons = (
        liquidity_memory.get(
            "reasons",
            []
        )
    )

    operational_risk_level = (
        risk_memory.get(
            "risk_level",
            "UNKNOWN"
        )
    )

    operational_risk_reasons = (
        risk_memory.get(
            "reasons",
            []
        )
    )

    # =========================================================
    # 8. BUILD LLM CONTEXT
    # =========================================================

    decision_reasons_text = (
        "\n".join(
            f"- {reason}"
            for reason in decision_reasons
        )
        or
        "- No specific decision reasons provided."
    )

    liquidity_reasons_text = (
        "\n".join(
            f"- {reason}"
            for reason in liquidity_reasons
        )
        or
        "- No specific liquidity reasons provided."
    )

    risk_reasons_text = (
        "\n".join(
            f"- {reason}"
            for reason in operational_risk_reasons
        )
        or
        "- No specific operational risk reasons provided."
    )

    # =========================================================
    # 9. LLM EXPLANATION
    # =========================================================

    prompt = f"""

You are the Settlement Governance Officer.

Python has already completed every financial calculation.

Python has already evaluated the settlement schedule.

The deterministic decision below is FINAL.

You MUST NOT change it.

=================================================
FINAL DECISION
=================================================

{decision.decision}

=================================================
DECISION DRIVERS
=================================================

{decision_reasons_text}

=================================================
LIQUIDITY SUMMARY
=================================================

Liquidity Risk Level:

{liquidity_risk_level}

Key Drivers:

{liquidity_reasons_text}

=================================================
OPERATIONAL RISK SUMMARY
=================================================

Operational Risk Level:

{operational_risk_level}

Key Drivers:

{risk_reasons_text}

=================================================
RULES
=================================================

Do NOT perform calculations.

Do NOT estimate values.

Do NOT invent metrics.

Do NOT recommend another decision.

Do NOT contradict the deterministic rules engine.

Do NOT restate every metric.

Do NOT introduce facts that are not present.

Your responsibility is ONLY to explain why this
deterministic decision is appropriate from a governance,
operational risk, and settlement oversight perspective.

Keep the explanation concise.

Target approximately 120-180 words.

The deterministic decision is:

{decision.decision}

Therefore, your explanation must support this exact decision.

"""

    print()
    print(
        ">>> Critic sending validated "
        "decision context to LLM..."
    )

    llm = get_llm()

    response = llm.invoke(
        prompt
    )

    raw_content = getattr(
        response,
        "content",
        ""
    )

    if isinstance(
        raw_content,
        list
    ):

        explanation = "\n".join(
            str(item)
            for item in raw_content
        ).strip()

    else:

        explanation = str(
            raw_content
        ).strip()

    if not explanation:

        explanation = (
            "The deterministic decision engine "
            "completed its evaluation, but the "
            "governance explanation was not generated."
        )

    # =========================================================
    # 10. STORE CRITIC MEMORY
    # =========================================================

    state["critic_memory"] = {

        "decision": decision.decision,

        "passed": decision.passed,

        "reasons": deepcopy(
            decision_reasons
        ),

        "optimization_targets": deepcopy(
            optimization_targets
        ),

        "analysis": explanation,

    }

    # =========================================================
    # 11. COMPLETION FLAG
    # =========================================================

    state["critic_complete"] = True

    # =========================================================
    # 12. MESSAGE LOG
    # =========================================================

    if (
        "messages"
        not in
        state
        or
        state["messages"]
        is None
    ):

        state["messages"] = []

    state["messages"].append(
        f"Critic decision: "
        f"{decision.decision}"
    )

    # =========================================================
    # 13. FINAL LOGGING
    # =========================================================

    print()
    print("=" * 80)
    print("CRITIC LLM EXPLANATION")
    print("=" * 80)

    print(
        explanation
    )

    print("=" * 80)

    print()
    print(
        f">>> CRITIC FINISHED "
        f"WITH DECISION: "
        f"{decision.decision}"
    )

    print("=" * 80)

    return state