"""
fitness.py

Evaluates a chromosome by running the settlement
simulation and converting the resulting metrics into
a scalar fitness score.
"""

from dataclasses import dataclass

from typing import Dict, List, Sequence

from copy import deepcopy

from src.optimization.chromosome import Chromosome

from src.config.simulation_config import SimulationConfig

from src.data.schemas import Trade

from src.simulation.simulator import SettlementSimulator

from src.simulation.market_event_generator import (

    MarketEventGenerator,

)

from src.simulation.market_event_utils import (

    normalize_market_events,

)


@dataclass(slots=True)
class FitnessResult:

    fitness: float

    simulation_state: object


class FitnessEvaluator:

    def __init__(

        self,

        trades: List[Trade],

        config: SimulationConfig,

        market_events: Sequence | None = None,

        optimization_targets=None,

    ):

        self.config = config

        self.market_events = (

            None

            if market_events is None

            else normalize_market_events(

                market_events

            )

        )

        self.optimization_targets = set(

            optimization_targets or []

        )

        self.trade_lookup: Dict[str, Trade] = {

            trade.trade_id: trade

            for trade in trades

        }

        self.total_trades = len(trades)

        self.best_fitness = float(

            "-inf"

        )

        self.best_state = None

        self.best_chromosome = None

    # =====================================================
    # MARKET SCENARIO
    # =====================================================

    def _ensure_market_scenario(

        self,

    ):

        if self.market_events is not None:

            return

        generator = MarketEventGenerator(

            seed=self.config.random_seed,

            force_events=(

                self.config.force_market_events

            ),

        )

        self.market_events = normalize_market_events(

            generator.generate_events()

        )

        print()

        print("=" * 80)

        print(

            "FROZEN MARKET SCENARIO GENERATED"

        )

        print("=" * 80)

        self._print_market_scenario()

        print("=" * 80)

    # =====================================================
    # PRINT
    # =====================================================

    def _print_market_scenario(

        self,

    ):

        if not self.market_events:

            print(

                "No market events generated."

            )

            return

        for index, event in enumerate(

            self.market_events,

            start=1,

        ):

            event_type = getattr(

                event.event_type,

                "value",

                str(

                    event.event_type

                ),

            )

            print(

                f"{index}. "

                f"{event_type} | "

                f"time={event.timestamp} | "

                f"severity={event.severity:.2f}"

            )

    # =====================================================
    # WEIGHTS
    # =====================================================

    def _get_weights(self):

        weights = {

            "settlement": 0.35,

            "liquidity": 0.25,

            "risk": 0.20,

            "penalty": 0.10,

            "borrowing": 0.07,

            "dependency": 0.03,

        }

        targets = self.optimization_targets

        if "SETTLEMENT" in targets:

            weights["settlement"] += 0.15

        if "FAILURES" in targets:

            weights["risk"] += 0.15

        if "LIQUIDITY" in targets:

            weights["liquidity"] += 0.15

        if "BORROWING" in targets:

            weights["borrowing"] += 0.10

        if "DEPENDENCY" in targets:

            weights["dependency"] += 0.10

        if "PENALTY" in targets:

            weights["penalty"] += 0.10

        if "MARKET_STRESS" in targets:

            weights["risk"] += 0.20

            weights["settlement"] += 0.10

        if "DELAYS" in targets:

            weights["risk"] += 0.15

        total = sum(

            weights.values()

        )

        return {

            key: value / total

            for key, value

            in weights.items()

        }

    # =====================================================
    # SCORE FUNCTIONS
    # =====================================================

    def _settlement_score(

        self,

        metrics,

    ):

        settlement_rate = float(

            metrics.settlement_rate

        )

        failed = metrics.failed_trades

        delayed = metrics.delayed_trades

        score = settlement_rate

        score -= failed * 6.0

        score -= delayed * 2.0

        return max(

            0.0,

            min(

                100.0,

                score,

            ),

        )

    def _liquidity_score(

        self,

        metrics,

    ):

        score = 100.0

        score -= metrics.liquidity_shortages * 20.0

        score -= (

            metrics.borrowed_cash

            / 1_000_000.0

            * 4.0

        )

        score -= (

            metrics.borrowing_cost

            / 100_000.0

            * 8.0

        )

        return max(

            0.0,

            min(

                100.0,

                score,

            ),

        )

    def _risk_score(

        self,

        metrics,

    ):

        score = 100.0

        score -= metrics.failed_trades * 15.0

        score -= metrics.delayed_trades * 4.0

        score -= metrics.missed_deadlines * 8.0

        return max(

            0.0,

            min(

                100.0,

                score,

            ),

        )

    def _penalty_score(

        self,

        metrics,

    ):

        score = (

            100.0

            - float(

                metrics.total_penalty

            )

            / 25_000.0

        )

        return max(

            0.0,

            min(

                100.0,

                score,

            ),

        )

    def _borrowing_score(

        self,

        metrics,

    ):

        score = 100.0

        score -= (

            float(

                metrics.borrowed_cash

            )

            / 500_000.0

        )

        score -= (

            float(

                metrics.borrowing_cost

            )

            / 50_000.0

        )

        return max(

            0.0,

            min(

                100.0,

                score,

            ),

        )

    def _dependency_score(

        self,

        metrics,

    ):

        score = 100.0

        score -= metrics.dependency_blocks * 1.5

        score -= (

            metrics.unresolved_dependency_blocks

            * 15.0

        )

        return max(

            0.0,

            min(

                100.0,

                score,

            ),

        )

    # =====================================================
    # EVALUATION
    # =====================================================

    def evaluate(

        self,

        chromosome: Chromosome,

    ) -> FitnessResult:

        self._ensure_market_scenario()

        ordered_trades = [

            deepcopy(

                self.trade_lookup[

                    trade_id

                ]

            )

            for trade_id

            in chromosome.trade_order

        ]

        simulator = SettlementSimulator(

            config=self.config,

            market_events=deepcopy(

                self.market_events

            ),

        )

        simulator.load_trades(

            ordered_trades

        )

        state = simulator.run()

        metrics = state.analysis_metrics

        if metrics is None:

            raise RuntimeError(

                "Simulation did not produce analysis_metrics."

            )

        settlement_score = self._settlement_score(

            metrics

        )

        liquidity_score = self._liquidity_score(

            metrics

        )

        risk_score = self._risk_score(

            metrics

        )

        penalty_score = self._penalty_score(

            metrics

        )

        borrowing_score = self._borrowing_score(

            metrics

        )

        dependency_score = self._dependency_score(

            metrics

        )

        chromosome.settlement_score = settlement_score

        chromosome.liquidity_score = liquidity_score

        chromosome.risk_score = risk_score

        chromosome.penalty_score = penalty_score

        chromosome.borrowing_score = borrowing_score

        chromosome.dependency_score = dependency_score

        weights = self._get_weights()

        fitness = (

            weights["settlement"]

            * settlement_score

            + weights["liquidity"]

            * liquidity_score

            + weights["risk"]

            * risk_score

            + weights["penalty"]

            * penalty_score

            + weights["borrowing"]

            * borrowing_score

            + weights["dependency"]

            * dependency_score

        )

        fitness -= (

            metrics.failed_trades

            * 3.0

        )

        fitness -= (

            metrics.liquidity_shortages

            * 2.0

        )

        chromosome.fitness = max(

            0.0,

            min(

                100.0,

                fitness,

            ),

        )

        if (

            chromosome.fitness

            >

            self.best_fitness

        ):

            self.best_fitness = chromosome.fitness

            self.best_state = deepcopy(

                state

            )

            self.best_chromosome = deepcopy(

                chromosome

            )

        return FitnessResult(

            fitness=chromosome.fitness,

            simulation_state=state,

        )