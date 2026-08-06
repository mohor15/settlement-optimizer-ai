"""
random_baseline.py

Builds and evaluates a single random trade-ordering baseline under
an explicitly supplied, already-frozen market scenario.

Structural safety guarantees (see Pass 1 architecture report):

- This module NEVER imports or instantiates GAEngine.
- This module NEVER generates market events.
- This module NEVER passes market_events=None to FitnessEvaluator
  (that would silently trigger a brand-new random scenario inside
  FitnessEvaluator._ensure_market_scenario(), destroying the fairness
  guarantee). A missing/None scenario is a hard error here instead.

It exists purely to reuse the existing, battle-tested
FitnessEvaluator -> SettlementSimulator path for a single arbitrary
ordering, so a GA-optimized result and a random-order result can be
compared under identical conditions.
"""

import random
from copy import deepcopy
from dataclasses import dataclass
from typing import List, Optional, Sequence

from src.config.simulation_config import SimulationConfig
from src.data.schemas import Trade
from src.optimization.chromosome import Chromosome
from src.optimization.fitness import FitnessEvaluator, FitnessResult


@dataclass(slots=True)
class RandomBaselineResult:

    chromosome: Chromosome

    fitness_result: FitnessResult

    random_seed: int


def build_random_order(
    trade_ids: Sequence[str],
    random_seed: int,
) -> List[str]:
    """
    Produce a reproducible random permutation of the given trade IDs.

    Uses a dedicated random.Random instance (never the global
    `random` module state), so this is safe to call alongside other
    code -- including the GA, which also uses its own private
    random.Random instances -- without cross-contaminating
    randomness.
    """

    rng = random.Random(random_seed)

    shuffled = list(trade_ids)

    rng.shuffle(shuffled)

    return shuffled


def run_random_baseline(
    trades: List[Trade],
    simulation_config: SimulationConfig,
    frozen_market_events: Optional[Sequence],
    optimization_targets: Optional[List[str]],
    random_seed: int,
) -> RandomBaselineResult:
    """
    Evaluate one random trade ordering under the exact frozen market
    scenario already produced by the GA workflow.

    Parameters mirror FitnessEvaluator's own constructor so the
    random ordering is scored via the identical code path the GA
    uses for every chromosome -- just without ever touching GAEngine.
    """

    if frozen_market_events is None:
        raise ValueError(
            "run_random_baseline requires an explicit frozen market "
            "scenario (a list of MarketEvent objects). Passing "
            "market_events=None would cause FitnessEvaluator to "
            "silently generate a NEW random scenario, which breaks "
            "the fair-comparison guarantee. Pass the frozen scenario "
            "captured from the completed workflow's "
            "state['market_events'] instead."
        )

    trade_ids = [trade.trade_id for trade in trades]

    random_order = build_random_order(
        trade_ids,
        random_seed,
    )

    random_chromosome = Chromosome(
        trade_order=random_order,
    )

    # A brand-new FitnessEvaluator, constructed directly.
    # GAEngine is never imported or referenced in this module.
    baseline_evaluator = FitnessEvaluator(
        trades=deepcopy(trades),
        config=simulation_config,
        market_events=deepcopy(list(frozen_market_events)),
        optimization_targets=deepcopy(optimization_targets or []),
    )

    fitness_result = baseline_evaluator.evaluate(
        random_chromosome,
    )

    return RandomBaselineResult(
        chromosome=random_chromosome,
        fitness_result=fitness_result,
        random_seed=random_seed,
    )
