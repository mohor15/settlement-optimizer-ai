"""
artifacts.py

Builds the content for the three persisted, human/machine-readable
experiment artifacts (Markdown report, JSON payload, CSV rows) from
an already-computed GAVsRandomComparison plus the completed workflow
state. This module performs NO simulation, scoring, or LLM work --
it only formats data that src.comparison.experiment /
metrics_comparison / random_baseline / fairness have already
produced.
"""

import dataclasses
import math
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.comparison.config import ComparisonConfig
from src.comparison.experiment import GAVsRandomComparison
from src.rules.liquidity_rules import LiquidityAssessment
from src.rules.risk_rules import RiskAssessment


SCORE_COMPONENT_NAMES = [
    "settlement_score",
    "liquidity_score",
    "risk_score",
    "penalty_score",
    "borrowing_score",
    "dependency_score",
]

DIRECTION_TO_LABEL = {
    "GA_BETTER": "Better",
    "RANDOM_BETTER": "Worse",
    "EQUAL": "Equal",
    "NEUTRAL": "Neutral",
}

# (result key, question text, metric name in comparison_report.rows)
# `metric name` is None for the overall-fitness question, which is
# handled separately since fitness is not a SettlementMetrics field.
INTERPRETATION_QUESTIONS = [
    ("improved_overall_fitness", "Did GA improve overall fitness?", None),
    (
        "improved_settlement_success",
        "Did GA improve settlement success?",
        "settlement_rate",
    ),
    (
        "reduced_dependency_blocking",
        "Did GA reduce dependency blocking?",
        "dependency_blocks",
    ),
    (
        "reduced_peak_cash_usage",
        "Did GA reduce peak cash usage?",
        "peak_cash_usage",
    ),
    ("improved_cash_buffer", "Did GA improve cash buffer?", "cash_buffer"),
    (
        "improved_liquidity_ratio",
        "Did GA improve liquidity ratio?",
        "liquidity_ratio",
    ),
    ("reduced_borrowing", "Did GA reduce borrowing?", "borrowed_cash"),
    ("reduced_penalties", "Did GA reduce penalties?", "total_penalty"),
]


# ============================================================
# FORMATTING HELPERS
# ============================================================

def _format_value(value: Any) -> str:

    if value is None:
        return "N/A"

    if isinstance(value, bool):
        return str(value)

    if isinstance(value, float):

        if math.isinf(value):
            return "inf" if value > 0 else "-inf"

        return f"{value:,.4f}"

    return str(value)


def _format_optional(value: Optional[float], suffix: str = "") -> str:

    if value is None:
        return "N/A"

    return f"{value:,.4f}{suffix}"


def _direction_to_yesno(direction: str) -> str:

    if direction == "GA_BETTER":
        return "YES"

    if direction == "RANDOM_BETTER":
        return "NO"

    return "NO CHANGE"


# ============================================================
# UNIFIED METRIC ROWS (fitness + GA score components + all
# SettlementMetrics fields)
# ============================================================

def _numeric_or_none(value: Any) -> Optional[float]:

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)

    return None


def _higher_is_better_row(
    name: str,
    ga_value: Any,
    random_value: Any,
) -> Dict[str, Any]:

    ga_numeric = _numeric_or_none(ga_value)
    random_numeric = _numeric_or_none(random_value)

    if ga_numeric is None or random_numeric is None:
        return {
            "metric": name,
            "ga_value": ga_value if ga_value is not None else "N/A",
            "random_value": random_value if random_value is not None else "N/A",
            "difference": None,
            "percentage_change": None,
            "better": "N/A",
        }

    if math.isinf(ga_numeric) or math.isinf(random_numeric):
        difference = None
        percentage_change = None
    else:
        difference = random_numeric - ga_numeric
        percentage_change = (
            None
            if ga_numeric == 0
            else ((random_numeric - ga_numeric) / abs(ga_numeric)) * 100.0
        )

    if ga_numeric == random_numeric:
        better = "Equal"
    elif ga_numeric > random_numeric:
        better = "Better"
    else:
        better = "Worse"

    return {
        "metric": name,
        "ga_value": ga_value,
        "random_value": random_value,
        "difference": difference,
        "percentage_change": percentage_change,
        "better": better,
    }


