"""
experiment.py

Orchestrates the isolated GA-vs-random-baseline comparison
experiment.

This module is READ-ONLY with respect to the completed LangGraph
AgentState: it never writes into `completed_state` and never
overwrites best_chromosome / simulation_state / market_events. It
only reads them, builds one additional random-baseline evaluation
via src.comparison.random_baseline (which never touches GAEngine),
and returns a structured comparison.

Call this AFTER the existing workflow (`graph.invoke(state)`) has
run to completion. It does not participate in the LangGraph
topology and adds no node to the graph.
"""

from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Dict, Optional

from src.comparison.config import ComparisonConfig
from src.comparison.fairness import FairnessValidation, build_fairness_validation
from src.comparison.fingerprint import compute_scenario_fingerprint
from src.comparison.metrics_comparison import (
    ComparisonReport,
    build_comparison_report,
)
from src.comparison.random_baseline import (
    RandomBaselineResult,
    run_random_baseline,
)
from src.rules.liquidity_rules import LiquidityAssessment, LiquidityRules
from src.rules.risk_rules import RiskAssessment, RiskRules


REQUIRED_STATE_FIELDS = (
    "best_chromosome",
    "simulation_state",
    "market_events",
    "trades",
    "simulation_config",
)


@dataclass(slots=True)
class GAVsRandomComparison:

    comparison_report: ComparisonReport

    ga_chromosome: Any

    random_baseline: RandomBaselineResult

    ga_scenario_fingerprint: str

    random_scenario_fingerprint: str

    frozen_market_event_count: int

    ga_liquidity_assessment: Optional[LiquidityAssessment]

    random_liquidity_assessment: Optional[LiquidityAssessment]

    ga_risk_assessment: Optional[RiskAssessment]

    random_risk_assessment: Optional[RiskAssessment]

    fairness_validation: FairnessValidation


def _validate_completed_state(
    completed_state: Dict[str, Any],
) -> None:

    missing = [
        field
        for field in REQUIRED_STATE_FIELDS
        if completed_state.get(field) is None
    ]

    if missing:
        raise RuntimeError(
            "Completed workflow state is missing required field(s) "
            f"for the GA-vs-random comparison: {missing}. "
            "Run the full existing LangGraph workflow "
            "(graph.invoke(...)) to completion before calling "
            "run_ga_vs_random_comparison()."
        )


