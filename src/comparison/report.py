"""
report.py

Human-readable, fully deterministic report printer for the
GA-vs-random-baseline comparison.

No LLM is used anywhere in this module. Every line printed here is
derived directly from already-computed Python values produced by
src.comparison.experiment / metrics_comparison / random_baseline.
"""

from pathlib import Path
from typing import List, Optional

from src.comparison.experiment import GAVsRandomComparison
from src.comparison.metrics_comparison import MetricComparison


SEPARATOR = "=" * 80
SUBSEPARATOR = "-" * 80


# ============================================================
# FORMATTING HELPERS
# ============================================================

def _format_value(value) -> str:

    if isinstance(value, bool):
        return str(value)

    if isinstance(value, float):

        if value == float("inf"):
            return "inf"

        if value == float("-inf"):
            return "-inf"

        return f"{value:,.4f}"

    return str(value)


def _format_optional(
    value: Optional[float],
    suffix: str = "",
) -> str:

    if value is None:
        return "N/A"

    return f"{value:,.4f}{suffix}"


def _format_trade_order(trade_order) -> str:

    return "[" + ", ".join(trade_order) + "]"


def _metric_row_text(row: MetricComparison) -> str:

    return (
        f"{row.metric_name:<28}"
        f"{_format_value(row.ga_value):<16}"
        f"{_format_value(row.random_value):<16}"
        f"{_format_optional(row.difference):<18}"
        f"{_format_optional(row.percentage_change, '%'):<12}"
        f"{row.direction}"
    )


# ============================================================
# INTERPRETATION (deterministic, no LLM)
# ============================================================

def _build_interpretation(
    comparison: GAVsRandomComparison,
) -> List[str]:

    report = comparison.comparison_report

    ga_better = sum(
        1 for row in report.rows if row.direction == "GA_BETTER"
    )

    random_better = sum(
        1 for row in report.rows if row.direction == "RANDOM_BETTER"
    )

    other = len(report.rows) - ga_better - random_better

    if report.ga_fitness > report.random_fitness:
        fitness_verdict = "GA higher"
    elif report.random_fitness > report.ga_fitness:
        fitness_verdict = "random higher"
    else:
        fitness_verdict = "tied"

    lines = [
        f"GA outperformed the random ordering on {ga_better} metric(s).",
        f"The random ordering outperformed GA on {random_better} metric(s).",
        f"{other} metric(s) were equal or not directionally comparable "
        "(scenario-descriptive or context-dependent).",
        "",
        (
            f"Fitness: GA scored {report.ga_fitness:.2f} vs random "
            f"{report.random_fitness:.2f} ({fitness_verdict})."
        ),
    ]

    if comparison.ga_liquidity_assessment is not None:

        lines.append(
            "Liquidity risk: GA="
            f"{comparison.ga_liquidity_assessment.risk_level}, "
            "Random="
            f"{comparison.random_liquidity_assessment.risk_level}."
        )

        lines.append(
            "Operational risk: GA="
            f"{comparison.ga_risk_assessment.risk_level}, "
            "Random="
            f"{comparison.random_risk_assessment.risk_level}."
        )

    return lines


# ============================================================
# REPORT BUILDER
# ============================================================

def build_comparison_report_text(
    comparison: GAVsRandomComparison,
) -> str:

    lines: List[str] = []

    lines.append(SEPARATOR)
    lines.append("GA VS RANDOM BASELINE COMPARISON")
    lines.append(SEPARATOR)
    lines.append("")

    lines.append(
        f"Random Seed: {comparison.random_baseline.random_seed}"
    )
    lines.append("")

    lines.append("Market Scenario:")
    lines.append(
        "GA and Random used the SAME frozen market scenario."
    )
    lines.append("")

    lines.append(
        f"Frozen Market Events: {comparison.frozen_market_event_count}"
    )
    lines.append("")

    same_scenario = (
        comparison.ga_scenario_fingerprint
        == comparison.random_scenario_fingerprint
    )

    lines.append(
        f"Same frozen market scenario: {'YES' if same_scenario else 'NO'}"
    )
    lines.append("")
    lines.append(
        f"GA Scenario Fingerprint     : {comparison.ga_scenario_fingerprint}"
    )
    lines.append(
        f"Random Scenario Fingerprint : {comparison.random_scenario_fingerprint}"
    )
    lines.append("")

    lines.append(SUBSEPARATOR)
    lines.append("TRADE ORDER")
    lines.append(SUBSEPARATOR)
    lines.append("")
    lines.append("GA Optimized Order:")
    lines.append(_format_trade_order(comparison.ga_chromosome.trade_order))
    lines.append("")
    lines.append("Random Order:")
    lines.append(
        _format_trade_order(comparison.random_baseline.chromosome.trade_order)
    )
    lines.append("")

    lines.append(SUBSEPARATOR)
    lines.append("FITNESS")
    lines.append(SUBSEPARATOR)
    lines.append("")

    report = comparison.comparison_report

    lines.append(f"GA Fitness     : {report.ga_fitness:.2f}")
    lines.append(f"Random Fitness : {report.random_fitness:.2f}")
    lines.append(f"Difference     : {report.fitness_difference:+.2f}")
    lines.append("")

    lines.append(SUBSEPARATOR)
    lines.append("METRICS")
    lines.append(SUBSEPARATOR)
    lines.append("")

    header = (
        f"{'Metric':<28}{'GA':<16}{'Random':<16}"
        f"{'Difference':<18}{'% Change':<12}Direction"
    )
    lines.append(header)
    lines.append("-" * len(header))

    for row in report.rows:
        lines.append(_metric_row_text(row))

    lines.append("")

    lines.append(SUBSEPARATOR)
    lines.append("RULE-BASED ASSESSMENT")
    lines.append(SUBSEPARATOR)
    lines.append("")

    if comparison.ga_liquidity_assessment is not None:

        lines.append(
            f"GA Liquidity Risk     : "
            f"{comparison.ga_liquidity_assessment.risk_level}"
        )
        lines.append(
            f"Random Liquidity Risk : "
            f"{comparison.random_liquidity_assessment.risk_level}"
        )
        lines.append("")
        lines.append(
            f"GA Operational Risk     : "
            f"{comparison.ga_risk_assessment.risk_level}"
        )
        lines.append(
            f"Random Operational Risk : "
            f"{comparison.random_risk_assessment.risk_level}"
        )

    else:
        lines.append("Rule-based analysis was disabled for this run.")

    lines.append("")

    lines.append(SUBSEPARATOR)
    lines.append("INTERPRETATION")
    lines.append(SUBSEPARATOR)
    lines.append("")
    lines.extend(_build_interpretation(comparison))
    lines.append("")

    lines.append(SEPARATOR)

    return "\n".join(lines)


def print_comparison_report(
    comparison: GAVsRandomComparison,
    output_path: Optional[str] = None,
) -> str:
    """
    Print the comparison report to stdout and, if `output_path` is
    given, also write it to disk. Returns the report text.
    """

    text = build_comparison_report_text(comparison)

    print()
    print(text)

    if output_path:
        Path(output_path).write_text(text, encoding="utf-8")

    return text
