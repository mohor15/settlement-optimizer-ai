"""
exporter.py

Exports Trade objects into CSV files.

This module is responsible ONLY for serialization.
"""

import csv
from dataclasses import asdict
from pathlib import Path
from typing import List

from src.data.schemas import Trade
from enum import Enum


class TradeExporter:
    """
    Handles exporting Trade datasets.
    """

    @staticmethod
    def export_to_csv(
        trades: List[Trade],
        output_file: str,
    ) -> None:
        """
        Export a list of Trade objects to CSV.

        Parameters
        ----------
        trades : List[Trade]
            Trades to export.

        output_file : str
            Output CSV filename.
        """

        if not trades:
            raise ValueError("No trades to export.")

        output_path = Path(output_file)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        rows = []

        for trade in trades:

            row = asdict(trade)

            # Convert Enum objects into strings
            for key, value in row.items():

                if isinstance(value, Enum):
                    row[key] = value.value

            # Dependencies become a semicolon-separated string
            row["dependencies"] = ";".join(
                trade.dependencies
            )

            rows.append(row)

        with open(
            output_path,
            "w",
            newline="",
            encoding="utf-8",
        ) as csvfile:

            writer = csv.DictWriter(
                csvfile,
                fieldnames=rows[0].keys(),
            )

            writer.writeheader()

            writer.writerows(rows)

        print(f"Exported {len(trades)} trades to {output_path}")