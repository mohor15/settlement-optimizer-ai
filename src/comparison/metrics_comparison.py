"""
metrics_comparison.py

Builds a robust, generic comparison between two SettlementMetrics
objects: one produced by the GA-optimized run, one produced by a
random-order baseline run under the identical frozen market
scenario.

The comparison introspects SettlementMetrics' dataclass fields, so
any numeric metric that exists today -- or is added later to
src/analytics/metrics_engine.py -- is picked up automatically.
Nothing here is hard-coded to a small subset of fields.
"""

import dataclasses
import math
from dataclasses import dataclass
from typing import Any, List, Optional

from src.analytics.metrics_engine import SettlementMetrics


# ============================================================
# DIRECTIONALITY
# ============================================================
#
# Every numeric SettlementMetrics field falls into one of three
# buckets:
#
# 1. LOWER_IS_BETTER   - a smaller value is a better outcome
#                        (e.g. failed_trades, total_penalty).
# 2. NEUTRAL_METRICS   - describes the scenario/inputs rather than
#                        an ordering-dependent outcome (e.g. the
#                        frozen scenario's own event counts, or raw
#                        cash-flow figures whose "better" direction
#                        is context-dependent and would be
#                        misleading to label automatically).
# 3. everything else   - treated as "higher is better" by default
#                        (e.g. settlement_rate, cash_buffer).
#
# This mirrors the same weighting logic FitnessEvaluator already
# encodes (settlement/liquidity up, failures/penalties down) so the
# comparison's interpretation stays consistent with how fitness
# itself is scored.
# ============================================================

LOWER_IS_BETTER = {
    "failed_trades",
    "delayed_trades",
    "failure_rate",
    "delay_rate",
    "borrowed_cash",
    "borrowing_cost",
    "borrowing_events",
    "liquidity_shortages",
    "dependency_blocks",
    "unresolved_dependency_blocks",
    "missed_deadlines",
    "total_penalty",
    "peak_cash_usage",
}

NEUTRAL_METRICS = {
    # Same trade set by construction (Invariant 2) -> always equal.
    "total_trades",
    # Same SimulationConfig input, not an ordering outcome.
    "initial_cash",
    # Raw cash-flow figures: direction depends on *why* cash moved,
    # not just magnitude. cash_buffer / liquidity_ratio / borrowed_cash
    # already capture the meaningful liquidity outcomes.
    "available_cash",
    "cash_inflow",
    "cash_outflow",
    "net_cash_flow",
    # The frozen market scenario is identical for GA and random
    # (Invariant 1) and these counts are driven purely by the
    # scenario's timeline, not by trade ordering.
    "market_events",
    "processed_market_events",
    "market_stress_events",
    "custodian_outages",
    "liquidity_injections",
    "market_recoveries",
    "disruptive_market_events",
}


@dataclass(slots=True)
class MetricComparison:

    metric_name: str

    ga_value: Any

    random_value: Any

    difference: Optional[float]

    percentage_change: Optional[float]

    direction: str  # "GA_BETTER" | "RANDOM_BETTER" | "EQUAL" | "NEUTRAL"


@dataclass(slots=True)
class ComparisonReport:

    rows: List[MetricComparison]

    ga_fitness: float

    random_fitness: float

    fitness_difference: float

    ga_metrics: SettlementMetrics

    random_metrics: SettlementMetrics


def _is_numeric(value: Any) -> bool:
    # bool is a subclass of int in Python; booleans are intentionally
    # included here (e.g. borrowing_events) and reported as 0/1.
    return isinstance(value, (int, float))


def _safe_difference(
    ga_value: float,
    random_value: float,
) -> Optional[float]:

    if math.isinf(ga_value) or math.isinf(random_value):
        return None

    return random_value - ga_value


def _safe_percentage_change(
    ga_value: float,
    random_value: float,
) -> Optional[float]:
    """
    Percentage change of the random value relative to the GA value.

    Returns None (rather than raising or producing inf/NaN) when the
    GA value is zero or either value is infinite -- both cases where
    a percentage change is not mathematically meaningful.
    """

    if math.isinf(ga_value) or math.isinf(random_value):
        return None

    if ga_value == 0:
        return None

    return ((random_value - ga_value) / abs(ga_value)) * 100.0


def _direction(
    metric_name: str,
    ga_value: Any,
    random_value: Any,
) -> str:

    if metric_name in NEUTRAL_METRICS:
        return "NEUTRAL"

    if ga_value == random_value:
        return "EQUAL"

    lower_is_better = metric_name in LOWER_IS_BETTER

    ga_is_better = (
        ga_value < random_value
        if lower_is_better
        else ga_value > random_value
    )

    return "GA_BETTER" if ga_is_better else "RANDOM_BETTER"


def build_comparison_report(
    ga_metrics: SettlementMetrics,
    random_metrics: SettlementMetrics,
    ga_fitness: float,
    random_fitness: float,
) -> ComparisonReport:
    """
    Compare every numeric field of two SettlementMetrics instances.

    Non-numeric fields (there are none today, but this stays
    defensive against future additions) are skipped rather than
    guessed at.
    """

    rows: List[MetricComparison] = []

    for field in dataclasses.fields(ga_metrics):

        name = field.name

        ga_value = getattr(ga_metrics, name)
        random_value = getattr(random_metrics, name)

        if not (_is_numeric(ga_value) and _is_numeric(random_value)):
            continue

        ga_numeric = float(ga_value)
        random_numeric = float(random_value)

        rows.append(
            MetricComparison(
                metric_name=name,
                ga_value=ga_value,
                random_value=random_value,
                difference=_safe_difference(
                    ga_numeric,
                    random_numeric,
                ),
                percentage_change=_safe_percentage_change(
                    ga_numeric,
                    random_numeric,
                ),
                direction=_direction(
                    name,
                    ga_value,
                    random_value,
                ),
            )
        )

    return ComparisonReport(
        rows=rows,
        ga_fitness=ga_fitness,
        random_fitness=random_fitness,
        fitness_difference=random_fitness - ga_fitness,
        ga_metrics=ga_metrics,
        random_metrics=random_metrics,
    )
