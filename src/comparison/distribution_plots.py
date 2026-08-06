"""
distribution_plots.py

Histogram visualisations for the GA-vs-many-random-baselines
distribution experiment. Each plot shows the distribution of a
metric across the N random orderings, with a vertical red line
marking the GA's value.

Uses matplotlib's non-interactive "Agg" backend so this works in a
headless script run (no display required) on any platform.
"""

import math
from pathlib import Path
from typing import Dict, List

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from src.comparison.distribution_experiment import GAVsRandomDistribution


PLOT_SPECS = [
    # (metric_name, filename, title, xlabel)
    ("fitness", "fitness_distribution.png", "Fitness Distribution", "Fitness"),
    (
        "liquidity_ratio",
        "liquidity_ratio_distribution.png",
        "Liquidity Ratio Distribution",
        "Liquidity Ratio",
    ),
    (
        "peak_cash_usage",
        "peak_cash_usage_distribution.png",
        "Peak Cash Usage Distribution",
        "Peak Cash Usage",
    ),
    (
        "dependency_blocks",
        "dependency_blocks_distribution.png",
        "Dependency Blocks Distribution",
        "Dependency Blocks",
    ),
    (
        "cash_buffer",
        "cash_buffer_distribution.png",
        "Cash Buffer Distribution",
        "Cash Buffer",
    ),
]


def _metric_values(distribution: GAVsRandomDistribution, metric_name: str):

    if metric_name == "fitness":
        ga_value = float(distribution.ga_chromosome.fitness)
        random_values = [
            float(run.chromosome.fitness) for run in distribution.random_runs
        ]
    else:
        ga_value = float(getattr(distribution.ga_metrics, metric_name))
        random_values = [
            float(getattr(run.metrics, metric_name))
            for run in distribution.random_runs
        ]

    return ga_value, random_values


def _plot_histogram(
    *,
    ga_value: float,
    random_values: List[float],
    title: str,
    xlabel: str,
    path: Path,
) -> None:

    finite_values = [value for value in random_values if math.isfinite(value)]

    fig, ax = plt.subplots(figsize=(8, 5))

    if finite_values:
        bin_count = max(5, min(15, len(finite_values)))
        ax.hist(
            finite_values,
            bins=bin_count,
            color="#4C72B0",
            edgecolor="black",
            alpha=0.85,
            label="Random baselines",
        )
    else:
        ax.text(
            0.5,
            0.5,
            "No finite random values to plot",
            ha="center",
            va="center",
            transform=ax.transAxes,
        )

    if math.isfinite(ga_value):
        ax.axvline(ga_value, color="red", linewidth=2, label="GA")

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Count")
    ax.legend()

    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def write_distribution_plots(
    distribution: GAVsRandomDistribution,
    run_dir: Path,
) -> Dict[str, Path]:
    """
    Write all five required histogram PNGs into run_dir. Returns a
    dict of {filename: path}.
    """

    written: Dict[str, Path] = {}

    for metric_name, filename, title, xlabel in PLOT_SPECS:

        ga_value, random_values = _metric_values(distribution, metric_name)

        path = run_dir / filename

        _plot_histogram(
            ga_value=ga_value,
            random_values=random_values,
            title=title,
            xlabel=xlabel,
            path=path,
        )

        written[filename] = path

    return written
