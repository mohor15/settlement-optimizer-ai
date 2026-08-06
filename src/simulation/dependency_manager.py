"""
dependency_manager.py

Responsible for validating settlement dependencies.

A trade may only settle if every trade listed in its
dependency list has already been successfully settled.

The DependencyManager knows NOTHING about:

- cash
- borrowing
- penalties
- deadlines

It only validates dependency constraints.
"""

from typing import List

from src.data.schemas import Trade
from src.simulation.state import SimulationState


class DependencyManager:
    """
    Validates trade dependencies.
    """

    # =====================================================
    # PUBLIC API
    # =====================================================

    def can_settle(
        self,
        trade: Trade,
        state: SimulationState,
    ) -> bool:
        """
        Returns True if every dependency has settled.
        """

        return len(
            self.get_unresolved_dependencies(
                trade,
                state,
            )
        ) == 0

    # =====================================================
    # UNRESOLVED DEPENDENCIES
    # =====================================================

    def get_unresolved_dependencies(
        self,
        trade: Trade,
        state: SimulationState,
    ) -> List[str]:
        """
        Return all dependency IDs that have not yet settled.
        """

        unresolved = []

        settled = state.settled_trade_ids

        for dependency in trade.dependencies:

            if dependency not in settled:

                unresolved.append(dependency)

        return unresolved

    # =====================================================
    # VALIDATION
    # =====================================================

    def dependency_count(
        self,
        trade: Trade,
    ) -> int:
        """
        Return the number of dependencies.
        """

        return len(trade.dependencies)

    def has_dependencies(
        self,
        trade: Trade,
    ) -> bool:
        """
        Return True if the trade depends on
        other trades.
        """
       
        return len(trade.dependencies) > 0
    # to figure out if a trade can settle, we need to check if all of its dependencies have settled. This is done by checking the list of dependencies against the list of settled trades in the simulation state. If any dependency has not settled, the trade cannot settle.