"""
ga_engine.py

Genetic Algorithm engine.

A single market scenario is frozen before population evaluation.

Every chromosome is evaluated under the exact same scenario.
"""

import random

from copy import deepcopy

from typing import List

from src.config.simulation_config import SimulationConfig

from src.data.schemas import Trade

from src.optimization.ga_config import GAConfig

from src.optimization.population import Population

from src.optimization.chromosome import Chromosome

from src.optimization.fitness import FitnessEvaluator

from src.optimization.selection import TournamentSelection

from src.optimization.crossover import OrderedCrossover

from src.optimization.mutation import SwapMutation

from src.simulation.events import MarketEvent

from src.simulation.market_event_utils import (

    normalize_market_events,

)


class GAEngine:

    def __init__(

        self,

        trades: List[Trade],

        simulation_config: SimulationConfig,

        ga_config: GAConfig,

        market_events=None,

        optimization_targets=None,

    ):

        self.trades = trades

        self.simulation_config = simulation_config

        self.ga_config = ga_config

        self.optimization_targets = (

            optimization_targets or []

        )

        self.random = random.Random(

            ga_config.random_seed

        )

        self.trade_ids = [

            trade.trade_id

            for trade in trades

        ]

        self.population = (

            Population.initialize(

                trade_ids=self.trade_ids,

                population_size=(

                    ga_config.population_size

                ),

                random_seed=(

                    ga_config.random_seed

                ),

            )

        )

        # =================================================
        # FROZEN MARKET SCENARIO
        # =================================================

        if market_events is None:

            normalized_events = None

        else:

            normalized_events = (

                self._validate_market_events(

                    market_events

                )

            )

        self.fitness = FitnessEvaluator(

            trades=trades,

            config=simulation_config,

            market_events=normalized_events,

            optimization_targets=(

                optimization_targets

            ),

        )

        # =================================================
        # GENERATE OR REUSE SCENARIO
        # =================================================

        self.fitness._ensure_market_scenario()

        self.market_events = (

            self._validate_market_events(

                self.fitness.market_events

            )

        )

        self.selector = (

            TournamentSelection(

                ga_config.tournament_size

            )

        )

        self.crossover = (

            OrderedCrossover()

        )

        self.mutation = (

            SwapMutation(

                ga_config.mutation_rate

            )

        )

    # =====================================================
    # MARKET EVENT VALIDATION
    # =====================================================

    @staticmethod
    def _validate_market_events(

        market_events,

    ):

        """

        Normalize and validate the frozen scenario.

        The internal GA representation is always:

        List[MarketEvent]

        """

        events = normalize_market_events(

            market_events

        )

        invalid_events = [

            type(event).__name__

            for event in events

            if not isinstance(

                event,

                MarketEvent,

            )

        ]

        if invalid_events:

            raise TypeError(

                "Invalid market scenario. "

                "Expected MarketEvent objects, "

                f"but received: "

                f"{invalid_events}."

            )

        return deepcopy(

            events

        )

    # =====================================================
    # MARKET STRESS COUNT
    # =====================================================

    def _count_market_stress_events(

        self,

    ) -> int:

        from src.data.enums import EventType

        return sum(

            1

            for event

            in self.market_events

            if (

                event.event_type

                == EventType.MARKET_STRESS

            )

        )

    # =====================================================
    # POPULATION EVALUATION
    # =====================================================

    def _evaluate_population(

        self,

    ) -> None:

        for chromosome in self.population:

            self.fitness.evaluate(

                chromosome

            )

    # =====================================================
    # RUN
    # =====================================================

    def run(

        self,

    ) -> Chromosome:

        print()

        print(

            ">>> GA starting."

        )

        print()

        print(

            ">>> Frozen market scenario:"

        )

        print(

            f">>> Total events: "

            f"{len(self.market_events)}"

        )

        stress_count = (

            self._count_market_stress_events()

        )

        print(

            f">>> MARKET_STRESS events: "

            f"{stress_count}"

        )

        print()

        self._evaluate_population()

        best_ever = (

            self.population.best.copy()

        )

        for generation in range(

            1,

            self.ga_config.generations + 1

        ):

            self._next_generation(

                generation

            )

            current_best = (

                self.population.best

            )

            if (

                current_best.fitness

                >

                best_ever.fitness

            ):

                best_ever = (

                    current_best.copy()

                )

            if (

                self.ga_config.verbose

                and

                generation

                %

                self.ga_config.report_interval

                == 0

            ):

                print(

                    f"Generation "

                    f"{generation:3d} | "

                    f"Best="

                    f"{current_best.fitness:.2f} | "

                    f"BestEver="

                    f"{best_ever.fitness:.2f} | "

                    f"Average="

                    f"{self.population.average_fitness:.2f}"

                )

        print()

        print(

            ">>> GA finished."

        )

        print(

            f">>> Frozen market events: "

            f"{len(self.market_events)}"

        )

        self.best_simulation = (

            self.fitness.best_state

        )

        return best_ever

    # =====================================================
    # NEXT GENERATION
    # =====================================================

    def _next_generation(

        self,

        generation: int,

    ):

        ranked = sorted(

            self.population.chromosomes,

            key=lambda chromosome:

                chromosome.fitness,

            reverse=True,

        )

        new_population = Population()

        elite_count = min(

            self.ga_config.elitism_count,

            len(ranked)

        )

        for elite in ranked[

            :elite_count

        ]:

            elite_copy = elite.copy()

            elite_copy.generation = generation

            new_population.add(

                elite_copy

            )

        while (

            len(new_population)

            <

            self.ga_config.population_size

        ):

            parent1 = (

                self.selector.select(

                    self.population

                )

            )

            parent2 = (

                self.selector.select(

                    self.population

                )

            )

            if (

                self.random.random()

                <

                self.ga_config.crossover_rate

            ):

                child = (

                    self.crossover.crossover(

                        parent1,

                        parent2

                    )

                )

            else:

                child = parent1.copy()

            self.mutation.mutate(

                child

            )

            child.generation = generation

            self.fitness.evaluate(

                child

            )

            new_population.add(

                child

            )

        self.population = new_population