def build_full_metric_rows(
    comparison: GAVsRandomComparison,
) -> List[Dict[str, Any]]:
    """
    One row per metric: overall fitness, every GA score component,
    then every SettlementMetrics field (via the already-computed
    comparison_report). Nothing is omitted -- a missing value is
    written explicitly as "N/A" rather than skipped.
    """

    report = comparison.comparison_report

    rows: List[Dict[str, Any]] = [
        _higher_is_better_row("fitness", report.ga_fitness, report.random_fitness)
    ]

    random_chromosome = comparison.random_baseline.chromosome

    for name in SCORE_COMPONENT_NAMES:
        ga_value = getattr(comparison.ga_chromosome, name, None)
        random_value = getattr(random_chromosome, name, None)
        rows.append(_higher_is_better_row(name, ga_value, random_value))

    for row in report.rows:
        rows.append(
            {
                "metric": row.metric_name,
                "ga_value": row.ga_value,
                "random_value": row.random_value,
                "difference": row.difference,
                "percentage_change": row.percentage_change,
                "better": DIRECTION_TO_LABEL.get(row.direction, row.direction),
            }
        )

    return rows


# ============================================================
# INTERPRETATION (deterministic, no LLM)
# ============================================================

def build_interpretation(comparison: GAVsRandomComparison) -> Dict[str, Any]:

    report = comparison.comparison_report

    rows_by_name = {row.metric_name: row for row in report.rows}

    answers: Dict[str, str] = {}
    lines: List[str] = []

    for key, question, metric_name in INTERPRETATION_QUESTIONS:

        if metric_name is None:
            # Overall fitness: not a SettlementMetrics field, compare
            # the two fitness scalars directly.
            if report.ga_fitness > report.random_fitness:
                answer = "YES"
            elif report.ga_fitness < report.random_fitness:
                answer = "NO"
            else:
                answer = "NO CHANGE"
        else:
            row = rows_by_name.get(metric_name)
            answer = "N/A" if row is None else _direction_to_yesno(row.direction)

        answers[key] = answer
        lines.append(f"{question} {answer}")

    ga_better = sum(1 for row in report.rows if row.direction == "GA_BETTER")
    random_better = sum(1 for row in report.rows if row.direction == "RANDOM_BETTER")
    other = len(report.rows) - ga_better - random_better

    return {
        "answers": answers,
        "lines": lines,
        "ga_better_metric_count": ga_better,
        "random_better_metric_count": random_better,
        "equal_or_neutral_metric_count": other,
        "fitness_verdict": (
            "GA higher"
            if report.ga_fitness > report.random_fitness
            else "random higher"
            if report.random_fitness > report.ga_fitness
            else "tied"
        ),
    }


# ============================================================
# SETTLEMENT METRICS / ASSESSMENT SERIALIZATION
# ============================================================

def _settlement_metrics_dict(metrics) -> Dict[str, Any]:

    return {field.name: getattr(metrics, field.name) for field in dataclasses.fields(metrics)}


def _assessment_dict(
    assessment: Optional[LiquidityAssessment | RiskAssessment],
) -> Optional[Dict[str, Any]]:

    if assessment is None:
        return None

    return dataclasses.asdict(assessment)


# ============================================================
# EXPERIMENT METADATA
# ============================================================

