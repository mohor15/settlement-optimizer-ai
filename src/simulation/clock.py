"""
clock.py

Maintains the simulated market clock.

The SimulationClock is responsible ONLY for tracking
simulation time.

It does NOT make settlement decisions.
"""

from dataclasses import dataclass

from src.config.simulation_config import SimulationConfig


@dataclass(slots=True)
class SimulationClock:
    """
    Represents the simulated market clock.
    """

    market_open: int = 0

    market_close: int = 480

    current_time: int = 0

    # =====================================================
    # CONSTRUCTION
    # =====================================================

    @classmethod
    def from_config(
        cls,
        config: SimulationConfig,
    ) -> "SimulationClock":
        """
        Create a clock from the global simulation
        configuration.
        """

        return cls(

            market_open=config.market_open,

            market_close=config.market_close,

            current_time=config.market_open,

        )

    # =====================================================
    # CLOCK CONTROL
    # =====================================================

    def reset(self) -> None:
        """
        Reset the clock to market open.
        """

        self.current_time = (
            self.market_open
        )

    # -----------------------------------------------------

    def tick(
        self,
        minutes: int = 1,
    ) -> None:
        """
        Advance the simulation clock.
        """

        if minutes < 0:

            raise ValueError(

                "Clock cannot move backwards."

            )

        self.current_time += minutes

    # =====================================================
    # STATUS
    # =====================================================

    @property
    def market_is_open(self) -> bool:
        """
        Return True while the market is open.

        The market remains open through the
        configured market_close timestamp.
        """

        return (

            self.market_open

            <= self.current_time

            <= self.market_close

        )

    # -----------------------------------------------------

    def has_passed_deadline(
        self,
        deadline: int,
    ) -> bool:
        """
        Determine whether a trade deadline has
        been reached or passed.

        Deadline semantics
        ------------------
        A trade must settle strictly before its
        deadline.

        Therefore:

            current_time < deadline
                -> deadline still valid

            current_time >= deadline
                -> deadline reached/passed

        Example:

            current_time = 0
            deadline = 0

            0 >= 0
            -> True

            Therefore the trade fails.
        """

        return (

            self.current_time

            >= deadline

        )

    # =====================================================
    # FORMATTING
    # =====================================================

    def format_time(self) -> str:
        """
        Return the simulation time as HH:MM.

        The simulation clock is interpreted as
        minutes after 09:00.
        """

        total_minutes = (

            9 * 60

            + self.current_time

        )

        hours = (

            total_minutes

            // 60

        )

        minutes = (

            total_minutes

            % 60

        )

        return (

            f"{hours:02d}:"
            f"{minutes:02d}"

        )