def run_ga_vs_random_comparison(
    completed_state: Dict[str, Any],
    comparison_config: Optional[ComparisonConfig] = None,
) -> GAVsRandomComparison:
    """
    Build a random-order baseline under the SAME frozen market
    scenario the GA workflow already produced, then compare it
    against the GA-optimized result.

    `completed_state` must be the AgentState dict returned by
    `graph.invoke(...)` after the existing workflow has run to
    completion (Scheduler -> Liquidity -> Risk -> Critic -> Analyst,
    including any reoptimization rounds). This function only reads
    from it -- it never mutates or overwrites any of its keys.
    """

    config = comparison_config or ComparisonConfig()

    _validate_completed_state(completed_state)

    ga_chromosome = completed_state["best_chromosome"]
    ga_simulation_state = completed_state["simulation_state"]
    ga_metrics = ga_simulation_state.analysis_metrics

    if ga_metrics is None:
        raise RuntimeError(
            "GA simulation_state has no analysis_metrics. The "
            "workflow did not complete a valid simulation run."
        )

    # ========================================================
    # CANONICAL FROZEN SCENARIO
    #
    # Sourced from the pre-simulation frozen list scheduler_agent
    # wrote into state["market_events"] (scheduler_agent.py writes
    # this from `normalize_market_events(engine.market_events)`,
    # deep-copied). This is deliberately NOT the post-run timeline
    # copies embedded in state["timeline_summary"].market_events,
    # per the architecture report's fairness invariant.
    # ========================================================
    frozen_market_events = deepcopy(completed_state["market_events"])

    trades = completed_state["trades"]
    simulation_config = completed_state["simulation_config"]

    # Prefer the exact optimization_targets scheduler_agent used to
    # produce best_chromosome.fitness (recorded in scheduler_memory),
    # since state["optimization_targets"] may have already been
    # overwritten by a later critic_agent invocation. Fall back to
    # the top-level state value if scheduler_memory is unavailable.
    scheduler_memory = completed_state.get("scheduler_memory") or {}
    optimization_targets = scheduler_memory.get(
        "optimization_targets",
        completed_state.get("optimization_targets", []),
    )

    # ========================================================
    # RANDOM BASELINE
    #
    # Structurally guaranteed to never instantiate GAEngine, never
    # generate market events, and never accept market_events=None
    # -- see src/comparison/random_baseline.py.
    # ========================================================
    print()
    print("=" * 80)
    print("RANDOM BASELINE: STARTING")
    print("=" * 80)
    print(f"Random seed          : {config.random_seed}")
    print(f"Frozen market events : {len(frozen_market_events)}")
    print(f"Trades               : {len(trades)}")

    random_baseline = run_random_baseline(
        trades=trades,
        simulation_config=simulation_config,
        frozen_market_events=frozen_market_events,
        optimization_targets=optimization_targets,
        random_seed=config.random_seed,
    )

    random_simulation_state = random_baseline.fitness_result.simulation_state
    random_metrics = random_simulation_state.analysis_metrics

    if random_metrics is None:
        raise RuntimeError(
            "Random baseline simulation did not produce "
            "analysis_metrics."
        )

    print()
    print("=" * 80)
    print("RANDOM BASELINE: COMPLETE")
    print("=" * 80)
    print(f"Random baseline fitness : {random_baseline.fitness_result.fitness:.2f}")

    # ========================================================
    # INVARIANT 1: identical frozen market scenario.
    #
    # Fingerprint each side from the MarketEvent list actually held
    # by its own resulting SimulationState (not from the shared
    # source list), so the check proves what each simulator actually
    # received rather than trivially re-hashing the same input.
    # ========================================================
    ga_fingerprint = compute_scenario_fingerprint(
        ga_simulation_state.market_events
    )

    random_fingerprint = compute_scenario_fingerprint(
        random_simulation_state.market_events
    )

    # ========================================================
    # INVARIANT 2: identical trade set.
    # ========================================================
    ga_trade_ids = set(ga_chromosome.trade_order)
    random_trade_ids = set(random_baseline.chromosome.trade_order)

    # ========================================================
    # FAIRNESS VALIDATION
    #
    # Built (and printed) BEFORE the invariants raise, so a failing
    # run's log still shows exactly which check failed.
    # ========================================================
    fairness_validation = build_fairness_validation(
        ga_scenario_fingerprint=ga_fingerprint,
        random_scenario_fingerprint=random_fingerprint,
        ga_trade_ids=ga_trade_ids,
        random_trade_ids=random_trade_ids,
        frozen_market_event_count=len(frozen_market_events),
        random_baseline_market_event_count=len(
            random_simulation_state.market_events
        ),
    )

    print()
    print("=" * 80)
    print("FAIRNESS VALIDATION")
    print("=" * 80)
    for check in fairness_validation.checks:
        status = "PASS" if check.passed else "FAIL"
        print(f"{check.name:<55}: {status}")
        print(f"  {check.detail}")

    if ga_fingerprint != random_fingerprint:
        raise RuntimeError(
            "Scenario fingerprint mismatch between GA and random "
            "baseline. GA and random MUST evaluate under the exact "
            "same frozen market scenario, or the comparison is "
            "meaningless. "
            f"GA fingerprint={ga_fingerprint}, "
            f"random fingerprint={random_fingerprint}."
        )

    if ga_trade_ids != random_trade_ids:
        raise RuntimeError(
            "Trade set mismatch between the GA chromosome and the "
            "random baseline chromosome. Cannot produce a fair "
            "comparison."
        )

    # ========================================================
    # METRICS COMPARISON (deterministic, Python-only)
    # ========================================================
    comparison_report = build_comparison_report(
        ga_metrics=ga_metrics,
        random_metrics=random_metrics,
        ga_fitness=ga_chromosome.fitness,
        random_fitness=random_baseline.fitness_result.fitness,
    )

    # ========================================================
    # OPTIONAL RULE-BASED ASSESSMENT
    #
    # Reuses the existing deterministic rule engines exactly as the
    # liquidity_agent/risk_agent nodes do. No LLM involvement.
    # ========================================================
    ga_liquidity_assessment = None
    random_liquidity_assessment = None
    ga_risk_assessment = None
    random_risk_assessment = None

    if config.include_rule_analysis:
        ga_liquidity_assessment = LiquidityRules.evaluate(ga_metrics)
        random_liquidity_assessment = LiquidityRules.evaluate(random_metrics)
        ga_risk_assessment = RiskRules.evaluate(ga_metrics)
        random_risk_assessment = RiskRules.evaluate(random_metrics)

    return GAVsRandomComparison(
        comparison_report=comparison_report,
        ga_chromosome=ga_chromosome,
        random_baseline=random_baseline,
        ga_scenario_fingerprint=ga_fingerprint,
        random_scenario_fingerprint=random_fingerprint,
        frozen_market_event_count=len(frozen_market_events),
        ga_liquidity_assessment=ga_liquidity_assessment,
        random_liquidity_assessment=random_liquidity_assessment,
        ga_risk_assessment=ga_risk_assessment,
        random_risk_assessment=random_risk_assessment,
        fairness_validation=fairness_validation,
    )
