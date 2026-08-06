"""
test_comparison.py

Tests for the isolated GA-vs-random-baseline comparison experiment
(src/comparison/*).

These tests verify:

1. Random ordering is reproducible with the same seed.
2. Different seeds can produce different orderings.
3. The random baseline uses the same trade IDs as the input trades.
4. Scenario fingerprints match for content-identical event lists
   (and differ for content-different ones).
5. The random-baseline module never references GAEngine.
6. run_random_baseline requires an explicit frozen market scenario
   (rejects market_events=None).
7. run_ga_vs_random_comparison does not mutate the completed
   workflow state it is given.
8. Comparison metrics (difference / direction) are computed
   correctly for known inputs.
9. Zero-denominator percentage changes do not crash.
10. This file complements (not replaces) the existing suite --
    the existing tests are run separately and unmodified.
"""

from copy import deepcopy

import pytest

from src.config.simulation_config import SimulationConfig
from src.data.enums import (
    AssetType,
    Currency,
    EventType,
    Priority,
    TradeType,
)
from src.data.schemas import Trade
from src.optimization.chromosome import Chromosome
from src.simulation.events import MarketEvent

from src.comparison import random_baseline as random_baseline_module
from src.comparison.experiment import (
    _validate_completed_state,
    run_ga_vs_random_comparison,
)
from src.comparison.fingerprint import compute_scenario_fingerprint
from src.comparison.metrics_comparison import build_comparison_report
from src.comparison.random_baseline import (
    build_random_order,
    run_random_baseline,
)
from src.analytics.metrics_engine import SettlementMetrics


# ============================================================
# TEST DATA HELPERS
# ============================================================

def create_test_trades():
    """A small, deterministic set of trades for comparison tests."""

    return [
        Trade(
            trade_id=f"CMP_TRADE_{i:03d}",
            asset=f"TEST_ASSET_{i}",
            asset_type=AssetType.EQUITY,
            trade_type=TradeType.BUY if i % 2 == 0 else TradeType.SELL,
            currency=Currency.USD,
            amount=1000.0 * (i + 1),
            deadline=100 + i * 10,
            priority=Priority.MEDIUM,
            penalty=50.0,
            client="TEST_CLIENT",
            counterparty="TEST_COUNTERPARTY",
            custodian="TEST_CUSTODIAN",
            exchange="TEST_EXCHANGE",
            region="EMEA",
        )
        for i in range(6)
    ]


def create_test_market_events():
    """A small, fixed frozen market scenario for comparison tests."""

    return [
        MarketEvent(
            timestamp=30,
            event_type=EventType.MARKET_STRESS,
            severity=0.6,
            description="Test market stress event.",
            metadata={"region": "EMEA"},
        ),
        MarketEvent(
            timestamp=200,
            event_type=EventType.MARKET_RECOVERY,
            severity=0.2,
            description="Test market recovery event.",
            metadata={},
        ),
    ]


def create_simulation_config():

    return SimulationConfig(
        initial_cash=500_000.0,
        borrowing_enabled=True,
        borrowing_rate=0.0002,
        random_seed=42,
        verbose=False,
        enable_market_events=True,
    )


# ============================================================
# 1. REPRODUCIBILITY
# ============================================================

def test_random_order_is_reproducible_with_same_seed():

    trade_ids = [trade.trade_id for trade in create_test_trades()]

    order_one = build_random_order(trade_ids, random_seed=7)
    order_two = build_random_order(trade_ids, random_seed=7)

    assert order_one == order_two


# ============================================================
# 2. DIFFERENT SEEDS
# ============================================================

def test_different_seeds_can_produce_different_orderings():

    trade_ids = [trade.trade_id for trade in create_test_trades()]

    order_one = build_random_order(trade_ids, random_seed=1)
    order_two = build_random_order(trade_ids, random_seed=2)

    assert order_one != order_two


# ============================================================
# 3. SAME TRADE IDS
# ============================================================

def test_random_baseline_uses_same_trade_ids():

    trades = create_test_trades()

    baseline = run_random_baseline(
        trades=trades,
        simulation_config=create_simulation_config(),
        frozen_market_events=create_test_market_events(),
        optimization_targets=[],
        random_seed=99,
    )

    expected_ids = {trade.trade_id for trade in trades}
    actual_ids = set(baseline.chromosome.trade_order)

    assert actual_ids == expected_ids
    assert len(baseline.chromosome.trade_order) == len(trades)


# ============================================================
# 4. SCENARIO FINGERPRINTS
# ============================================================

def test_scenario_fingerprints_match_for_identical_content():

    events = create_test_market_events()

    fingerprint_one = compute_scenario_fingerprint(deepcopy(events))
    fingerprint_two = compute_scenario_fingerprint(deepcopy(events))

    assert fingerprint_one == fingerprint_two


