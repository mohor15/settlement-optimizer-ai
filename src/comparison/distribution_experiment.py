"""
distribution_experiment.py

Extends the existing GA-vs-random-baseline comparison from a single
random ordering to a full distribution of N independent random
orderings, all evaluated under the exact same frozen market scenario
the GA already produced.

This module is purely additive: it does NOT modify or replace
src.comparison.experiment (the original single-baseline comparison
used by scripts/run_ga_vs_random.py). It reuses the same building
blocks (run_random_baseline, LiquidityRules, RiskRules,
_validate_completed_state) and adds a second, independent workflow
for many random baselines.

Structural safety guarantees (identical in spirit to
random_baseline.py):

- GAEngine is NEVER imported or instantiated for any random run.
- Every random run is evaluated via FitnessEvaluator directly.
- The frozen market scenario is generated exactly once (by the GA
  workflow) and reused, unmodified, for every random run.
- Each random run differs ONLY in trade ordering: the same trades,
  SimulationConfig, and optimization_targets are used every time.

Runs strictly sequentially (no threads/async), since the underlying
market-event/FX engine holds global mutable state and cannot safely
be driven concurrently.
"""

import dataclasses
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from src.analytics.metrics_engine import SettlementMetrics
from src.comparison.distribution_config import DistributionConfig
from src.comparison.experiment import _validate_completed_state
from src.comparison.fairness import (
    FairnessValidation,
    build_distribution_fairness_validation,
)
from src.comparison.fingerprint import compute_scenario_fingerprint
from src.comparison.random_baseline import run_random_baseline
from src.rules.liquidity_rules import LiquidityAssessment, LiquidityRules
from src.rules.risk_rules import RiskAssessment, RiskRules


@dataclass(slots=True)
class RandomRunResult:

    run_id: int

    random_seed: int

    chromosome: Any  # Chromosome

    metrics: SettlementMetrics

    scenario_fingerprint: str

    liquidity_assessment: Optional[LiquidityAssessment]

    risk_assessment: Optional[RiskAssessment]


@dataclass(slots=True)
class GAVsRandomDistribution:

    ga_chromosome: Any  # Chromosome

    ga_metrics: SettlementMetrics

    ga_scenario_fingerprint: str

    ga_liquidity_assessment: Optional[LiquidityAssessment]

    ga_risk_assessment: Optional[RiskAssessment]

    random_runs: List[RandomRunResult]

    fairness_validation: FairnessValidation

    frozen_market_event_count: int

    num_random_baselines: int

    base_random_seed: int


