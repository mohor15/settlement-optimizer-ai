"""
fairness.py

Deterministic fairness validation for the GA-vs-random-baseline
comparison experiment.

Every check here is derived directly from data already produced by
src.comparison.experiment / random_baseline -- nothing is inferred,
estimated, or LLM-generated. A check is structural (introspects the
random_baseline module itself) or data-driven (compares fingerprints
/ trade sets / event counts already computed by the experiment).
"""

from dataclasses import dataclass
from typing import Iterable, List, Set

from src.comparison import random_baseline as random_baseline_module


@dataclass(slots=True)
class FairnessCheck:

    name: str

    passed: bool

    detail: str


@dataclass(slots=True)
class FairnessValidation:

    checks: List[FairnessCheck]

    @property
    def all_passed(self) -> bool:
        return all(check.passed for check in self.checks)


def build_fairness_validation(
    *,
    ga_scenario_fingerprint: str,
    random_scenario_fingerprint: str,
    ga_trade_ids: Iterable[str],
    random_trade_ids: Iterable[str],
    frozen_market_event_count: int,
    random_baseline_market_event_count: int,
) -> FairnessValidation:

    same_scenario = ga_scenario_fingerprint == random_scenario_fingerprint

    same_trade_set = set(ga_trade_ids) == set(random_trade_ids)

    # Structural check: the random-baseline module must be
    # incapable of running the GA. This mirrors
    # test_random_baseline_module_never_references_ga_engine in
    # src/tests/test_comparison.py.
    used_gaengine = (
        "GAEngine" in dir(random_baseline_module)
        or "GAEngine" in random_baseline_module.__dict__
    )

    used_fitness_evaluator = "FitnessEvaluator" in dir(random_baseline_module)

    same_frozen_events = (
        same_scenario
        and frozen_market_event_count == random_baseline_market_event_count
    )

    checks = [
        FairnessCheck(
            name="Same market scenario",
            passed=same_scenario,
            detail=(
                "GA and random baseline scenario fingerprints match."
                if same_scenario
                else "GA and random baseline scenario fingerprints DIFFER."
            ),
        ),
        FairnessCheck(
            name="Same trade set",
            passed=same_trade_set,
            detail=(
                "GA and random baseline evaluated the identical set "
                "of trade IDs."
                if same_trade_set
                else "GA and random baseline evaluated DIFFERENT "
                "trade ID sets."
            ),
        ),
        FairnessCheck(
            name="Random baseline used GAEngine",
            passed=not used_gaengine,
            detail=(
                "src.comparison.random_baseline does not import or "
                "reference GAEngine."
                if not used_gaengine
                else "src.comparison.random_baseline references "
                "GAEngine -- fairness violated."
            ),
        ),
        FairnessCheck(
            name="Random baseline used FitnessEvaluator",
            passed=used_fitness_evaluator,
            detail=(
                "src.comparison.random_baseline evaluates the random "
                "ordering via FitnessEvaluator."
                if used_fitness_evaluator
                else "src.comparison.random_baseline does not "
                "reference FitnessEvaluator."
            ),
        ),
        FairnessCheck(
            name="Random baseline used the same frozen market events",
            passed=same_frozen_events,
            detail=(
                f"Both sides evaluated under "
                f"{frozen_market_event_count} frozen market event(s)."
                if same_frozen_events
                else "Frozen market event count/content differs "
                "between GA and random baseline."
            ),
        ),
    ]

    return FairnessValidation(checks=checks)


# ============================================================
# DISTRIBUTION VARIANT (GA vs MANY random baselines)
#
# Same spirit as build_fairness_validation() above, extended to
# verify the invariants hold across every one of the N random runs,
# not just one. Additive only -- build_fairness_validation() and its
# callers are untouched.
# ============================================================

def build_distribution_fairness_validation(
    *,
    ga_scenario_fingerprint: str,
    random_scenario_fingerprints: List[str],
    ga_trade_ids: Iterable[str],
    random_trade_id_sets: List[Set[str]],
    simulation_configs_identical: bool,
    optimization_targets_identical: bool,
    all_metrics_are_settlement_metrics: bool,
    frozen_market_event_count: int,
    random_baseline_market_event_counts: List[int],
) -> FairnessValidation:

    ga_trade_id_set = set(ga_trade_ids)

    same_scenario = all(
        fingerprint == ga_scenario_fingerprint
        for fingerprint in random_scenario_fingerprints
    )

    same_trade_set = all(
        trade_ids == ga_trade_id_set for trade_ids in random_trade_id_sets
    )

    same_frozen_events = same_scenario and all(
        count == frozen_market_event_count
        for count in random_baseline_market_event_counts
    )

    used_gaengine = (
        "GAEngine" in dir(random_baseline_module)
        or "GAEngine" in random_baseline_module.__dict__
    )

    used_fitness_evaluator = "FitnessEvaluator" in dir(random_baseline_module)

    num_runs = len(random_scenario_fingerprints)

    checks = [
        FairnessCheck(
            name="Identical frozen market scenario",
            passed=same_scenario,
            detail=(
                f"All {num_runs} random run(s) share the GA's frozen "
                "scenario fingerprint."
                if same_scenario
                else "At least one random run's scenario fingerprint "
                "DIFFERS from the GA's frozen scenario."
            ),
        ),
        FairnessCheck(
            name="Identical trade set",
            passed=same_trade_set,
            detail=(
                f"All {num_runs} random run(s) evaluated the "
                "identical set of trade IDs as the GA."
                if same_trade_set
                else "At least one random run evaluated a DIFFERENT "
                "trade ID set than the GA."
            ),
        ),
        FairnessCheck(
            name="Identical simulation config",
            passed=simulation_configs_identical,
            detail=(
                "Every random run was evaluated with the exact same "
                "SimulationConfig the GA used (unmutated across runs)."
                if simulation_configs_identical
                else "SimulationConfig differed or was mutated across "
                "random runs."
            ),
        ),
        FairnessCheck(
            name="Identical optimisation targets",
            passed=optimization_targets_identical,
            detail=(
                "Every random run was evaluated with the exact same "
                "optimization_targets the GA used."
                if optimization_targets_identical
                else "optimization_targets differed or was mutated "
                "across random runs."
            ),
        ),
        FairnessCheck(
            name="Same metrics pipeline",
            passed=all_metrics_are_settlement_metrics,
            detail=(
                "Every random run produced its metrics via "
                "SettlementSimulator -> MetricsEngine.compute() "
                "(the same SettlementMetrics pipeline the GA uses), "
                "through FitnessEvaluator.evaluate()."
                if all_metrics_are_settlement_metrics
                else "At least one random run did not produce a "
                "SettlementMetrics instance via the standard pipeline."
            ),
        ),
        FairnessCheck(
            name="Same FitnessEvaluator",
            passed=used_fitness_evaluator,
            detail=(
                "src.comparison.random_baseline evaluates every "
                "random ordering via FitnessEvaluator."
                if used_fitness_evaluator
                else "src.comparison.random_baseline does not "
                "reference FitnessEvaluator."
            ),
        ),
        FairnessCheck(
            name="No GAEngine",
            passed=not used_gaengine,
            detail=(
                "src.comparison.random_baseline does not import or "
                "reference GAEngine for any random run."
                if not used_gaengine
                else "src.comparison.random_baseline references "
                "GAEngine -- fairness violated."
            ),
        ),
    ]

    return FairnessValidation(checks=checks)
