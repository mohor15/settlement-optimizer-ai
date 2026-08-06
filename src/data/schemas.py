"""
schemas.py

Defines the core data models used throughout the
Settlement Optimization AI project.

A Trade represents a settlement obligation that
must be completed before its deadline.

The Trade object owns its own settlement lifecycle.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from src.data.enums import (
    Currency,
    AssetType,
    TradeType,
    Priority,
    SettlementStatus,
)


@dataclass(slots=True)
class Trade:
    """
    Represents one settlement obligation.

    This object stores both the original trade
    information and its current settlement status.
    """

    # ======================================================
    # IDENTIFICATION
    # ======================================================

    trade_id: str

    # ======================================================
    # FINANCIAL INFORMATION
    # ======================================================

    asset: str

    asset_type: AssetType

    trade_type: TradeType

    currency: Currency

    amount: float

    # ======================================================
    # SETTLEMENT CONSTRAINTS
    # ======================================================

    deadline: int

    priority: Priority

    penalty: float

    # ======================================================
    # BUSINESS INFORMATION
    # ======================================================

    client: str

    counterparty: str

    custodian: str

    exchange: str

    region: str

    # ======================================================
    # OPTIONAL FIELDS
    # ======================================================

    dependencies: List[str] = field(
        default_factory=list
    )

    # ======================================================
    # SETTLEMENT LIFECYCLE
    # ======================================================

    status: SettlementStatus = (

        SettlementStatus.PENDING

    )

    settled_at: Optional[int] = None

    failure_reason: str = ""

    # ======================================================
    # VALIDATION
    # ======================================================

    def __post_init__(
        self,
    ) -> None:
        """
        Validate trade fields after object creation.
        """

        if not self.trade_id:

            raise ValueError(
                "Trade ID cannot be empty."
            )

        if self.amount <= 0:

            raise ValueError(
                "Trade amount must be greater than zero."
            )

        if self.deadline < 0:

            raise ValueError(
                "Deadline cannot be negative."
            )

        if self.penalty < 0:

            raise ValueError(
                "Penalty cannot be negative."
            )

        if not self.asset:

            raise ValueError(
                "Asset cannot be empty."
            )

        if not self.client:

            raise ValueError(
                "Client cannot be empty."
            )

        if not self.counterparty:

            raise ValueError(
                "Counterparty cannot be empty."
            )

        if not self.custodian:

            raise ValueError(
                "Custodian cannot be empty."
            )

        if not self.exchange:

            raise ValueError(
                "Exchange cannot be empty."
            )

        if not self.region:

            raise ValueError(
                "Region cannot be empty."
            )

    # ======================================================
    # REPRESENTATION
    # ======================================================

    def __repr__(
        self,
    ) -> str:

        return (

            f"Trade("

            f"id={self.trade_id}, "

            f"asset={self.asset}, "

            f"type={self.trade_type.value}, "

            f"amount={self.amount:,.2f}, "

            f"status={self.status.value}"

            f")"

        )

    # ======================================================
    # HELPER METHODS
    # ======================================================

    @property
    def is_pending(
        self,
    ) -> bool:

        return (

            self.status
            == SettlementStatus.PENDING

        )

    @property
    def is_settled(
        self,
    ) -> bool:

        return (

            self.status
            == SettlementStatus.SETTLED

        )

    @property
    def is_failed(
        self,
    ) -> bool:

        return (

            self.status
            == SettlementStatus.FAILED

        )

    @property
    def is_delayed(
        self,
    ) -> bool:

        return (

            self.status
            == SettlementStatus.DELAYED

        )

    @property
    def is_completed(
        self,
    ) -> bool:

        return self.status in (

            SettlementStatus.SETTLED,

            SettlementStatus.FAILED,

        )