def test_scenario_fingerprints_differ_for_different_content():

    events = create_test_market_events()

    modified_events = deepcopy(events)
    modified_events[0].severity = 0.99

    fingerprint_original = compute_scenario_fingerprint(events)
    fingerprint_modified = compute_scenario_fingerprint(modified_events)

    assert fingerprint_original != fingerprint_modified


# ============================================================
# 5. NEVER INSTANTIATES GAEngine
# ============================================================

def test_random_baseline_module_never_references_ga_engine():
    """
    The random-baseline module must be structurally incapable of
    running the GA: it must not import GAEngine at all.
    """

    assert "GAEngine" not in dir(random_baseline_module)
    assert "ga_engine" not in random_baseline_module.__dict__


# ============================================================
# 6. FROZEN SCENARIO IS EXPLICITLY REQUIRED
# ============================================================

def test_random_baseline_rejects_missing_market_events():

    trades = create_test_trades()

    with pytest.raises(ValueError):
        run_random_baseline(
            trades=trades,
            simulation_config=create_simulation_config(),
            frozen_market_events=None,
            optimization_targets=[],
            random_seed=1,
        )


# ============================================================
# 7. COMPARISON DOES NOT MUTATE COMPLETED STATE
# ============================================================

def test_comparison_does_not_mutate_completed_state():

    trades = create_test_trades()
    market_events = create_test_market_events()
    simulation_config = create_simulation_config()

    ga_chromosome = Chromosome(
        trade_order=[trade.trade_id for trade in trades],
        fitness=42.5,
    )

    # Build a real simulation_state for the "GA" side by reusing
    # the random-baseline helper directly (this is only test setup,
    # not GAEngine) so ga_metrics/market_events are realistic.
    ga_side = run_random_baseline(
        trades=trades,
        simulation_config=simulation_config,
        frozen_market_events=market_events,
        optimization_targets=[],
        random_seed=123,
    )

    ga_chromosome.fitness = ga_side.fitness_result.fitness

    completed_state = {
        "best_chromosome": ga_chromosome,
        "simulation_state": ga_side.fitness_result.simulation_state,
        "market_events": deepcopy(market_events),
        "trades": trades,
        "simulation_config": simulation_config,
        "optimization_targets": [],
        "scheduler_memory": {"optimization_targets": []},
    }

    snapshot = deepcopy(
        {
            "best_chromosome_fitness": completed_state["best_chromosome"].fitness,
            "best_chromosome_order": list(
                completed_state["best_chromosome"].trade_order
            ),
            "market_events_count": len(completed_state["market_events"]),
            "trades_count": len(completed_state["trades"]),
        }
    )

    best_chromosome_identity = id(completed_state["best_chromosome"])
    simulation_state_identity = id(completed_state["simulation_state"])
    market_events_identity = id(completed_state["market_events"])

    run_ga_vs_random_comparison(completed_state)

    assert completed_state["best_chromosome"].fitness == (
        snapshot["best_chromosome_fitness"]
    )
    assert list(completed_state["best_chromosome"].trade_order) == (
        snapshot["best_chromosome_order"]
    )
    assert len(completed_state["market_events"]) == (
        snapshot["market_events_count"]
    )
    assert len(completed_state["trades"]) == snapshot["trades_count"]

    # The comparison must not have replaced any of these objects.
    assert id(completed_state["best_chromosome"]) == best_chromosome_identity
    assert id(completed_state["simulation_state"]) == simulation_state_identity
    assert id(completed_state["market_events"]) == market_events_identity


def test_validate_completed_state_raises_on_missing_fields():

    with pytest.raises(RuntimeError):
        _validate_completed_state({"best_chromosome": object()})


# ============================================================
# 8. METRICS COMPARISON CORRECTNESS
# ============================================================

def _make_metrics(**overrides) -> SettlementMetrics:

    base = dict(
        total_trades=10,
        settled_trades=9,
        failed_trades=1,
        delayed_trades=0,
        settlement_rate=90.0,
        failure_rate=10.0,
        delay_rate=0.0,
        initial_cash=100_000.0,
        available_cash=90_000.0,
        cash_inflow=5_000.0,
        cash_outflow=15_000.0,
        net_cash_flow=-10_000.0,
        peak_cash_usage=20_000.0,
        cash_buffer=70_000.0,
        borrowed_cash=0.0,
        borrowing_cost=0.0,
        liquidity_shortages=0,
        liquidity_ratio=4.5,
        dependency_blocks=0,
        unresolved_dependency_blocks=0,
        missed_deadlines=0,
        total_penalty=100.0,
        borrowing_events=False,
        market_events=2,
        market_stress_events=1,
        custodian_outages=0,
        liquidity_injections=0,
        market_recoveries=1,
        processed_market_events=2,
        disruptive_market_events=1,
    )

    base.update(overrides)

    return SettlementMetrics(**base)


