"""
test_liquidity_manager.py

Focused tests for liquidity evaluation and borrowing decisions.

These tests verify:
- sufficient liquidity
- SELL trades requiring no upfront cash
- borrowing-disabled failures
- economically justified borrowing
- economically unjustified borrowing
- market-stress liquidity buffers
"""

import pytest

from src.data.enums import AssetType, Currency, Priority, TradeType
from src.data.schemas import Trade
from src.simulation.ledger import Ledger
from src.simulation.liquidity_manager import LiquidityManager


# =========================================================
# TEST DATA FACTORIES
# =========================================================

def create_buy_trade(
    trade_id: str = "LIQ_TEST_001",
    amount: float = 1000.0,
    currency: Currency = Currency.USD,
    penalty: float = 100.0,
) -> Trade:
    """Create a standard BUY trade for liquidity tests."""
    return Trade(
        trade_id=trade_id,
        asset="TEST_ASSET",
        asset_type=AssetType.EQUITY,
        trade_type=TradeType.BUY,
        currency=currency,
        amount=amount,
        deadline=100,
        priority=Priority.MEDIUM,
        penalty=penalty,
        client="TEST_CLIENT",
        counterparty="TEST_COUNTERPARTY",
        custodian="TEST_CUSTODIAN",
        exchange="TEST_EXCHANGE",
        region="EMEA",
    )


def create_sell_trade() -> Trade:
    """Create a standard SELL trade that generates cash rather than requiring upfront liquidity."""
    return Trade(
        trade_id="LIQ_SELL_001",
        asset="TEST_ASSET",
        asset_type=AssetType.EQUITY,
        trade_type=TradeType.SELL,
        currency=Currency.USD,
        amount=1000.0,
        deadline=100,
        priority=Priority.MEDIUM,
        penalty=100.0,
        client="TEST_CLIENT",
        counterparty="TEST_COUNTERPARTY",
        custodian="TEST_CUSTODIAN",
        exchange="TEST_EXCHANGE",
        region="EMEA",
    )


def create_ledger(initial_cash: float = 10_000.0) -> Ledger:
    """
    Create a Ledger using the current Ledger API.

    Important:
    - available_cash is an init=False field.
    - Must NOT be passed into Ledger().
    - Correct constructor argument is initial_cash.
    """
    return Ledger(initial_cash=initial_cash)


# =========================================================
# LIQUIDITY TESTS
# =========================================================

def test_sufficient_liquidity_allows_settlement():
    """BUY trade with sufficient cash should settle without borrowing."""
    manager = LiquidityManager(borrowing_rate=0.0002, borrowing_enabled=True)
    trade = create_buy_trade(amount=1000.0)
    ledger = create_ledger(initial_cash=5000.0)

    decision = manager.evaluate(trade, ledger)

    assert decision.can_settle is True
    assert decision.borrowed is False
    assert decision.borrow_amount == pytest.approx(0.0)
    assert decision.borrowing_cost == pytest.approx(0.0)


def test_sell_trade_does_not_require_upfront_liquidity():
    """SELL trade should execute even with zero cash, since it generates liquidity."""
    manager = LiquidityManager(borrowing_rate=0.0002, borrowing_enabled=False)
    trade = create_sell_trade()
    ledger = create_ledger(initial_cash=0.0)

    decision = manager.evaluate(trade, ledger)

    assert decision.can_settle is True
    assert decision.borrowed is False
    assert decision.borrow_amount == pytest.approx(0.0)
    assert decision.borrowing_cost == pytest.approx(0.0)


def test_borrowing_disabled_rejects_shortfall():
    """BUY trade requiring more cash than available should fail when borrowing is disabled."""
    manager = LiquidityManager(borrowing_rate=0.0002, borrowing_enabled=False)
    trade = create_buy_trade(amount=10_000.0, penalty=100.0)
    ledger = create_ledger(initial_cash=1_000.0)

    decision = manager.evaluate(trade, ledger)

    assert decision.can_settle is False
    assert decision.borrowed is False
    assert decision.borrow_amount == pytest.approx(0.0)
    assert "disabled" in decision.reason.lower()


def test_borrowing_is_used_when_cost_is_below_penalty():
    """Borrowing should be accepted when borrowing cost < failure penalty."""
    manager = LiquidityManager(borrowing_rate=0.0002, borrowing_enabled=True)
    trade = create_buy_trade(amount=10_000.0, penalty=100.0)
    ledger = create_ledger(initial_cash=1_000.0)

    decision = manager.evaluate(trade, ledger)

    assert decision.can_settle is True
    assert decision.borrowed is True
    assert decision.borrow_amount == pytest.approx(9_000.0)
    assert decision.borrowing_cost == pytest.approx(1.8)


def test_borrowing_is_rejected_when_cost_exceeds_penalty():
    """Borrowing should be rejected when borrowing cost > penalty."""
    manager = LiquidityManager(borrowing_rate=1.0, borrowing_enabled=True)
    trade = create_buy_trade(amount=10_000.0, penalty=100.0)
    ledger = create_ledger(initial_cash=1_000.0)

    decision = manager.evaluate(trade, ledger)

    assert decision.can_settle is False
    assert decision.borrowed is False
    assert decision.borrow_amount == pytest.approx(0.0)
    assert "rejected" in decision.reason.lower()


def test_market_stress_buffer_increases_required_cash():
    """Market stress buffer increases required cash, causing settlement failure when borrowing is disabled."""
    manager = LiquidityManager(borrowing_rate=0.0002, borrowing_enabled=False)
    trade = create_buy_trade(amount=1_000.0)
    ledger = create_ledger(initial_cash=1_050.0)

    # Before buffer
    decision_before = manager.evaluate(trade, ledger)
    assert decision_before.can_settle is True

    # After buffer
    manager.extra_buffer = 0.20
    decision_after = manager.evaluate(trade, ledger)
    assert decision_after.can_settle is False