def build_experiment_metadata(
    *,
    completed_state: Dict[str, Any],
    comparison: GAVsRandomComparison,
    comparison_config: ComparisonConfig,
    run_dir: str,
    timestamp: str,
) -> Dict[str, Any]:

    ga_config = completed_state.get("ga_config")
    scheduler_memory = completed_state.get("scheduler_memory") or {}

    ga_trade_ids = set(comparison.ga_chromosome.trade_order)
    random_trade_ids = set(comparison.random_baseline.chromosome.trade_order)

    return {
        "timestamp": timestamp,
        "run_directory": run_dir,
        "number_of_trades": len(completed_state.get("trades") or []),
        "ga_configuration": (
            dataclasses.asdict(ga_config) if ga_config is not None else None
        ),
        "random_baseline_seed": comparison.random_baseline.random_seed,
        "frozen_market_event_count": comparison.frozen_market_event_count,
        "market_scenario_reused": scheduler_memory.get("market_scenario_reused"),
        "trade_sets_identical": ga_trade_ids == random_trade_ids,
        "frozen_market_scenario_fingerprint": comparison.ga_scenario_fingerprint,
    }


# ============================================================
# JSON PAYLOAD
# ============================================================

def build_json_payload(
    *,
    completed_state: Dict[str, Any],
    comparison: GAVsRandomComparison,
    comparison_config: ComparisonConfig,
    run_dir: str,
    timestamp: str,
) -> Dict[str, Any]:

    metadata = build_experiment_metadata(
        completed_state=completed_state,
        comparison=comparison,
        comparison_config=comparison_config,
        run_dir=run_dir,
        timestamp=timestamp,
    )

    fairness_validation = comparison.fairness_validation

    fairness_payload = {
        "checks": [
            {
                "name": check.name,
                "passed": check.passed,
                "result": "PASS" if check.passed else "FAIL",
                "detail": check.detail,
            }
            for check in fairness_validation.checks
        ],
        "all_passed": fairness_validation.all_passed,
    }

    ga_chromosome = comparison.ga_chromosome
    random_chromosome = comparison.random_baseline.chromosome

    ga_result = {
        "trade_order": list(ga_chromosome.trade_order),
        "fitness": ga_chromosome.fitness,
        "score_components": {
            name: getattr(ga_chromosome, name) for name in SCORE_COMPONENT_NAMES
        },
        "settlement_metrics": _settlement_metrics_dict(comparison.comparison_report.ga_metrics),
        "liquidity_assessment": _assessment_dict(comparison.ga_liquidity_assessment),
        "risk_assessment": _assessment_dict(comparison.ga_risk_assessment),
    }

    random_result = {
        "random_seed": comparison.random_baseline.random_seed,
        "trade_order": list(random_chromosome.trade_order),
        "fitness": random_chromosome.fitness,
        "score_components": {
            name: getattr(random_chromosome, name) for name in SCORE_COMPONENT_NAMES
        },
        "settlement_metrics": _settlement_metrics_dict(
            comparison.comparison_report.random_metrics
        ),
        "liquidity_assessment": _assessment_dict(comparison.random_liquidity_assessment),
        "risk_assessment": _assessment_dict(comparison.random_risk_assessment),
    }

    comparison_rows = build_full_metric_rows(comparison)

    interpretation = build_interpretation(comparison)

    return {
        "experiment_metadata": metadata,
        "fairness_validation": fairness_payload,
        "ga_result": ga_result,
        "random_result": random_result,
        "comparison": {"rows": comparison_rows},
        "interpretation": interpretation,
    }


# ============================================================
# CSV ROWS
# ============================================================

CSV_FIELDNAMES = [
    "metric",
    "ga_value",
    "random_value",
    "difference",
    "percentage_change",
    "better",
]


def build_csv_rows(comparison: GAVsRandomComparison) -> List[Dict[str, Any]]:

    rows = build_full_metric_rows(comparison)

    csv_rows = []

    for row in rows:
        csv_rows.append(
            {
                "metric": row["metric"],
                "ga_value": row["ga_value"] if row["ga_value"] is not None else "N/A",
                "random_value": (
                    row["random_value"] if row["random_value"] is not None else "N/A"
                ),
                "difference": (
                    "N/A" if row["difference"] is None else row["difference"]
                ),
                "percentage_change": (
                    "N/A"
                    if row["percentage_change"] is None
                    else row["percentage_change"]
                ),
                "better": row["better"],
            }
        )

    return csv_rows


# ============================================================
# MARKDOWN REPORT
# ============================================================

