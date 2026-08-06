"""
run_ga_vs_random_distribution.py

Standalone runner for the GA-vs-MANY-random-baselines distribution
experiment.

This is a NEW, separate entry point from scripts/run_ga_vs_random.py
(the existing single-random-baseline comparison), which is left
completely untouched. `run_existing_workflow()` below intentionally
mirrors that script's own helper of the same name -- exactly the same
reasoning documented there applies here: the LangGraph workflow's
initial-state construction is unavoidable orchestration glue, and
duplicating ~20 lines of it here avoids any import coupling to the
other script.

This script:

1. Runs the EXISTING full LangGraph workflow exactly as
   `python main.py` does (trade loading, Scheduler/GA, Liquidity,
   Risk, Critic, Analyst -- unmodified).
2. Takes the completed workflow state and evaluates N independent
   random trade orderings under the identical frozen market scenario
   the GA produced (src.comparison.distribution_experiment).
3. Persists ga_vs_random_distribution.csv, distribution_summary.json,
   distribution_report.md, five histogram PNGs, and experiment.log
   into a new results/ga_vs_random/YYYYMMDD_HHMMSS/ directory.
"""

import argparse
from datetime import datetime
from pathlib import Path

from src.agents.graph import build_graph
from src.config.simulation_config import SimulationConfig
from src.data.loader import TradeLoader
from src.optimization.ga_config import GAConfig

from src.comparison.distribution_config import DistributionConfig
from src.comparison.distribution_experiment import run_ga_vs_random_distribution
from src.comparison.distribution_persistence import (
    create_run_directory,
    tee_stdio,
    write_distribution_outputs,
)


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

    # Mirrors main.py's / run_ga_vs_random.py's initial state dict
    # exactly -- same keys, same defaults -- so the existing workflow
    # behaves identically to a normal `python main.py` run.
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
            "Run the existing settlement optimization workflow, then "
            "evaluate N random trade-ordering baselines against the "
            "GA result under the identical frozen market scenario."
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
        "--num-random",
        type=int,
        default=30,
        help="Number of random trade-ordering baselines (default: %(default)s).",
    )

    parser.add_argument(
        "--base-seed",
        type=int,
        default=2026,
        help=(
            "Base random seed; run i (1-indexed) uses "
            "base_seed + i - 1 (default: %(default)s)."
        ),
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
    # experiment run, with the entire run's stdout/stderr captured
    # into experiment.log via tee_stdio().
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
        # PHASE 1: run the existing workflow, unmodified. The GA
        # runs exactly ONCE here.
        # ========================================================
        completed_state = run_existing_workflow(
            dataset_path,
            args.stress_test,
        )

        # ========================================================
        # PHASE 2: N random baselines, evaluated strictly
        # sequentially (never concurrently) under the identical
        # frozen market scenario. GAEngine is never invoked here.
        # ========================================================
        distribution_config = DistributionConfig(
            num_random_baselines=args.num_random,
            base_random_seed=args.base_seed,
        )

        distribution = run_ga_vs_random_distribution(
            completed_state,
            distribution_config,
        )

        # ========================================================
        # PHASE 3: persist CSV / JSON / Markdown / histogram PNGs.
        # ========================================================
        timestamp = datetime.now().isoformat(timespec="seconds")

        written_paths = write_distribution_outputs(
            completed_state=completed_state,
            distribution=distribution,
            distribution_config=distribution_config,
            run_dir=run_dir,
            timestamp=timestamp,
        )

        print()
        print("=" * 80)
        print("PERSISTED DISTRIBUTION EXPERIMENT OUTPUTS")
        print("=" * 80)
        print(f"Run directory : {run_dir}")
        for name, path in written_paths.items():
            print(f"- {name}: {path}")
        print(f"- experiment.log: {log_path}")


if __name__ == "__main__":
    main()