def run_ga_vs_random_distribution(
    completed_state: Dict[str, Any],
    distribution_config: Optional[DistributionConfig] = None,
) -> GAVsRandomDistribution:
    """
    Evaluate `distribution_config.num_random_baselines` independent
    random trade orderings under the SAME frozen market scenario the
    GA workflow already produced, then package them alongside the GA
    result for distribution-level comparison.

    `completed_state` must be the AgentState dict returned by
    `graph.invoke(...)` after the existing workflow has run to
    completion. This function only reads from it -- it never mutates
    or overwrites any of its keys.
    """

    config = distribution_config or DistributionConfig()

    if config.num_random_baselines < 1:
        raise ValueError(
            "num_random_baselines must be >= 1, got "
            f"{config.num_random_baselines}."
        )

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
    # CANONICAL FROZEN SCENARIO / TRADE SET (frozen exactly once,
    # by the GA workflow -- reused unmodified for every random run).
    # ========================================================
    frozen_market_events = deepcopy(completed_state["market_events"])
    trades = completed_state["trades"]
    simulation_config = completed_state["simulation_config"]

    scheduler_memory = completed_state.get("scheduler_memory") or {}
    optimization_targets = scheduler_memory.get(
        "optimization_targets",
        completed_state.get("optimization_targets", []),
    )

    # Snapshots taken BEFORE the loop: used as mutation guards below
    # to prove every random run really did see the identical config
    # and targets, not just assume it.
    simulation_config_snapshot = dataclasses.asdict(simulation_config)
    optimization_targets_snapshot = list(optimization_targets)

    ga_fingerprint = compute_scenario_fingerprint(
        ga_simulation_state.market_events
    )

    ga_trade_ids = set(ga_chromosome.trade_order)

    num_random = config.num_random_baselines

    print()
    print("=" * 80)
    print("RANDOM BASELINE DISTRIBUTION: STARTING")
    print("=" * 80)
    print(f"Number of random orderings : {num_random}")
    print(f"Base random seed           : {config.base_random_seed}")
    print(f"Frozen market events       : {len(frozen_market_events)}")
    print(f"Trades                     : {len(trades)}")

    random_runs: List[RandomRunResult] = []
    random_scenario_fingerprints: List[str] = []
    random_trade_id_sets: List[set] = []
    random_event_counts: List[int] = []

    all_metrics_are_settlement_metrics = True
    simulation_configs_identical = True
    optimization_targets_identical = True

    for offset in range(num_random):

        run_id = offset + 1
        seed = config.base_random_seed + offset

        # Every call receives the SAME trades, SAME simulation_config
        # object, SAME frozen_market_events, and SAME
        # optimization_targets -- only random_seed (and therefore
        # trade ordering) varies across runs.
        baseline = run_random_baseline(
            trades=trades,
            simulation_config=simulation_config,
            frozen_market_events=frozen_market_events,
            optimization_targets=optimization_targets,
            random_seed=seed,
        )

        run_simulation_state = baseline.fitness_result.simulation_state
        run_metrics = run_simulation_state.analysis_metrics

        if run_metrics is None:
            raise RuntimeError(
                f"Random baseline run {run_id} (seed={seed}) did not "
                "produce analysis_metrics."
            )

        if not isinstance(run_metrics, SettlementMetrics):
            all_metrics_are_settlement_metrics = False

        if dataclasses.asdict(simulation_config) != simulation_config_snapshot:
            simulation_configs_identical = False

        if list(optimization_targets) != optimization_targets_snapshot:
            optimization_targets_identical = False

        run_fingerprint = compute_scenario_fingerprint(
            run_simulation_state.market_events
        )

        liquidity_assessment = None
        risk_assessment = None

        if config.include_rule_analysis:
            liquidity_assessment = LiquidityRules.evaluate(run_metrics)
            risk_assessment = RiskRules.evaluate(run_metrics)

        random_runs.append(
            RandomRunResult(
                run_id=run_id,
                random_seed=seed,
                chromosome=baseline.chromosome,
                metrics=run_metrics,
                scenario_fingerprint=run_fingerprint,
                liquidity_assessment=liquidity_assessment,
                risk_assessment=risk_assessment,
            )
        )

        random_scenario_fingerprints.append(run_fingerprint)
        random_trade_id_sets.append(set(baseline.chromosome.trade_order))
        random_event_counts.append(len(run_simulation_state.market_events))

        print(
            f"  run {run_id:>3}/{num_random} "
            f"seed={seed:<8} fitness={baseline.fitness_result.fitness:.2f}"
        )

    print()
    print("=" * 80)
    print("RANDOM BASELINE DISTRIBUTION: COMPLETE")
    print("=" * 80)
    print(f"Random runs evaluated: {len(random_runs)}")

    # ========================================================
    # FAIRNESS VALIDATION (built and printed BEFORE aborting, so a
    # failing run's log still shows exactly which check failed).
    # ========================================================
    fairness_validation = build_distribution_fairness_validation(
        ga_scenario_fingerprint=ga_fingerprint,
        random_scenario_fingerprints=random_scenario_fingerprints,
        ga_trade_ids=ga_trade_ids,
        random_trade_id_sets=random_trade_id_sets,
        simulation_configs_identical=simulation_configs_identical,
        optimization_targets_identical=optimization_targets_identical,
        all_metrics_are_settlement_metrics=all_metrics_are_settlement_metrics,
        frozen_market_event_count=len(frozen_market_events),
        random_baseline_market_event_counts=random_event_counts,
    )

    print()
    print("=" * 80)
    print("FAIRNESS VALIDATION (DISTRIBUTION)")
    print("=" * 80)
    for check in fairness_validation.checks:
        status = "PASS" if check.passed else "FAIL"
        print(f"{check.name:<55}: {status}")
        print(f"  {check.detail}")

    if not fairness_validation.all_passed:
        failed_names = [
            check.name for check in fairness_validation.checks if not check.passed
        ]
        raise RuntimeError(
            "Fairness validation FAILED for the GA-vs-random "
            f"distribution experiment: {failed_names}. Aborting -- "
            "this would not be a fair, apples-to-apples comparison."
        )

    # ========================================================
    # GA RULE-BASED ASSESSMENT (same rule engines used per random run
    # above -- no LLM involvement anywhere in this module).
    # ========================================================
    ga_liquidity_assessment = None
    ga_risk_assessment = None

    if config.include_rule_analysis:
        ga_liquidity_assessment = LiquidityRules.evaluate(ga_metrics)
        ga_risk_assessment = RiskRules.evaluate(ga_metrics)

    return GAVsRandomDistribution(
        ga_chromosome=ga_chromosome,
        ga_metrics=ga_metrics,
        ga_scenario_fingerprint=ga_fingerprint,
        ga_liquidity_assessment=ga_liquidity_assessment,
        ga_risk_assessment=ga_risk_assessment,
        random_runs=random_runs,
        fairness_validation=fairness_validation,
        frozen_market_event_count=len(frozen_market_events),
        num_random_baselines=num_random,
        base_random_seed=config.base_random_seed,
    )
