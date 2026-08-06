"""
simulation_config.py

Defines all configurable parameters used by the
settlement simulation.
"""

from dataclasses import dataclass


@dataclass(slots=True)
class SimulationConfig:

    # =====================================================
    # MARKET HOURS
    # =====================================================

    market_open: int = 0

    market_close: int = 480

    clock_tick_minutes: int = 1

    # =====================================================
    # LIQUIDITY
    # =====================================================

    initial_cash: float = 35_000_000.0

    borrowing_enabled: bool = True

    borrowing_rate: float = 0.0006

    # =====================================================
    # SETTLEMENT BEHAVIOUR
    # =====================================================

    allow_partial_settlement: bool = False

    auto_borrow: bool = True

    # =====================================================
    # RANDOMNESS
    # =====================================================

    random_seed: int = 42

    # =====================================================
    # OUTPUT
    # =====================================================

    verbose: bool = False

    # =====================================================
    # MARKET EVENTS
    # =====================================================

    enable_market_events: bool = True

    market_event_probability: float = 0.06

    # =====================================================
    # DEMONSTRATION MODE
    # =====================================================

    force_market_events: bool = False