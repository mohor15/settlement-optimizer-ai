"""
graph.py

LangGraph workflow.

Workflow:

START
  ↓
SCHEDULER
  ↓
LIQUIDITY
  ↓
RISK
  ↓
CRITIC
  ├── APPROVE
  │      ↓
  │    ANALYST
  │      ↓
  │     END
  │
  └── REOPTIMIZE
         ↓
      SCHEDULER
         ↓
      LIQUIDITY
         ↓
        RISK
         ↓
       CRITIC

After MAX_REOPTIMIZATION attempts:

CRITIC
  ↓
ANALYST
  ↓
END
"""

from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from src.agents.state import AgentState

from src.agents.scheduler_agent import (
    scheduler_agent,
)

from src.agents.liquidity_agent import (
    liquidity_agent,
)

from src.agents.risk_agent import (
    risk_agent,
)

from src.agents.critic_agent import (
    critic_agent,
)

from src.agents.analyst_agent import (
    analyst_agent,
)


# =========================================================
# MAXIMUM NUMBER OF REOPTIMIZATION LOOPS
# =========================================================

MAX_REOPTIMIZATION = 2


# =========================================================
# CRITIC ROUTER
# =========================================================

def critic_router(
    state: AgentState,
):

    decision = state.get(
        "critic_decision",
        "APPROVE",
    )

    count = state.get(
        "reoptimization_count",
        0,
    )

    print()
    print("=" * 80)
    print(">>> CRITIC ROUTER")
    print("=" * 80)

    print(
        f"Decision              : "
        f"{decision}"
    )

    print(
        f"Reoptimization Count  : "
        f"{count}"
    )

    print(
        f"Maximum Allowed       : "
        f"{MAX_REOPTIMIZATION}"
    )

    # =====================================================
    # CASE 1: APPROVED
    # =====================================================

    if decision == "APPROVE":

        state["last_route"] = "analyst"

        print(
            ">>> ROUTE: CRITIC → ANALYST"
        )

        print(
            ">>> Reason: "
            "Deterministic decision is APPROVE."
        )

        print("=" * 80)

        return "analyst"

    # =====================================================
    # CASE 2: REOPTIMIZATION STILL AVAILABLE
    # =====================================================

    if (
        decision == "REOPTIMIZE"
        and
        count < MAX_REOPTIMIZATION
    ):

        new_count = count + 1

        state[
            "reoptimization_count"
        ] = new_count

        state[
            "last_route"
        ] = "scheduler"

        print(
            ">>> ROUTE: CRITIC → SCHEDULER"
        )

        print(
            f">>> Reason: "
            f"REOPTIMIZE requested."
        )

        print(
            f">>> Reoptimization attempt "
            f"{new_count}/"
            f"{MAX_REOPTIMIZATION}"
        )

        print("=" * 80)

        return "scheduler"

    # =====================================================
    # CASE 3: REOPTIMIZATION LIMIT REACHED
    # =====================================================

    if (
        decision == "REOPTIMIZE"
        and
        count >= MAX_REOPTIMIZATION
    ):

        state[
            "last_route"
        ] = "analyst"

        print(
            ">>> ROUTE: CRITIC → ANALYST"
        )

        print(
            ">>> Reason: "
            "Maximum reoptimization attempts reached."
        )

        print(
            ">>> Analyst will produce the final report "
            "using the best available schedule."
        )

        print("=" * 80)

        return "analyst"

    # =====================================================
    # SAFETY FALLBACK
    # =====================================================

    state[
        "last_route"
    ] = "analyst"

    print(
        ">>> ROUTE: CRITIC → ANALYST"
    )

    print(
        ">>> Reason: "
        "Unknown critic decision. "
        "Failing forward to analyst."
    )

    print("=" * 80)

    return "analyst"


# =========================================================
# BUILD GRAPH
# =========================================================

def build_graph():

    builder = StateGraph(
        AgentState
    )

    # =====================================================
    # NODES
    # =====================================================

    builder.add_node(
        "scheduler",
        scheduler_agent,
    )

    builder.add_node(
        "liquidity",
        liquidity_agent,
    )

    builder.add_node(
        "risk",
        risk_agent,
    )

    builder.add_node(
        "critic",
        critic_agent,
    )

    builder.add_node(
        "analyst",
        analyst_agent,
    )

    # =====================================================
    # INITIAL FLOW
    # =====================================================

    builder.add_edge(
        START,
        "scheduler",
    )

    # =====================================================
    # LINEAR ANALYSIS FLOW
    # =====================================================

    builder.add_edge(
        "scheduler",
        "liquidity",
    )

    builder.add_edge(
        "liquidity",
        "risk",
    )

    builder.add_edge(
        "risk",
        "critic",
    )

    # =====================================================
    # CRITIC DECISION ROUTING
    # =====================================================

    builder.add_conditional_edges(

        "critic",

        critic_router,

        {

            "scheduler":
                "scheduler",

            "analyst":
                "analyst",

        },

    )

    # =====================================================
    # FINAL NODE
    # =====================================================

    builder.add_edge(
        "analyst",
        END,
    )

    return builder.compile()