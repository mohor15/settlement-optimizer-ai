"""
test_simulator_edge_cases.py

Integration tests for important settlement simulator failure and recovery scenarios.
"""

from src.config.simulation_config import SimulationConfig
from src.data.enums import (
    AssetType,
    Currency,
    EventType,
    Priority,
    SettlementStatus,
    TradeType,
)
from src.data.schemas import Trade
from src.simulation.simulator import SettlementSimulator


def create_test_config():
    return SimulationConfig(
        initial_cash=100000.0,
        borrowing_rate=0.0002,
        borrowing_enabled=True,
        enable_market_events=False,
        random_seed=42,
        clock_tick_minutes=1,
    )


def create_trade(
    trade_id,
    trade_type=TradeType.BUY,
    amount=1000.0,
    currency=Currency.USD,
    deadline=100,
    penalty=100.0,
    dependencies=None,
    region="EMEA",
    custodian="TEST_CUSTODIAN",
):
    return Trade(
        trade_id=trade_id,
        asset="TEST_ASSET",
        asset_type=AssetType.EQUITY,
        trade_type=trade_type,
        currency=currency,
        amount=amount,
        deadline=deadline,
        priority=Priority.MEDIUM,
        penalty=penalty,
        client="TEST_CLIENT",
        counterparty="TEST_COUNTERPARTY",
        custodian=custodian,
        exchange="TEST_EXCHANGE",
        region=region,
        dependencies=(dependencies if dependencies is not None else []),
    )


def test_buy_trade_settles():
    simulator = SettlementSimulator(create_test_config())
    trade = create_trade("BUY_001")
    simulator.load_trades([trade])
    state = simulator.run()
    result = state.get_trade("BUY_001")
    assert result.status == SettlementStatus.SETTLED
    assert state.settled_count == 1
    assert state.failed_count == 0


def test_sell_trade_settles_without_initial_cash():
    config = create_test_config()
    config.initial_cash = 0.0
    simulator = SettlementSimulator(config)
    trade = create_trade("SELL_001", trade_type=TradeType.SELL)
    simulator.load_trades([trade])
    state = simulator.run()
    result = state.get_trade("SELL_001")
    assert result.status == SettlementStatus.SETTLED


def test_deadline_failure():
    simulator = SettlementSimulator(create_test_config())
    trade = create_trade("DEADLINE_001", deadline=0)
    simulator.load_trades([trade])
    state = simulator.run()
    result = state.get_trade("DEADLINE_001")
    assert result.status == SettlementStatus.FAILED
    assert "deadline" in result.failure_reason.lower()
    assert state.failed_count == 1


def test_dependency_blocks_until_dependency_settles():
    simulator = SettlementSimulator(create_test_config())
    first = create_trade("DEPENDENCY_A", amount=1000.0)
    second = create_trade("DEPENDENCY_B", amount=1000.0, dependencies=["DEPENDENCY_A"])
    simulator.load_trades([first, second])
    state = simulator.run()
    first_result = state.get_trade("DEPENDENCY_A")
    second_result = state.get_trade("DEPENDENCY_B")
    assert first_result.status == SettlementStatus.SETTLED
    assert second_result.status == SettlementStatus.SETTLED
    assert second_result.settled_at >= first_result.settled_at


def test_dependency_order_is_respected():
    simulator = SettlementSimulator(create_test_config())
    dependent = create_trade("DEPENDENT", dependencies=["PREREQUISITE"])
    prerequisite = create_trade("PREREQUISITE")
    simulator.load_trades([dependent, prerequisite])
    state = simulator.run()
    assert state.get_trade("PREREQUISITE").status == SettlementStatus.SETTLED
    assert state.get_trade("DEPENDENT").status == SettlementStatus.SETTLED


def test_insufficient_liquidity_can_trigger_borrowing():
    config = create_test_config()
    config.initial_cash = 100.0
    config.borrowing_enabled = True
    simulator = SettlementSimulator(config)
    trade = create_trade("BORROW_001", amount=10000.0, penalty=100.0)
    simulator.load_trades([trade])
    state = simulator.run()
    result = state.get_trade("BORROW_001")
    assert result.status == SettlementStatus.SETTLED
    assert state.metrics.borrowed_cash > 0
    assert state.metrics.borrowing_cost > 0


def test_insufficient_liquidity_can_cause_failure_when_borrowing_disabled():
    config = create_test_config()
    config.initial_cash = 100.0
    config.borrowing_enabled = False
    simulator = SettlementSimulator(config)
    trade = create_trade("NO_BORROW_001", amount=10000.0)
    simulator.load_trades([trade])
    state = simulator.run()
    result = state.get_trade("NO_BORROW_001")
    assert result.status == SettlementStatus.FAILED


def test_market_events_disabled_are_not_generated():
    config = create_test_config()
    config.enable_market_events = False
    simulator = SettlementSimulator(config)
    trade = create_trade("NO_MARKET_EVENTS")
    simulator.load_trades([trade])
    state = simulator.run()
    generated_market_events = [
        event
        for event in state.event_log.events
        if event.event_type
        in {
            EventType.MARKET_STRESS,
            EventType.CUSTODIAN_OUTAGE,
            EventType.FX_DELAY,
            EventType.MARKET_SHOCK,
            EventType.LIQUIDITY_INJECTION,
            EventType.MARKET_RECOVERY,
        }
    ]
    assert generated_market_events == []


def test_final_state_has_no_unresolved_trades():
    simulator = SettlementSimulator(create_test_config())
    trades = [
        create_trade("FINAL_001"),
        create_trade("FINAL_002"),
        create_trade("FINAL_003", trade_type=TradeType.SELL),
    ]
    simulator.load_trades(trades)
    state = simulator.run()
    assert state.pending_count == 0
    assert state.delayed_count == 0
    assert state.settled_count + state.failed_count == state.total_trades