def test_comparison_report_computes_direction_correctly():

    ga_metrics = _make_metrics(failed_trades=0, settled_trades=10, settlement_rate=100.0)
    random_metrics = _make_metrics(failed_trades=2, settled_trades=8, settlement_rate=80.0)

    report = build_comparison_report(
        ga_metrics=ga_metrics,
        random_metrics=random_metrics,
        ga_fitness=95.0,
        random_fitness=60.0,
    )

    rows_by_name = {row.metric_name: row for row in report.rows}

    # Lower is better: GA has fewer failed trades -> GA_BETTER.
    assert rows_by_name["failed_trades"].direction == "GA_BETTER"
    assert rows_by_name["failed_trades"].difference == pytest.approx(2.0)

    # Higher is better: GA has a higher settlement rate -> GA_BETTER.
    assert rows_by_name["settlement_rate"].direction == "GA_BETTER"

    # Scenario-descriptive field: always NEUTRAL regardless of values.
    assert rows_by_name["total_trades"].direction == "NEUTRAL"

    assert report.fitness_difference == pytest.approx(-35.0)


def test_comparison_report_random_better_direction():

    ga_metrics = _make_metrics(borrowed_cash=5_000.0)
    random_metrics = _make_metrics(borrowed_cash=0.0)

    report = build_comparison_report(
        ga_metrics=ga_metrics,
        random_metrics=random_metrics,
        ga_fitness=50.0,
        random_fitness=80.0,
    )

    rows_by_name = {row.metric_name: row for row in report.rows}

    # Lower is better: random has less borrowed cash -> RANDOM_BETTER.
    assert rows_by_name["borrowed_cash"].direction == "RANDOM_BETTER"


# ============================================================
# 9. ZERO-DENOMINATOR SAFETY
# ============================================================

def test_zero_denominator_percentage_change_does_not_crash():

    ga_metrics = _make_metrics(total_penalty=0.0, borrowed_cash=0.0)
    random_metrics = _make_metrics(total_penalty=50.0, borrowed_cash=10.0)

    report = build_comparison_report(
        ga_metrics=ga_metrics,
        random_metrics=random_metrics,
        ga_fitness=100.0,
        random_fitness=90.0,
    )

    rows_by_name = {row.metric_name: row for row in report.rows}

    # GA value of 0 -> percentage change must be None, not crash.
    assert rows_by_name["total_penalty"].percentage_change is None
    assert rows_by_name["borrowed_cash"].percentage_change is None

    # Differences remain computable even when percentage isn't.
    assert rows_by_name["total_penalty"].difference == pytest.approx(50.0)


def test_infinite_liquidity_ratio_does_not_crash():

    ga_metrics = _make_metrics(liquidity_ratio=float("inf"), peak_cash_usage=0.0)
    random_metrics = _make_metrics(liquidity_ratio=3.0, peak_cash_usage=1000.0)

    report = build_comparison_report(
        ga_metrics=ga_metrics,
        random_metrics=random_metrics,
        ga_fitness=100.0,
        random_fitness=90.0,
    )

    rows_by_name = {row.metric_name: row for row in report.rows}

    assert rows_by_name["liquidity_ratio"].difference is None
    assert rows_by_name["liquidity_ratio"].percentage_change is None
    # inf is still "higher is better" -> GA_BETTER.
    assert rows_by_name["liquidity_ratio"].direction == "GA_BETTER"


# ============================================================
# END-TO-END: full comparison via run_ga_vs_random_comparison
# ============================================================

def test_end_to_end_comparison_matches_and_reports_fingerprints():

    trades = create_test_trades()
    market_events = create_test_market_events()
    simulation_config = create_simulation_config()

    ga_chromosome = Chromosome(
        trade_order=[trade.trade_id for trade in trades],
    )

    ga_side = run_random_baseline(
        trades=trades,
        simulation_config=simulation_config,
        frozen_market_events=market_events,
        optimization_targets=[],
        random_seed=1,
    )

    ga_chromosome.fitness = ga_side.fitness_result.fitness

    completed_state = {
        "best_chromosome": ga_chromosome,
        "simulation_state": ga_side.fitness_result.simulation_state,
        "market_events": deepcopy(market_events),
        "trades": trades,
        "simulation_config": simulation_config,
        "optimization_targets": [],
        "scheduler_memory": {"optimization_targets": []},
    }

    comparison = run_ga_vs_random_comparison(completed_state)

    assert comparison.ga_scenario_fingerprint == (
        comparison.random_scenario_fingerprint
    )
    assert comparison.frozen_market_event_count == len(market_events)
    assert comparison.ga_liquidity_assessment is not None
    assert comparison.ga_risk_assessment is not None
