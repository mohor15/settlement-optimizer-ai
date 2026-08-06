"""
enums.py

Defines all enumerations used throughout the
Settlement Optimization AI project.
"""

from enum import Enum


# =====================================================
# CURRENCIES
# =====================================================

class Currency(str, Enum):

    USD = "USD"

    EUR = "EUR"

    GBP = "GBP"

    JPY = "JPY"

    CHF = "CHF"


# =====================================================
# ASSET TYPES
# =====================================================

class AssetType(str, Enum):

    EQUITY = "Equity"

    BOND = "Bond"

    ETF = "ETF"

    FX = "FX"

    DERIVATIVE = "Derivative"


# =====================================================
# TRADE TYPE
# =====================================================

class TradeType(str, Enum):

    BUY = "BUY"

    SELL = "SELL"


# =====================================================
# PRIORITY
# =====================================================

class Priority(str, Enum):

    LOW = "LOW"

    MEDIUM = "MEDIUM"

    HIGH = "HIGH"


# =====================================================
# SETTLEMENT STATUS
# =====================================================

class SettlementStatus(str, Enum):

    UNKNOWN = "UNKNOWN"

    PENDING = "PENDING"

    SETTLED = "SETTLED"

    FAILED = "FAILED"

    DELAYED = "DELAYED"


# =====================================================
# EVENT TYPES
# =====================================================

class EventType(str, Enum):

    INFO = "INFO"

    MARKET_OPEN = "MARKET_OPEN"

    MARKET_CLOSE = "MARKET_CLOSE"

    VALIDATED = "VALIDATED"

    SETTLED = "SETTLED"

    FAILED = "FAILED"

    DELAYED = "DELAYED"

    BORROWED = "BORROWED"

    BORROW_REPAID = "BORROW_REPAID"

    LIQUIDITY_SHORTAGE = "LIQUIDITY_SHORTAGE"

    DEPENDENCY_BLOCKED = "DEPENDENCY_BLOCKED"

    PENALTY_APPLIED = "PENALTY_APPLIED"

    # =================================================
    # MARKET EVENTS
    # =================================================

    MARKET_STRESS = "MARKET_STRESS"

    LIQUIDITY_INJECTION = "LIQUIDITY_INJECTION"

    CUSTODIAN_OUTAGE = "CUSTODIAN_OUTAGE"

    NETWORK_DELAY = "NETWORK_DELAY"

    FX_DELAY = "FX_DELAY"

    FX_SHOCK = "FX_SHOCK"

    MARKET_RECOVERY = "MARKET_RECOVERY"

    MARKET_SHOCK = "MARKET_SHOCK"

    COUNTERPARTY_FAILURE = "COUNTERPARTY_FAILURE"

    CUSTODIAN_DELAY = "CUSTODIAN_DELAY"