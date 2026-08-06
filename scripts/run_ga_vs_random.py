"""
run_ga_vs_random.py

Standalone runner for the GA-vs-random-baseline comparison
experiment.

This script:

1. Runs the EXISTING full LangGraph workflow exactly as
   `python main.py` does (trade loading, Scheduler/GA, Liquidity,
   Risk, Critic, Analyst -- unmodified).
2. Takes the completed workflow state and runs the isolated
   comparison experiment from `src.comparison`.
3. Prints the normal workflow output, followed by the GA-vs-random
   comparison report.

Why this script builds its own initial state dict instead of
importing `main()` from main.py
--------------------------------------------------------------
`main.py`'s `main()` does not return the final workflow state (it
only prints results), and the task's constraints explicitly prefer
NOT modifying main.py to make it return one. Rather than changing
main.py's existing behavior, this script mirrors main.py's initial
AgentState construction (using the same `build_graph()`,
`TradeLoader`, `SimulationConfig`, and `GAConfig` it already uses)
so the existing workflow runs completely unchanged, and simply
captures the dict `graph.invoke(...)` returns.

No GA, simulator, or fitness logic is duplicated here -- only the
initial-state dict literal, which is unavoidable orchestration glue.
"""

import argparse
from pathlib import Path

from src.agents.graph import build_graph
from src.config.simulation_config import SimulationConfig
from src.data.loader import TradeLoader
from src.optimization.ga_config import GAConfig

from src.comparison.config import ComparisonConfig
from src.comparison.experiment import run_ga_vs_random_comparison
from src.comparison.persistence import (
    create_run_directory,
    tee_stdio,
    write_experiment_outputs,
)
from src.comparison.report import print_comparison_report


def run_existing_workflow(dataset_path: Path, stress_test: bool) -> dict:
    """
    Run the existing, unmodified LangGraph workflow to completion
    and return the final AgentState dict.
    """

    trades = TradeLoader.load_from_csv(str(dataset_path))

    print()
    print("=" * 80)
    print("STEP 1 : LOADING DATASET")
    print("=" * 80)
    print(f"Loaded {len(trades)} trades.")
    print(f"Dataset used: {dataset_path}")

    graph = build_graph()

    # This mirrors main.py's initial state dict exactly -- same
    # keys, same defaults -- so the existing workflow behaves
    # identically to a normal `python main.py` run.
    state = {
        "user_query": (
            "Optimize today's settlement schedule "
            "and produce liquidity and risk analysis."
        ),
        "trades": trades,
        "simulation_config": SimulationConfig(
            force_market_events=stress_test,
        ),
        "ga_config": GAConfig(),
        "best_chromosome": None,
        "simulation_state": None,
        "timeline_summary": None,
        "market_events": None,
        "event_timeline": "",
        "next_agent": "",
        "analysis": "",
        "final_report": "",
        "messages": [],
        "need_reoptimization": False,
        "reoptimization_count": 0,
        "scheduler_memory": {},
        "liquidity_memory": {},
        "risk_memory": {},
        "critic_memory": {},
        "analyst_memory": {},
        "liquidity_complete": False,
        "risk_complete": False,
        "critic_complete": False,
        "critic_decision": "",
    }

    print()
    print("STEP 2 : Invoking existing LangGraph workflow...")

    result = graph.invoke(state)

    print("STEP 3 : Workflow finished.")

    print()
    print("=" * 80)
    print("EXISTING WORKFLOW FINAL REPORT")
    print("=" * 80)
    print(result["analysis"])

    print()
    print("=" * 80)
    print("WORKFLOW MESSAGES")
    print("=" * 80)
    for message in result["messages"]:
        print("-", message)

    return result


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Run the existing settlement optimization workflow, "
            "then compare the GA-optimized result against a random "
            "trade-ordering baseline evaluated under the identical "
            "frozen market scenario."
        )
    )

    parser.add_argument(
        "--dataset",
        type=str,
        default="data/generated/trades.csv",
        help="Path to the trade dataset CSV (default: %(default)s).",
    )

    parser.add_argument(
        "--stress-test",
        action="store_true",
        help="Run the deterministic stress-test market scenario.",
    )

    parser.add_argument(
        "--comparison-seed",
        type=int,
        default=2026,
        help=(
            "Random seed for the random-ordering baseline "
            "(default: %(default)s)."
        ),
    )

    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Optional path to also write the comparison report to.",
    )

    args = parser.parse_args()

    dataset_path = Path(args.dataset)

    if not dataset_path.exists():
        print()
        print("=" * 80)
        print("ERROR: DATASET NOT FOUND")
        print("=" * 80)
        print(f"Expected file: {dataset_path}")
        return

    # ============================================================
    # PERSISTENT OUTPUT: one unique, timestamped run directory per
    # experiment run. Created up front so the entire run's
    # stdout/stderr (workflow + comparison) can be captured into
    # experiment.log via tee_stdio() below.
    # ============================================================
    run_dir = create_run_directory()
    log_path = run_dir / "experiment.log"

    with tee_stdio(log_path):

        print()
        print("=" * 80)
        print("EXPERIMENT RUN DIRECTORY")
        print("=" * 80)
        print(str(run_dir))

        # ========================================================
        # PHASE 1: run the existing workflow, unmodified.
        # ========================================================
        completed_state = run_existing_workflow(
            dataset_path,
            args.stress_test,
        )

        # ========================================================
        # PHASE 2-4: isolated GA-vs-random comparison.
        #
        # Runs strictly sequentially: the GA workflow above has
        # already completed and returned before the random baseline
        # is evaluated below. The two are never run concurrently,
        # since the FX/market-event engine relies on global mutable
        # state.
        # ========================================================
        comparison_config = ComparisonConfig(
            random_seed=args.comparison_seed,
            output_path=args.output,
        )

        comparison = run_ga_vs_random_comparison(
            completed_state,
            comparison_config,
        )

        print_comparison_report(
            comparison,
            output_path=comparison_config.output_path,
        )

        # ========================================================
        # PHASE 5: persist comparison_report.md / .json / .csv
        # alongside the experiment.log already being captured above.
        # ========================================================
        written_paths = write_experiment_outputs(
            completed_state=completed_state,
            comparison=comparison,
            comparison_config=comparison_config,
            run_dir=run_dir,
        )

        print()
        print("=" * 80)
        print("PERSISTED EXPERIMENT OUTPUTS")
        print("=" * 80)
        print(f"Run directory : {run_dir}")
        for name, path in written_paths.items():
            print(f"- {name}: {path}")
        print(f"- experiment.log: {log_path}")


if __name__ == "__main__":
    main()
