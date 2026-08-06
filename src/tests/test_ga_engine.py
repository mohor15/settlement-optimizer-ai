"""
test_ga_engine.py

Tests for the Genetic Algorithm optimization engine.

These tests verify:

1. The GA can be constructed with valid trades.
2. The GA returns a valid Chromosome.
3. The chromosome contains exactly the supplied trade IDs.
4. The GA is deterministic with a fixed random seed.
5. The chromosome fitness is evaluated.
"""

import pytest

from src.config.simulation_config import (
    SimulationConfig,
)

from src.data.enums import (
    AssetType,
    Currency,
    Priority,
    TradeType,
)

from src.data.schemas import (
    Trade,
)

from src.optimization.ga_config import (
    GAConfig,
)

from src.optimization.ga_engine import (
    GAEngine,
)

from src.optimization.chromosome import (
    Chromosome,
)


# =========================================================
# TEST DATA HELPERS
# =========================================================


def create_test_trades():
    """
    Create a small deterministic set of trades.

    The trades are deliberately simple so that the test
    focuses on the GA rather than complex market behaviour.
    """

    return [

        Trade(

            trade_id="GA_TRADE_001",

            asset="TEST_ASSET_A",

            asset_type=AssetType.EQUITY,

            trade_type=TradeType.BUY,

            currency=Currency.USD,

            amount=1000.0,

            deadline=100,

            priority=Priority.HIGH,

            penalty=100.0,

            client="TEST_CLIENT",

            counterparty="TEST_COUNTERPARTY",

            custodian="TEST_CUSTODIAN",

            exchange="TEST_EXCHANGE",

            region="EMEA",

        ),

        Trade(

            trade_id="GA_TRADE_002",

            asset="TEST_ASSET_B",

            asset_type=AssetType.EQUITY,

            trade_type=TradeType.SELL,

            currency=Currency.USD,

            amount=2000.0,

            deadline=120,

            priority=Priority.MEDIUM,

            penalty=100.0,

            client="TEST_CLIENT",

            counterparty="TEST_COUNTERPARTY",

            custodian="TEST_CUSTODIAN",

            exchange="TEST_EXCHANGE",

            region="EMEA",

        ),

        Trade(

            trade_id="GA_TRADE_003",

            asset="TEST_ASSET_C",

            asset_type=AssetType.EQUITY,

            trade_type=TradeType.BUY,

            currency=Currency.USD,

            amount=500.0,

            deadline=150,

            priority=Priority.LOW,

            penalty=50.0,

            client="TEST_CLIENT",

            counterparty="TEST_COUNTERPARTY",

            custodian="TEST_CUSTODIAN",

            exchange="TEST_EXCHANGE",

            region="EMEA",

        ),

    ]


def create_simulation_config():
    """
    Create a deterministic simulation configuration.

    Market events are disabled so that the GA test is not
    affected by random market-event generation.
    """

    return SimulationConfig(

        market_open=0,

        market_close=480,

        clock_tick_minutes=1,

        initial_cash=100000.0,

        borrowing_enabled=True,

        borrowing_rate=0.0002,

        allow_partial_settlement=False,

        auto_borrow=True,

        random_seed=42,

        verbose=False,

        enable_market_events=False,

        market_event_probability=0.0,

    )


def create_ga_config():
    """
    Create a small GA configuration suitable for testing.

    We deliberately use a small population and a small number
    of generations so the test remains fast.
    """

    return GAConfig(

        population_size=10,

        generations=5,

        elitism_count=2,

        tournament_size=3,

        crossover_rate=0.90,

        mutation_rate=0.10,

        random_seed=42,

        verbose=False,

        report_interval=1,

    )


# =========================================================
# TEST 1
# =========================================================


def test_ga_engine_can_be_created():
    """
    The GA engine should initialize successfully with:

    - valid trades
    - a valid simulation configuration
    - a valid GA configuration
    """

    trades = create_test_trades()

    simulation_config = create_simulation_config()

    ga_config = create_ga_config()

    engine = GAEngine(

        trades,

        simulation_config,

        ga_config,

    )

    assert engine is not None

    assert engine.trades == trades

    assert engine.simulation_config == simulation_config

    assert engine.ga_config == ga_config


# =========================================================
# TEST 2
# =========================================================


def test_ga_engine_returns_a_chromosome():
    """
    Running the GA should return a Chromosome object.
    """

    trades = create_test_trades()

    engine = GAEngine(

        trades,

        create_simulation_config(),

        create_ga_config(),

    )

    best_chromosome = engine.run()

    assert isinstance(

        best_chromosome,

        Chromosome,

    )


# =========================================================
# TEST 3
# =========================================================


def test_ga_chromosome_contains_all_trade_ids():
    """
    The optimized chromosome must contain every trade
    exactly once.

    This verifies that the GA does not lose trades or
    duplicate trades during crossover and mutation.
    """

    trades = create_test_trades()

    expected_trade_ids = {

        trade.trade_id

        for trade in trades

    }

    engine = GAEngine(

        trades,

        create_simulation_config(),

        create_ga_config(),

    )

    best_chromosome = engine.run()

    actual_trade_ids = set(

        best_chromosome.order

    )

    assert actual_trade_ids == expected_trade_ids

    assert len(

        best_chromosome.order

    ) == len(expected_trade_ids)

    assert len(

        set(best_chromosome.order)

    ) == len(best_chromosome.order)


# =========================================================
# TEST 4
# =========================================================


def test_ga_chromosome_fitness_is_evaluated():
    """
    The GA must evaluate the final chromosome.

    A chromosome with no fitness value would indicate that
    the optimization pipeline did not actually evaluate the
    candidate solution.
    """

    trades = create_test_trades()

    engine = GAEngine(

        trades,

        create_simulation_config(),

        create_ga_config(),

    )

    best_chromosome = engine.run()

    assert best_chromosome.fitness is not None

    assert isinstance(

        best_chromosome.fitness,

        (int, float),

    )


# =========================================================
# TEST 5
# =========================================================


def test_ga_is_deterministic_with_fixed_seed():
    """
    Two independent GA runs with the same:

    - trades
    - simulation configuration
    - GA configuration
    - random seed

    should produce the same optimized chromosome.

    Reproducibility is especially important in financial
    optimization because the result should be auditable.
    """

    trades_one = create_test_trades()

    trades_two = create_test_trades()

    simulation_config_one = create_simulation_config()

    simulation_config_two = create_simulation_config()

    ga_config_one = create_ga_config()

    ga_config_two = create_ga_config()

    engine_one = GAEngine(

        trades_one,

        simulation_config_one,

        ga_config_one,

    )

    engine_two = GAEngine(

        trades_two,

        simulation_config_two,

        ga_config_two,

    )

    result_one = engine_one.run()

    result_two = engine_two.run()

    assert result_one.order == result_two.order

    assert result_one.fitness == pytest.approx(

        result_two.fitness

    )