def _markdown_metrics_table(metrics) -> str:

    lines = ["| Field | Value |", "|---|---|"]

    for field in dataclasses.fields(metrics):
        value = getattr(metrics, field.name)
        lines.append(f"| {field.name} | {_format_value(value)} |")

    return "\n".join(lines)


def _markdown_score_table(chromosome) -> str:

    lines = ["| Score Component | Value |", "|---|---|"]

    for name in SCORE_COMPONENT_NAMES:
        lines.append(f"| {name} | {_format_value(getattr(chromosome, name, None))} |")

    return "\n".join(lines)


def _markdown_assessment(
    title: str,
    assessment: Optional[LiquidityAssessment | RiskAssessment],
) -> str:

    if assessment is None:
        return f"**{title}**: not available (rule analysis disabled for this run)."

    reasons = "\n".join(f"  - {reason}" for reason in assessment.reasons)

    return (
        f"**{title}**\n\n"
        f"- Risk level: {assessment.risk_level}\n"
        f"- Recommendation: {assessment.recommendation}\n"
        f"- Reasons:\n{reasons}"
    )


def _markdown_trade_order(trade_order: List[str]) -> str:

    return "[" + ", ".join(trade_order) + "]"


def build_markdown_report(
    *,
    completed_state: Dict[str, Any],
    comparison: GAVsRandomComparison,
    comparison_config: ComparisonConfig,
    run_dir: str,
    timestamp: str,
) -> str:

    metadata = build_experiment_metadata(
        completed_state=completed_state,
        comparison=comparison,
        comparison_config=comparison_config,
        run_dir=run_dir,
        timestamp=timestamp,
    )

    fairness_validation = comparison.fairness_validation

    ga_chromosome = comparison.ga_chromosome
    random_chromosome = comparison.random_baseline.chromosome

    report = comparison.comparison_report

    interpretation = build_interpretation(comparison)

    metric_rows = build_full_metric_rows(comparison)

    lines: List[str] = []

    lines.append("=" * 50)
    lines.append("GA VS RANDOM TRADE ORDER COMPARISON")
    lines.append("=" * 50)
    lines.append("")

    # --------------------------------------------------------
    # 1. EXPERIMENT CONFIGURATION
    # --------------------------------------------------------
    lines.append("## 1. EXPERIMENT CONFIGURATION")
    lines.append("")
    lines.append(f"- Timestamp: {metadata['timestamp']}")
    lines.append(f"- Number of trades: {metadata['number_of_trades']}")
    lines.append("- GA configuration:")
    ga_config_dict = metadata["ga_configuration"] or {}
    for key, value in ga_config_dict.items():
        lines.append(f"  - {key}: {value}")
    lines.append(f"- Random baseline seed: {metadata['random_baseline_seed']}")
    lines.append(
        f"- Number of frozen market events: {metadata['frozen_market_event_count']}"
    )
    lines.append(f"- Scenario reused: {metadata['market_scenario_reused']}")
    lines.append(f"- Trade sets identical: {metadata['trade_sets_identical']}")
    lines.append(
        "- Frozen market scenario fingerprint: "
        f"{metadata['frozen_market_scenario_fingerprint']}"
    )
    lines.append("")

    # --------------------------------------------------------
    # 2. FAIRNESS VALIDATION
    # --------------------------------------------------------
    lines.append("## 2. FAIRNESS VALIDATION")
    lines.append("")
    lines.append("| Check | Result | Detail |")
    lines.append("|---|---|---|")
    for check in fairness_validation.checks:
        result = "PASS" if check.passed else "FAIL"
        lines.append(f"| {check.name} | {result} | {check.detail} |")
    lines.append("")

    # --------------------------------------------------------
    # 3. GA RESULT
    # --------------------------------------------------------
    lines.append("## 3. GA RESULT")
    lines.append("")
    lines.append("**Optimized order:**")
    lines.append("")
    lines.append(_markdown_trade_order(ga_chromosome.trade_order))
    lines.append("")
    lines.append(f"**Fitness:** {ga_chromosome.fitness:.4f}")
    lines.append("")
    lines.append("**GA score components:**")
    lines.append("")
    lines.append(_markdown_score_table(ga_chromosome))
    lines.append("")
    lines.append("**SettlementMetrics (GA):**")
    lines.append("")
    lines.append(_markdown_metrics_table(report.ga_metrics))
    lines.append("")
    lines.append(_markdown_assessment("GA Liquidity Assessment", comparison.ga_liquidity_assessment))
    lines.append("")
    lines.append(_markdown_assessment("GA Risk Assessment", comparison.ga_risk_assessment))
    lines.append("")

    # --------------------------------------------------------
    # 4. RANDOM BASELINE RESULT
    # --------------------------------------------------------
    lines.append("## 4. RANDOM BASELINE RESULT")
    lines.append("")
    lines.append(f"**Random seed:** {comparison.random_baseline.random_seed}")
    lines.append("")
    lines.append("**Random order:**")
    lines.append("")
    lines.append(_markdown_trade_order(random_chromosome.trade_order))
    lines.append("")
    lines.append(f"**Fitness:** {random_chromosome.fitness:.4f}")
    lines.append("")
    lines.append("**Random score components:**")
    lines.append("")
    lines.append(_markdown_score_table(random_chromosome))
    lines.append("")
    lines.append("**SettlementMetrics (Random):**")
    lines.append("")
    lines.append(_markdown_metrics_table(report.random_metrics))
    lines.append("")
    lines.append(
        _markdown_assessment(
            "Random Liquidity Assessment", comparison.random_liquidity_assessment
        )
    )
    lines.append("")
    lines.append(
        _markdown_assessment("Random Risk Assessment", comparison.random_risk_assessment)
    )
    lines.append("")

    # --------------------------------------------------------
    # 5. COMPARISON TABLE
    # --------------------------------------------------------
    lines.append("## 5. COMPARISON TABLE")
    lines.append("")
    lines.append("| Metric | GA | Random | Difference | % Change | Better/Worse/Equal |")
    lines.append("|---|---|---|---|---|---|")
    for row in metric_rows:
        lines.append(
            f"| {row['metric']} "
            f"| {_format_value(row['ga_value'])} "
            f"| {_format_value(row['random_value'])} "
            f"| {_format_optional(row['difference'])} "
            f"| {_format_optional(row['percentage_change'], '%')} "
            f"| {row['better']} |"
        )
    lines.append("")

    # --------------------------------------------------------
    # 6. INTERPRETATION
    # --------------------------------------------------------
    lines.append("## 6. INTERPRETATION")
    lines.append("")
    for line in interpretation["lines"]:
        lines.append(f"- {line}")
    lines.append("")
    lines.append(
        f"GA outperformed the random ordering on "
        f"{interpretation['ga_better_metric_count']} metric(s); "
        f"the random ordering outperformed GA on "
        f"{interpretation['random_better_metric_count']} metric(s); "
        f"{interpretation['equal_or_neutral_metric_count']} metric(s) "
        "were equal or scenario-descriptive (not directionally "
        "comparable)."
    )
    lines.append("")
    lines.append(
        f"Fitness: GA scored {report.ga_fitness:.2f} vs random "
        f"{report.random_fitness:.2f} ({interpretation['fitness_verdict']})."
    )
    lines.append("")

    # --------------------------------------------------------
    # 7. FINAL CONCLUSION
    # --------------------------------------------------------
    lines.append("## 7. FINAL CONCLUSION")
    lines.append("")
    if fairness_validation.all_passed:
        lines.append(
            "The GA-optimized ordering was evaluated against a random "
            "ordering under the exact same frozen market scenario. "
            "The comparison therefore isolates the effect of trade "
            "ordering from market-event randomness."
        )
    else:
        lines.append(
            "Fairness validation did NOT pass for this run (see "
            "section 2). The GA-vs-random comparison above cannot be "
            "considered a fair, apples-to-apples comparison and "
            "should not be used to draw conclusions about trade "
            "ordering."
        )
    lines.append("")

    return "\n".join(lines)
