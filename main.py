"""
main.py

Entry point for the Settlement Optimizer AI project.

Usage
-----

Run using the original dataset:

    python main.py


Generate a new synthetic dataset using the default seed:

    python main.py --generate-new


Generate a new reproducible dataset using a custom seed:

    python main.py --generate-new --seed 123


Dataset behavior
----------------

Original dataset:

    data/generated/trades.csv

Experimental dataset:

    data/generated/new_trades.csv

The original dataset is never modified.
"""

import argparse
from pathlib import Path

from src.data.loader import TradeLoader
from src.data.generator import TradeGenerator
from src.data.exporter import TradeExporter
from src.data.generation_config import GenerationConfig

from src.agents.graph import build_graph

from src.config.simulation_config import SimulationConfig
from src.optimization.ga_config import GAConfig


def main():

    # ==================================================
    # COMMAND-LINE ARGUMENTS
    # ==================================================

    parser = argparse.ArgumentParser(
        description="Settlement Optimizer AI"
    )

    parser.add_argument(
        "--generate-new",
        action="store_true",
        help=(
            "Generate a new synthetic dataset and run "
            "the workflow using it."
        ),
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help=(
            "Random seed used for reproducible synthetic "
            "dataset generation. Default: 42"
        ),
    )

    parser.add_argument(
        "--stress-test",
        action="store_true",
        help=(
            "Run a deterministic early-day market-event scenario "
            "for demonstrations."
        ),
    )

    args = parser.parse_args()

    # ==================================================
    # DATASET PATHS
    # ==================================================

    original_dataset_path = Path(
        "data/generated/trades.csv"
    )

    experimental_dataset_path = Path(
        "data/generated/new_trades.csv"
    )

    # ==================================================
    # SELECT DATASET
    # ==================================================

    if args.generate_new:

        print()
        print("=" * 80)
        print("GENERATING EXPERIMENTAL DATASET")
        print("=" * 80)

        print(
            f"Generation seed : {args.seed}"
        )

        # ------------------------------------------------
        # Create a reproducible generation configuration
        # ------------------------------------------------

        generation_config = GenerationConfig(
            random_seed=args.seed
        )

        # ------------------------------------------------
        # Generate new synthetic trades
        # ------------------------------------------------

        generator = TradeGenerator(
            generation_config
        )

        trades = generator.generate_dataset()

        # ------------------------------------------------
        # Print dataset statistics
        # ------------------------------------------------

        generator.summary(
            trades
        )

        # ------------------------------------------------
        # Save separately
        # ------------------------------------------------

        TradeExporter.export_to_csv(
            trades,
            str(experimental_dataset_path)
        )

        print()
        print(
            "Experimental dataset saved to:"
        )

        print(
            experimental_dataset_path
        )

        print()

        # ------------------------------------------------
        # Use experimental dataset
        # ------------------------------------------------

        dataset_path = (
            experimental_dataset_path
        )

    else:

        # =================================================
        # ORIGINAL DATASET
        # =================================================

        dataset_path = (
            original_dataset_path
        )

        if not dataset_path.exists():

            print()
            print("=" * 80)
            print("ERROR: ORIGINAL DATASET NOT FOUND")
            print("=" * 80)

            print(
                "Expected file:"
            )

            print(
                original_dataset_path
            )

            print()

            return

    # ==================================================
    # LOAD DATASET
    # ==================================================

    print()
    print("=" * 80)
    print("STEP 1 : LOADING DATASET")
    print("=" * 80)

    trades = TradeLoader.load_from_csv(
        str(dataset_path)
    )

    print(
        f"Loaded {len(trades)} trades."
    )

    print(
        f"Dataset used: {dataset_path}"
    )

    # ==================================================
    # BUILD LANGGRAPH
    # ==================================================

    print()
    print(
        "STEP 2 : Building LangGraph..."
    )

    graph = build_graph()

    print(
        "STEP 3 : LangGraph built."
    )

    # ==================================================
    # SHARED STATE
    # ==================================================

    state = {

        # =================================================
        # USER QUERY
        # =================================================

        "user_query":
            (
                "Optimize today's settlement schedule "
                "and produce liquidity and risk analysis."
            ),

        # =================================================
        # INPUT DATA
        # =================================================

        "trades":
            trades,

        "simulation_config":
            SimulationConfig(
                force_market_events=args.stress_test,
            ),

        "ga_config":
            GAConfig(),

        # =================================================
        # SCHEDULER
        # =================================================

        "best_chromosome":
            None,

        # =================================================
        # SIMULATION
        # =================================================

        "simulation_state":
            None,

        # =================================================
        # TIMELINE
        # =================================================

        "timeline_summary":
            None,

        "market_events":
            None,

        "event_timeline":
            "",

        # =================================================
        # WORKFLOW
        # =================================================

        "next_agent":
            "",

        "analysis":
            "",

        "final_report":
            "",

        "messages":
            [],

        # =================================================
        # DYNAMIC REOPTIMIZATION
        # =================================================

        "need_reoptimization":
            False,

        "reoptimization_count":
            0,

        # =================================================
        # AGENT MEMORIES
        # =================================================

        "scheduler_memory":
            {},

        "liquidity_memory":
            {},

        "risk_memory":
            {},

        "critic_memory":
            {},

        "analyst_memory":
            {},

        # =================================================
        # COMPLETION FLAGS
        # =================================================

        "liquidity_complete":
            False,

        "risk_complete":
            False,

        "critic_complete":
            False,

        # =================================================
        # CRITIC
        # =================================================

        "critic_decision":
            "",
    }

    # ==================================================
    # DEBUG: INITIAL STATE
    # ==================================================

    print()
    print("=" * 80)
    print("INITIAL STATE")
    print("=" * 80)

    print(
        "timeline_summary exists:",
        "timeline_summary" in state
    )

    print(
        "timeline_summary value:",
        state["timeline_summary"]
    )

    print()
    print("All initial state keys:")

    for key in sorted(
        state.keys()
    ):

        print(
            " -",
            key
        )

    print("=" * 80)

    # ==================================================
    # INVOKE LANGGRAPH
    # ==================================================

    print()
    print(
        "STEP 4 : Invoking graph..."
    )

    result = graph.invoke(
        state
    )

    print(
        "STEP 5 : Graph finished."
    )

    # ==================================================
    # DEBUG: FINAL STATE
    # ==================================================

    print()
    print("=" * 80)
    print("FINAL STATE")
    print("=" * 80)

    print(
        "timeline_summary exists:",
        "timeline_summary" in result
    )

    if (
        "timeline_summary"
        in result
    ):

        print(
            type(
                result[
                    "timeline_summary"
                ]
            )
        )

    print("=" * 80)

    # ==================================================
    # FINAL REPORT
    # ==================================================

    print()
    print("=" * 80)
    print("FINAL REPORT")
    print("=" * 80)

    print(
        result["analysis"]
    )

    # ==================================================
    # WORKFLOW SUMMARY
    # ==================================================

    print()
    print("=" * 80)
    print("WORKFLOW")
    print("=" * 80)

    for message in result["messages"]:

        print(
            "-",
            message
        )


if __name__ == "__main__":

    main()
