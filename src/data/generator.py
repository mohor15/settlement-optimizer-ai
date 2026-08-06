"""
generator.py

Generates synthetic trade datasets for the settlement
optimization project.

The TradeGenerator is responsible for:

- Creating many Trade objects
- Generating realistic trade dependencies
- Returning a list of Trade objects

It does NOT save data to disk or perform validation.
"""

import random
from typing import List

from src.data.schemas import Trade
from src.data.trade_factory import TradeFactory
from src.data.generation_config import GenerationConfig


class TradeGenerator:
    """
    Generates synthetic datasets of financial trades.
    """

    def __init__(self, config: GenerationConfig):
        """
        Initialize the generator.

        Parameters
        ----------
        config : GenerationConfig
            Configuration for dataset generation.
        """

        self.config = config

        self.factory = TradeFactory(
            seed=config.random_seed
        )

    # --------------------------------------------------------
    # Dependency Generation
    # --------------------------------------------------------

    def _generate_dependencies(
        self,
        trade_number: int,
    ) -> List[str]:
        """
        Generate dependencies for a trade.

        A trade may depend only on earlier trades.
        This guarantees that dependency cycles
        cannot occur.
        """

        if trade_number == 1:
            return []

        if random.random() > self.config.dependency_probability:
            return []

        max_possible = min(
            self.config.max_dependencies,
            trade_number - 1,
        )

        num_dependencies = random.randint(
            1,
            max_possible,
        )

        dependency_numbers = random.sample(
            range(1, trade_number),
            num_dependencies,
        )

        dependency_numbers.sort()

        return [
            f"T{number:06d}"
            for number in dependency_numbers
        ]

    # --------------------------------------------------------
    # Dataset Generation
    # --------------------------------------------------------

    def generate_dataset(
        self,
    ) -> List[Trade]:
        """
        Generate an entire synthetic settlement dataset.
        """

        trades = []

        for trade_number in range(
            1,
            self.config.num_trades + 1,
        ):

            dependencies = self._generate_dependencies(
                trade_number
            )

            trade = self.factory.create_trade(
                trade_number=trade_number,
                dependencies=dependencies,
            )

            trades.append(trade)

        return trades

    # --------------------------------------------------------
    # Dataset Summary
    # --------------------------------------------------------

    def summary(
        self,
        trades: List[Trade],
    ) -> None:
        """
        Print simple dataset statistics.
        """

        print("=" * 60)
        print("Synthetic Trade Dataset Summary")
        print("=" * 60)

        print(f"Total Trades : {len(trades)}")

        dependency_count = sum(
            len(t.dependencies)
            for t in trades
        )

        print(f"Total Dependencies : {dependency_count}")

        average = (
            dependency_count / len(trades)
            if trades
            else 0
        )

        print(
            f"Average Dependencies per Trade : {average:.2f}"
        )

        print("=" * 60)