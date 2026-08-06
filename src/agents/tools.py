"""
tools.py

Tool functions exposed to the agentic workflow.

These functions wrap the simulator, genetic algorithm,
analysis, and reporting modules.

Agents never interact with the simulator directly.
Instead, they invoke these tools.
"""

from typing import List

from src.data.schemas import Trade

from src.config.simulation_config import SimulationConfig

from src.simulation.simulator import SettlementSimulator

from src.analysis.reporter import SimulationReporter

from src.analysis.statistics import Statistics

from src.optimization.ga_engine import GAEngine
from src.optimization.ga_config import GAConfig

# ==========================================================
# SIMULATION
# ==========================================================

def run_simulation(
    trades: List[Trade],
    config: SimulationConfig,
):
    """
    Run a settlement simulation.

    Returns
    -------
    SimulationState
    """

    simulator = SettlementSimulator(config)

    simulator.load_trades(trades)

    return simulator.run()


# ==========================================================
# OPTIMIZATION
# ==========================================================

def optimize_schedule(
    trades: List[Trade],
    simulation_config: SimulationConfig,
    ga_config,
):
    """
    Run the Genetic Algorithm.

    Returns
    -------
    best_chromosome
    """

    ga = GAEngine(
        trades=trades,
        simulation_config=simulation_config,
        config=ga_config,
    )

    return ga.run()


# ==========================================================
# REPORT
# ==========================================================

def generate_report(
    simulation_state,
):
    """
    Generate a formatted simulation report.
    """

    reporter = SimulationReporter()

    return reporter.generate_report(
        simulation_state
    )


# ==========================================================
# STATISTICS
# ==========================================================

def generate_statistics(
    simulation_state,
):
    """
    Return simulation statistics.
    """

    return Statistics.full_summary(
        simulation_state
    )


# ==========================================================
# LOOKUP
# ==========================================================

def lookup_trade(
    simulation_state,
    trade_id: str,
):
    """
    Lookup a trade by ID.
    """

    return simulation_state.get_trade(
        trade_id
    )


# ==========================================================
# EVENT HISTORY
# ==========================================================

def trade_history(
    simulation_state,
    trade_id: str,
):
    """
    Return every event related to a trade.
    """

    return simulation_state.event_log.get_events_for_trade(
        trade_id
    )