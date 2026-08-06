"""
distribution_interpretation.py

Deterministic, non-LLM interpretation of the GA-vs-many-random-
baselines distribution. Every sentence produced here is a mechanical
transformation of numbers already computed by
src.comparison.distribution_stats -- no explanation is invented and
no LLM is involved anywhere in this module.
"""

from dataclasses import dataclass
from typing import Dict, List

from src.comparison.distribution_experiment import GAVsRandomDistribution
from src.comparison.distribution_stats import MetricDistributionSummary


# (metric_name -> (base-form verb phrase, past-tense verb phrase))
METRIC_VERB_PHRASES = {
    "fitness": ("achieve higher fitness than", "achieved higher fitness than"),
    "peak_cash_usage": (
        "reduce peak cash usage compared with",
        "reduced peak cash usage compared with",
    ),
    "cash_buffer": (
        "improve the cash buffer compared with",
        "improved the cash buffer compared with",
    ),
    "liquidity_ratio": (
        "improve the liquidity ratio compared with",
        "improved the liquidity ratio compared with",
    ),
    "dependency_blocks": (
        "reduce dependency blocking compared with",
        "reduced dependency blocking compared with",
    ),
    "borrowed_cash": (
        "reduce borrowing compared with",
        "reduced borrowing compared with",
    ),
    "total_penalty": (
        "reduce penalties compared with",
        "reduced penalties compared with",
    ),
}

_DEFAULT_VERB_PHRASE = (
    "outperform the random baseline on {metric} versus",
    "outperformed the random baseline on {metric} versus",
)


def _percentile_sentence(metric_name: str, summary: MetricDistributionSummary) -> str:

    base_verb, past_verb = METRIC_VERB_PHRASES.get(
        metric_name,
        tuple(phrase.format(metric=metric_name) for phrase in _DEFAULT_VERB_PHRASE),
    )

    percentile = summary.ga_percentile
    n = summary.random_count

    if n == 0:
        return f"No random baselines were available to compare {metric_name} against."

    if percentile == 100.0:
        return (
            f"The GA consistently {past_verb} every one of the "
            f"{n} random orderings under the same frozen market "
            "scenario."
        )

    if percentile == 0.0:
        return (
            f"The GA did not {base_verb} any of the {n} random "
            "orderings under the same frozen market scenario."
        )

    if percentile >= 75.0:
        return (
            f"The GA {past_verb} most random orderings "
            f"({percentile:.0f}% of {n})."
        )

    if percentile >= 50.0:
        return (
            f"The GA {past_verb} the majority of random orderings "
            f"({percentile:.0f}% of {n})."
        )

    return (
        f"The GA {past_verb} some random orderings "
        f"({percentile:.0f}% of {n})."
    )


def _yes_no(condition: bool) -> str:
    return "YES" if condition else "NO"


def build_distribution_interpretation(
    distribution: GAVsRandomDistribution,
    summaries: Dict[str, MetricDistributionSummary],
) -> Dict[str, object]:

    fitness_summary = summaries["fitness"]

    ga_fitness = fitness_summary.ga_value
    random_mean_fitness = fitness_summary.random_mean
    random_max_fitness = fitness_summary.random_max

    outperformed_average = (
        None if random_mean_fitness is None else ga_fitness > random_mean_fitness
    )
    outperformed_best = (
        None if random_max_fitness is None else ga_fitness > random_max_fitness
    )

    headline_lines: List[str] = []

    headline_lines.append(
        "Did GA outperform the average random ordering? "
        + (
            "N/A (no finite random fitness values)"
            if outperformed_average is None
            else _yes_no(outperformed_average)
        )
    )

    headline_lines.append(
        "Did GA outperform the best random ordering? "
        + (
            "N/A (no finite random fitness values)"
            if outperformed_best is None
            else _yes_no(outperformed_best)
        )
    )

    headline_lines.append(
        "How many random orderings did GA outperform? "
        f"{fitness_summary.ga_better_count}/{fitness_summary.random_count} "
        f"({fitness_summary.ga_percentile:.0f}%)"
    )

    metric_sentences = {
        metric_name: _percentile_sentence(metric_name, summary)
        for metric_name, summary in summaries.items()
    }

    return {
        "outperformed_average": outperformed_average,
        "outperformed_best": outperformed_best,
        "ga_better_count": fitness_summary.ga_better_count,
        "random_count": fitness_summary.random_count,
        "ga_percentile": fitness_summary.ga_percentile,
        "headline_lines": headline_lines,
        "metric_sentences": metric_sentences,
    }
