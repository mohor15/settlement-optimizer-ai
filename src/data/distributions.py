"""
distributions.py

Statistical sampling functions used throughout the
Settlement Optimization AI project.

This module is responsible ONLY for generating realistic values.
It never creates Trade objects.
"""

import random

from src.data.constants import (
    STOCKS,
    BONDS,
    ETFS,
    FX_INSTRUMENTS,
    CLIENTS,
    COUNTERPARTIES,
    CUSTODIANS,
    EXCHANGES,
    REGIONS,
)

from src.data.enums import (
    AssetType,
    Currency,
    Priority,
    TradeType,
)

# ==========================================================
# MODULE-LEVEL SAMPLING TABLES
# ==========================================================

ASSET_GROUPS = [
    (STOCKS, AssetType.EQUITY),
    (BONDS, AssetType.BOND),
    (ETFS, AssetType.ETF),
    (FX_INSTRUMENTS, AssetType.FX),
]

ASSET_WEIGHTS = [
    0.55,
    0.20,
    0.15,
    0.10,
]

CURRENCIES = [
    Currency.USD,
    Currency.EUR,
    Currency.JPY,
    Currency.GBP,
    Currency.CHF,
]

CURRENCY_WEIGHTS = [
    0.50,
    0.20,
    0.15,
    0.10,
    0.05,
]

PRIORITIES = [
    Priority.LOW,
    Priority.MEDIUM,
    Priority.HIGH,
]

PRIORITY_WEIGHTS = [
    0.15,
    0.65,
    0.20,
]

# ==========================================================
# ASSET SAMPLING
# ==========================================================


def sample_asset() -> tuple[str, AssetType]:
    """
    Sample a realistic financial instrument.

    Returns
    -------
    tuple[str, AssetType]
        (asset_name, asset_type)
    """

    assets, asset_type = random.choices(
        ASSET_GROUPS,
        weights=ASSET_WEIGHTS,
        k=1,
    )[0]

    asset = random.choice(assets)

    return asset, asset_type


# ==========================================================
# TRADE TYPE
# ==========================================================


def sample_trade_type() -> TradeType:
    """
    Sample whether the trade is a BUY or SELL.
    """

    return random.choice(list(TradeType))


# ==========================================================
# CURRENCY
# ==========================================================


def sample_currency() -> Currency:
    """
    Sample the settlement currency.
    """

    return random.choices(
        CURRENCIES,
        weights=CURRENCY_WEIGHTS,
        k=1,
    )[0]


# ==========================================================
# PRIORITY
# ==========================================================


def sample_priority() -> Priority:
    """
    Sample the business priority.
    """

    return random.choices(
        PRIORITIES,
        weights=PRIORITY_WEIGHTS,
        k=1,
    )[0]


# ==========================================================
# TRADE AMOUNT
# ==========================================================


def sample_trade_amount() -> float:
    """
    Sample a realistic trade amount.

    Uses a log-normal distribution because
    small trades are common while very large
    trades are relatively rare.
    """

    amount = random.lognormvariate(
        14.5,
        1.0,
    )

    amount = max(
        50_000,
        amount,
    )

    amount = min(
        50_000_000,
        amount,
    )

    return round(amount, 2)


# ==========================================================
# DEADLINE
# ==========================================================


def sample_deadline() -> int:
    """
    Sample a settlement deadline measured
    as minutes after market open.

    Returns
    -------
    int
        Value between 0 and 480 minutes.
    """

    return random.randint(
        0,
        480,
    )


# ==========================================================
# PENALTY
# ==========================================================


def sample_penalty() -> float:
    """
    Sample the penalty incurred if a trade
    misses settlement.
    """

    penalty = random.lognormvariate(
        9.5,
        0.8,
    )

    penalty = max(
        1_000,
        penalty,
    )

    penalty = min(
        100_000,
        penalty,
    )

    return round(
        penalty,
        2,
    )


# ==========================================================
# CLIENT
# ==========================================================


def sample_client() -> str:
    """
    Sample an institutional client.
    """

    return random.choice(CLIENTS)


# ==========================================================
# COUNTERPARTY
# ==========================================================


def sample_counterparty() -> str:
    """
    Sample a counterparty bank.
    """

    return random.choice(COUNTERPARTIES)


# ==========================================================
# CUSTODIAN
# ==========================================================


def sample_custodian() -> str:
    """
    Sample a settlement custodian.
    """

    return random.choice(CUSTODIANS)


# ==========================================================
# EXCHANGE
# ==========================================================


def sample_exchange() -> str:
    """
    Sample the execution exchange.
    """

    return random.choice(EXCHANGES)


# ==========================================================
# REGION
# ==========================================================


def sample_region() -> str:
    """
    Sample the geographic region.
    """

    return random.choice(REGIONS)