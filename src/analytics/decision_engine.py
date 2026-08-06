"""
decision_engine.py

Deterministic settlement approval engine.

The engine is the single source of truth for whether
the current settlement schedule is acceptable.
"""

from dataclasses import dataclass

from src.analytics.metrics_engine import SettlementMetrics


@dataclass(slots=True)
class DecisionResult:

    decision: str

    reasons: list[str]

    passed: bool

    optimization_targets: list[str]


class DecisionEngine:

    # =====================================================
    # APPROVAL THRESHOLDS
    # =====================================================

    MIN_SETTLEMENT_RATE = 98.0

    MIN_LIQUIDITY_RATIO = 1.0

    MAX_DEPENDENCY_BLOCKS = 10

    # =====================================================
    # EVALUATE
    # =====================================================

    @staticmethod
    def evaluate(
        metrics: SettlementMetrics,
    ) -> DecisionResult:

        reasons: list[str] = []

        optimization_targets: list[str] = []

        passed = True

        # =================================================
        # SETTLEMENT RATE
        # =================================================

        if (
            metrics.settlement_rate
            <
            DecisionEngine.MIN_SETTLEMENT_RATE
        ):

            passed = False

            reasons.append(
                "Settlement rate below required threshold."
            )

            optimization_targets.append(
                "SETTLEMENT"
            )

        # =================================================
        # FAILED TRADES
        # =================================================

        if metrics.failed_trades > 0:

            passed = False

            reasons.append(
                f"{metrics.failed_trades} failed trades detected."
            )

            optimization_targets.append(
                "FAILURES"
            )

        # =================================================
        # LIQUIDITY SHORTAGES
        # =================================================

        if metrics.liquidity_shortages > 0:

            passed = False

            reasons.append(
                "Liquidity shortages detected."
            )

            optimization_targets.append(
                "LIQUIDITY"
            )

        # =================================================
        # LIQUIDITY RATIO
        # =================================================

        if (
            metrics.liquidity_ratio
            <
            DecisionEngine.MIN_LIQUIDITY_RATIO
        ):

            passed = False

            reasons.append(
                "Liquidity ratio below threshold."
            )

            optimization_targets.append(
                "LIQUIDITY"
            )

        # =================================================
        # CASH BUFFER
        # =================================================

        if metrics.cash_buffer < 0:

            passed = False

            reasons.append(
                "Negative cash buffer detected."
            )

            optimization_targets.append(
                "LIQUIDITY"
            )

        # =================================================
        # MISSED DEADLINES
        # =================================================

        if metrics.missed_deadlines > 0:

            passed = False

            reasons.append(
                f"{metrics.missed_deadlines} deadlines missed."
            )

            optimization_targets.append(
                "DEADLINES"
            )

        # =================================================
        # DEPENDENCY BLOCKS
        # =================================================

        if (
            metrics.dependency_blocks
            >
            DecisionEngine.MAX_DEPENDENCY_BLOCKS
        ):

            passed = False

            reasons.append(
                "Dependency blocking exceeded threshold."
            )

            optimization_targets.append(
                "DEPENDENCY"
            )

        # =================================================
        # BORROWING
        # =================================================

        if metrics.borrowed_cash > 0:

            reasons.append(
                "Borrowing was required."
            )

            optimization_targets.append(
                "BORROWING"
            )

        # =================================================
        # DELAYS
        # =================================================

        if metrics.delayed_trades > 0:

            reasons.append(
                f"{metrics.delayed_trades} trades experienced delays."
            )

            optimization_targets.append(
                "DELAYS"
            )

        # =================================================
        # MARKET STRESS
        # =================================================

        if metrics.market_stress_events > 0:

            reasons.append(
                f"{metrics.market_stress_events} market stress "
                "event(s) were processed."
            )

            optimization_targets.append(
                "MARKET_STRESS"
            )

            # Market stress alone does not reject the schedule.
            #
            # It only causes reoptimization if it creates
            # actual operational impact.

            if (
                metrics.failed_trades > 0
                or
                metrics.delayed_trades > 0
                or
                metrics.missed_deadlines > 0
            ):

                passed = False

                reasons.append(
                    "Market stress caused operational impact."
                )

        # =================================================
        # PENALTIES
        # =================================================

        if metrics.total_penalty > 0:

            reasons.append(
                "Settlement penalties were incurred."
            )

            optimization_targets.append(
                "PENALTY"
            )

        # =================================================
        # REMOVE DUPLICATE TARGETS
        # =================================================

        optimization_targets = list(
            dict.fromkeys(
                optimization_targets
            )
        )

        # =================================================
        # FINAL DECISION
        # =================================================

        if passed:

            decision = "APPROVE"

            if not reasons:

                reasons.append(
                    "All settlement approval rules were satisfied."
                )

        else:

            decision = "REOPTIMIZE"

        return DecisionResult(

            decision=decision,

            reasons=reasons,

            passed=passed,

            optimization_targets=optimization_targets,

        )