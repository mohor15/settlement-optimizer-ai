"""
state.py

Shared LangGraph workflow state.
"""

from typing import Any, Dict, List, TypedDict


class AgentState(
    TypedDict,
    total=False,
):

    # ======================================================
    # USER INPUT
    # ======================================================

    user_query: str

    # ======================================================
    # INPUT DATA
    # ======================================================

    trades: List[Any]

    simulation_config: Any

    ga_config: Any

    # ======================================================
    # OPTIMIZATION
    # ======================================================

    best_chromosome: Any

    optimization_targets: List[str]

    # ======================================================
    # FROZEN MARKET SCENARIO
    # ======================================================

    market_events: List[Any]

    # ======================================================
    # SIMULATION
    # ======================================================

    simulation_state: Any

    # ======================================================
    # TIMELINE
    # ======================================================

    timeline_summary: Any

    event_timeline: str

    # ======================================================
    # WORKFLOW
    # ======================================================

    next_agent: str

    last_route: str

    analysis: str

    final_report: str

    messages: List[Any]

    # ======================================================
    # REOPTIMIZATION
    # ======================================================

    reoptimization_count: int

    # ======================================================
    # AGENT MEMORIES
    # ======================================================

    scheduler_memory: Dict[str, Any]

    liquidity_memory: Dict[str, Any]

    risk_memory: Dict[str, Any]

    critic_memory: Dict[str, Any]

    analyst_memory: Dict[str, Any]

    # ======================================================
    # COMPLETION FLAGS
    # ======================================================

    liquidity_complete: bool

    risk_complete: bool

    critic_complete: bool

    analyst_complete: bool

    # ======================================================
    # CRITIC
    # ======================================================

    critic_decision: str

    critic_complete: bool