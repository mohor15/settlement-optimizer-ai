"""
scheduler_agent.py

Runs the Genetic Algorithm to optimize settlement ordering.

The same frozen market scenario is reused across reoptimization.

Architectural rule:

Scheduler owns market scenario creation.
Liquidity and Risk consume the scenario.
Critic evaluates the result.
Reoptimization reuses the same canonical MarketEvent objects.
"""

from copy import deepcopy

from src.agents.state import AgentState
from src.optimization.ga_engine import GAEngine
from src.optimization.fitness import FitnessEvaluator
from src.simulation.market_event_utils import normalize_market_events


def scheduler_agent(state: AgentState):
    print()
    print(">>> Scheduler started")

    # ========================================================
    # 1. READ WORKFLOW INPUTS
    # ========================================================
    trades = deepcopy(state["trades"])
    simulation_config = state["simulation_config"]
    ga_config = deepcopy(state["ga_config"])
    reoptimization_count = state.get("reoptimization_count", 0)
    optimization_targets = deepcopy(state.get("optimization_targets", []))
    raw_market_events = state.get("market_events", None)

    # ========================================================
    # 2. NORMALIZE FROZEN SCENARIO
    # ========================================================
    if raw_market_events is None:
        existing_market_events = None
    else:
        print()
        print(">>> Normalizing existing frozen market scenario...")
        existing_market_events = normalize_market_events(raw_market_events)

    scenario_exists = (
        existing_market_events is not None
        and len(existing_market_events) > 0
    )

    # ========================================================
    # 3. PRINT SCENARIO STATUS
    # ========================================================
    print()
    print("=" * 80)
    print("SCHEDULER SCENARIO STATUS")
    print("=" * 80)
    print(f"Reoptimization attempt : {reoptimization_count}")
    print(f"Existing frozen events : {len(existing_market_events or [])}")
    print(f"Scenario exists        : {scenario_exists}")
    print(f"Optimization targets   : {optimization_targets}")
    print("=" * 80)

    # ========================================================
    # 4. ADAPTIVE REOPTIMIZATION
    # ========================================================
    if reoptimization_count > 0:
        print()
        print(f">>> Adaptive GA (reoptimization #{reoptimization_count})")

        ga_config.population_size += 10
        ga_config.generations += 5
        ga_config.mutation_rate = min(0.90, ga_config.mutation_rate * 1.5)

    # ========================================================
    # 5. RUN GENETIC ALGORITHM
    # ========================================================
    engine = GAEngine(
        trades=trades,
        simulation_config=simulation_config,
        ga_config=ga_config,
        market_events=(
            deepcopy(existing_market_events) if scenario_exists else None
        ),
        optimization_targets=deepcopy(optimization_targets),
    )

    best_chromosome = engine.run()

    # ========================================================
    # 6. FREEZE CANONICAL MARKET SCENARIO
    # ========================================================
    frozen_market_events = normalize_market_events(engine.market_events)

    # ========================================================
    # 7. FINAL VALIDATION
    # ========================================================
    final_evaluator = FitnessEvaluator(
        trades=trades,
        config=simulation_config,
        market_events=deepcopy(frozen_market_events),
        optimization_targets=deepcopy(optimization_targets),
    )

    final_result = final_evaluator.evaluate(best_chromosome)

    # ========================================================
    # 8. UPDATE SHARED STATE
    # ========================================================
    state["best_chromosome"] = best_chromosome
    state["simulation_state"] = final_result.simulation_state
    state["need_reoptimization"] = final_result.simulation_state.need_reoptimization

    # ========================================================
    # IMPORTANT:
    # Store canonical MarketEvent objects only.
    # ========================================================
    state["market_events"] = deepcopy(frozen_market_events)

    # ========================================================
    # 9. STORE SCHEDULER MEMORY
    # ========================================================
    state["scheduler_memory"] = {
        "chromosome": best_chromosome,
        "overall_fitness": best_chromosome.fitness,
        "settlement_score": best_chromosome.settlement_score,
        "liquidity_score": best_chromosome.liquidity_score,
        "risk_score": best_chromosome.risk_score,
        "penalty_score": best_chromosome.penalty_score,
        "borrowing_score": best_chromosome.borrowing_score,
        "dependency_score": best_chromosome.dependency_score,
        "population_size": ga_config.population_size,
        "generations": ga_config.generations,
        "mutation_rate": ga_config.mutation_rate,
        "trade_count": len(trades),
        "reoptimization_attempt": reoptimization_count,
        "optimization_targets": deepcopy(optimization_targets),
        "market_event_count": len(frozen_market_events),
        "market_scenario_reused": scenario_exists,
    }

    # ========================================================
    # 10. MESSAGES
    # ========================================================
    state.setdefault("messages", [])
    state["messages"].append(
        "Scheduler optimized ordering "
        f"(fitness={best_chromosome.fitness:.2f})"
    )

    # ========================================================
    # 11. PRINT RESULTS
    # ========================================================
    print()
    print("MULTI-OBJECTIVE GA RESULTS")
    print(f"Overall Fitness      : {best_chromosome.fitness:.2f}")
    print(f"Settlement Score     : {best_chromosome.settlement_score:.2f}")
    print(f"Liquidity Score      : {best_chromosome.liquidity_score:.2f}")
    print(f"Risk Score           : {best_chromosome.risk_score:.2f}")
    print()
    print(f"Frozen Market Events : {len(frozen_market_events)}")
    print(f"Scenario Reused      : {scenario_exists}")
    print()
    print(">>> Scheduler finished")

    return state
