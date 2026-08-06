"""
supervisor.py

Deterministic workflow supervisor.

The supervisor NEVER performs financial reasoning.

Its only responsibility is deciding which agent
should execute next.
"""

from src.agents.state import AgentState


# ============================================================
# Helpers
# ============================================================

MAX_REOPTIMIZATION = 2


def reset_after_reoptimization(state: AgentState):
    """
    Reset downstream agents after a new schedule
    must be generated.
    """

    state["liquidity_complete"] = False
    state["risk_complete"] = False
    state["critic_complete"] = False

    state["analysis"] = ""

    state["next_agent"] = "scheduler"

    return state


# ============================================================
# Supervisor
# ============================================================

def supervisor(state: AgentState) -> AgentState:

    print()
    print("=" * 60)
    print("SUPERVISOR")
    print("=" * 60)

    print(
        f"Scheduler Complete : {state.get('best_chromosome') is not None}"
    )

    print(
        f"Liquidity Complete : {state.get('liquidity_complete')}"
    )

    print(
        f"Risk Complete      : {state.get('risk_complete')}"
    )

    print(
        f"Critic Complete    : {state.get('critic_complete')}"
    )

    print(
        f"Reoptimization     : {state.get('reoptimization_count', 0)}"
    )

    print(
        f"Need Reopt         : {state.get('need_reoptimization')}"
    )

    print()

    # =====================================================
    # Initial Scheduling
    # =====================================================

    if state.get("best_chromosome") is None:

        print("Routing -> Scheduler")

        state["next_agent"] = "scheduler"

        return state

    # =====================================================
    # Market-triggered Reoptimization
    # =====================================================

    if (
        state.get("need_reoptimization")
        and state.get("reoptimization_count", 0) < MAX_REOPTIMIZATION
    ):

        print("Market event invalidated schedule.")
        print("Routing -> Scheduler")

        state["reoptimization_count"] += 1

        state["need_reoptimization"] = False

        return reset_after_reoptimization(state)

    # =====================================================
    # Liquidity Agent
    # =====================================================

    if not state.get("liquidity_complete", False):

        print("Routing -> Liquidity")

        state["next_agent"] = "liquidity"

        return state

    # =====================================================
    # Risk Agent
    # =====================================================

    if not state.get("risk_complete", False):

        print("Routing -> Risk")

        state["next_agent"] = "risk"

        return state

    # =====================================================
    # Critic Agent
    # =====================================================

    if not state.get("critic_complete", False):

        print("Routing -> Critic")

        state["next_agent"] = "critic"

        return state

    # =====================================================
    # Critic requested another optimization
    # =====================================================

    if (
        state.get("critic_decision") == "REOPTIMIZE"
        and state.get("reoptimization_count", 0) < MAX_REOPTIMIZATION
    ):

        print("Critic requested reoptimization.")
        print("Routing -> Scheduler")

        state["reoptimization_count"] += 1

        return reset_after_reoptimization(state)

    # =====================================================
    # Final Executive Report
    # =====================================================

    print("Workflow complete.")
    print("Routing -> Analyst")

    state["next_agent"] = "analyst"

    return state