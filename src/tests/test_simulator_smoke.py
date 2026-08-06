"""
test_smoke.py

End-to-end smoke test for the Settlement Optimization AI project.

This test verifies that the core settlement pipeline can:

1. Create valid Trade objects
2. Load trades into SettlementSimulator
3. Execute the simulation
4. Process settlement lifecycle transitions
5. Handle BUY and SELL trades
6. Use the LiquidityManager
7. Use the Ledger
8. Generate and process market events
9. Produce final settlement metrics
10. End with no unresolved trades

This is intentionally a lightweight integration test.
It is not meant to test every edge case.
"""

from src.config.simulation_config import SimulationConfig

from src.data.enums import (
    Currency,
    AssetType,
    TradeType,
    Priority,
    SettlementStatus,
)

from src.data.schemas import Trade

from src.simulation.simulator import (
    SettlementSimulator,
)


# ==========================================================
# TEST DATA
# ==========================================================


def create_smoke_test_trades():
    """
    Create a small deterministic set of trades.

    The trades deliberately include:

    - BUY trade
    - SELL trade
    - Multiple currencies
    - Different priorities
    - Different regions
    - Different custodians

    This helps verify that the simulator is not only
    handling one trivial trade.
    """

    trades = [

        # --------------------------------------------------
        # BUY TRADE
        # --------------------------------------------------

        Trade(

            trade_id="SMOKE_BUY_001",

            asset="AAPL",

            asset_type=AssetType.EQUITY,

            trade_type=TradeType.BUY,

            currency=Currency.USD,

            amount=10_000.0,

            deadline=300,

            priority=Priority.HIGH,

            penalty=500.0,

            client="Smoke Client 1",

            counterparty="Counterparty A",

            custodian="BNY Mellon",

            exchange="NYSE",

            region="Americas",

        ),

        # --------------------------------------------------
        # SELL TRADE
        # --------------------------------------------------

        Trade(

            trade_id="SMOKE_SELL_001",

            asset="SAP",

            asset_type=AssetType.EQUITY,

            trade_type=TradeType.SELL,

            currency=Currency.EUR,

            amount=5_000.0,

            deadline=300,

            priority=Priority.MEDIUM,

            penalty=300.0,

            client="Smoke Client 2",

            counterparty="Counterparty B",

            custodian="Euroclear",

            exchange="XETRA",

            region="EMEA",

        ),

        # --------------------------------------------------
        # JPY BUY TRADE
        # --------------------------------------------------

        Trade(

            trade_id="SMOKE_BUY_002",

            asset="SONY",

            asset_type=AssetType.EQUITY,

            trade_type=TradeType.BUY,

            currency=Currency.JPY,

            amount=1_000_000.0,

            deadline=400,

            priority=Priority.LOW,

            penalty=1_000.0,

            client="Smoke Client 3",

            counterparty="Counterparty C",

            custodian="State Street",

            exchange="TSE",

            region="APAC",

        ),

    ]

    return trades


# ==========================================================
# CONFIGURATION
# ==========================================================


def create_smoke_test_config():
    """
    Create a deterministic simulation configuration.

    The exact fields below should match the fields defined
    in your SimulationConfig dataclass.
    """

    return SimulationConfig(

        # Initial available USD cash.
        #
        # This is deliberately large enough for the basic
        # smoke test to settle trades without depending
        # on borrowing behavior.
        initial_cash=10_000_000.0,

        # Borrowing configuration.
        borrowing_rate=0.0002,

        borrowing_enabled=True,

        # Deterministic event generation.
        random_seed=42,

        # Enable market events so the event pipeline
        # is also exercised.
        enable_market_events=True,

        # Advance simulation clock by one minute
        # at every loop iteration.
        clock_tick_minutes=1,

    )


# ==========================================================
# MAIN SMOKE TEST
# ==========================================================


def test_end_to_end_settlement_smoke():
    """
    Run a complete end-to-end settlement simulation.
    """

    # ------------------------------------------------------
    # Create configuration
    # ------------------------------------------------------

    config = create_smoke_test_config()

    # ------------------------------------------------------
    # Create trades
    # ------------------------------------------------------

    trades = create_smoke_test_trades()

    # ------------------------------------------------------
    # Verify all trades were created correctly
    # ------------------------------------------------------

    assert len(trades) == 3

    assert all(

        isinstance(
            trade,
            Trade,
        )

        for trade in trades

    )

    # ------------------------------------------------------
    # Create simulator
    # ------------------------------------------------------

    simulator = SettlementSimulator(

        config=config

    )

    # ------------------------------------------------------
    # Load trades
    # ------------------------------------------------------

    simulator.load_trades(

        trades

    )

    # ------------------------------------------------------
    # Verify execution order
    # ------------------------------------------------------

    assert (

        simulator.execution_order

        == [

            "SMOKE_BUY_001",

            "SMOKE_SELL_001",

            "SMOKE_BUY_002",

        ]

    )

    # ------------------------------------------------------
    # Run simulation
    # ------------------------------------------------------

    state = simulator.run()

    # ======================================================
    # BASIC RECONCILIATION
    # ======================================================

    assert (

        state.total_trades

        == 3

    )

    assert (

        state.settled_count

        + state.failed_count

        == state.total_trades

    )

    # ------------------------------------------------------
    # No unresolved trades
    # ------------------------------------------------------

    assert (

        state.pending_count

        == 0

    )

    assert (

        state.delayed_count

        == 0

    )

    # ======================================================
    # TRADE STATUS VALIDATION
    # ======================================================

    for trade in trades:

        assert (

            trade.status

            in {

                SettlementStatus.SETTLED,

                SettlementStatus.FAILED,

            }

        )

    # ======================================================
    # METRICS VALIDATION
    # ======================================================

    metrics = state.metrics

    assert (

        metrics.total_trades

        == 3

    )

    assert (

        metrics.settled_trades

        + metrics.failed_trades

        == 3

    )

    # ======================================================
    # ANALYTICS VALIDATION
    # ======================================================

    assert (

        state.analysis_metrics

        is not None

    )

    # ======================================================
    # EVENT LOG VALIDATION
    # ======================================================

    assert (

        len(

            state.event_log.events

        )

        > 0

    )

    # ======================================================
    # SUCCESS MESSAGE
    # ======================================================

    print()

    print("=" * 70)

    print(

        "SMOKE TEST PASSED"

    )

    print("=" * 70)

    print(

        f"Total trades    : "
        f"{state.total_trades}"

    )

    print(

        f"Settled trades  : "
        f"{state.settled_count}"

    )

    print(

        f"Failed trades   : "
        f"{state.failed_count}"

    )

    print(

        f"Delayed trades  : "
        f"{state.delayed_count}"

    )

    print(

        f"Events recorded : "
        f"{len(state.event_log.events)}"

    )

    print("=" * 70)