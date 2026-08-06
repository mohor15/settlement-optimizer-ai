"""
dependency_graph.py

Represents trade settlement dependencies as a
Directed Acyclic Graph (DAG).

The graph is used by the settlement simulator
to efficiently determine which trades are
eligible for settlement.
"""

from collections import defaultdict
from typing import Dict, List, Set

from src.data.schemas import Trade


class DependencyGraph:
    """
    Stores dependency relationships between trades.
    """

    def __init__(self):

        # Parent -> Children
        self.forward: Dict[str, List[str]] = defaultdict(list)

        # Child -> Parents
        self.reverse: Dict[str, List[str]] = defaultdict(list)

    # ---------------------------------------------------------

    def add_trade(
        self,
        trade: Trade,
    ):
        """
        Add one trade and its dependency relationships.
        """

        trade_id = trade.trade_id

        if trade_id not in self.forward:
            self.forward[trade_id] = []

        if trade_id not in self.reverse:
            self.reverse[trade_id] = []

        for dependency in trade.dependencies:

            self.forward[dependency].append(trade_id)

            self.reverse[trade_id].append(dependency)

    # ---------------------------------------------------------

    def parents(
        self,
        trade_id: str,
    ) -> List[str]:

        return self.reverse.get(
            trade_id,
            [],
        )

    # ---------------------------------------------------------

    def children(
        self,
        trade_id: str,
    ) -> List[str]:

        return self.forward.get(
            trade_id,
            [],
        )

    # ---------------------------------------------------------

    def ready(
        self,
        trade_id: str,
        settled: Set[str],
    ) -> bool:
        """
        Returns True if every dependency
        has already settled.
        """

        for dependency in self.parents(trade_id):

            if dependency not in settled:

                return False

        return True