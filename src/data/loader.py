"""
loader.py

Loads Trade objects from CSV files.

This module reconstructs Trade dataclass objects from
previously exported datasets.

Responsibilities
----------------
- Read CSV datasets
- Reconstruct Trade objects
- Convert strings into Enum values
- Restore settlement lifecycle information
"""

import csv
from pathlib import Path
from typing import List

from src.data.schemas import Trade

from src.data.enums import (
    Currency,
    AssetType,
    TradeType,
    Priority,
    SettlementStatus,
)


class TradeLoader:
    """
    Loads Trade datasets from CSV files.
    """

    @staticmethod
    def load_from_csv(
        input_file: str,
    ) -> List[Trade]:
        """
        Load Trade objects from a CSV file.

        Parameters
        ----------
        input_file : str
            Path to the CSV file.

        Returns
        -------
        List[Trade]
            List of reconstructed Trade objects.
        """

        input_path = Path(input_file)

        if not input_path.exists():
            raise FileNotFoundError(
                f"File not found: {input_path}"
            )

        trades: List[Trade] = []

        with input_path.open(
            mode="r",
            newline="",
            encoding="utf-8",
        ) as csvfile:

            reader = csv.DictReader(csvfile)

            for row in reader:

                dependencies = (
                    row["dependencies"].split(";")
                    if row.get("dependencies")
                    else []
                )

                trade = Trade(

                    # =====================================
                    # Identification
                    # =====================================

                    trade_id=row["trade_id"],

                    # =====================================
                    # Financial Information
                    # =====================================

                    asset=row["asset"],

                    asset_type=AssetType(
                        row["asset_type"]
                    ),

                    trade_type=TradeType(
                        row["trade_type"]
                    ),

                    currency=Currency(
                        row["currency"]
                    ),

                    amount=float(
                        row["amount"]
                    ),

                    # =====================================
                    # Settlement Constraints
                    # =====================================

                    deadline=int(
                        row["deadline"]
                    ),

                    priority=Priority(
                        row["priority"]
                    ),

                    penalty=float(
                        row["penalty"]
                    ),

                    dependencies=dependencies,

                    # =====================================
                    # Business Information
                    # =====================================

                    client=row["client"],

                    counterparty=row["counterparty"],

                    custodian=row["custodian"],

                    exchange=row["exchange"],

                    region=row["region"],

                    # =====================================
                    # Settlement Lifecycle
                    # =====================================

                    status=SettlementStatus(
                        row.get(
                            "status",
                            "PENDING",
                        )
                    ),

                    settled_at=(
                        int(row["settled_at"])
                        if row.get("settled_at")
                        else None
                    ),

                    failure_reason=row.get(
                        "failure_reason",
                        "",
                    ),
                )

                trades.append(trade)

        return trades