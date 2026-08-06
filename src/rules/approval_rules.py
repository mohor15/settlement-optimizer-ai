"""
approval_rules.py

Deterministic approval engine.

The LLM never decides whether
a schedule is approved.

Python decides.

The LLM only explains the decision.
"""

from dataclasses import dataclass

from src.analytics.metrics_engine import SettlementMetrics


@dataclass
class ApprovalDecision:

    decision: str

    reasons: list[str]


class ApprovalRules:

    @staticmethod
    def evaluate(
        metrics: SettlementMetrics,
    ) -> ApprovalDecision:

        reasons = []

        approve = True

        # ----------------------------
        # Settlement quality
        # ----------------------------

        if metrics.settlement_rate < 98:

            approve = False

            reasons.append(
                "Settlement rate below 98%"
            )

        # ----------------------------
        # Failures
        # ----------------------------

        if metrics.failed_trades > 0:

            approve = False

            reasons.append(
                "Failed trades detected"
            )

        # ----------------------------
        # Borrowing
        # ----------------------------

        if metrics.borrowing_cost > 1_000_000:

            approve = False

            reasons.append(
                "Borrowing cost exceeded limit"
            )

        # ----------------------------
        # Liquidity shortages
        # ----------------------------

        if metrics.liquidity_shortages > 0:

            approve = False

            reasons.append(
                "Liquidity shortages occurred"
            )

        # ----------------------------
        # Deadline misses
        # ----------------------------

        if metrics.missed_deadlines > 0:

            approve = False

            reasons.append(
                "Settlement deadlines missed"
            )

        # ----------------------------
        # Liquidity ratio
        # ----------------------------

        if metrics.liquidity_ratio < 1.1:

            approve = False

            reasons.append(
                "Liquidity ratio below threshold"
            )

        if approve:

            reasons.append(
                "All approval criteria satisfied"
            )

            return ApprovalDecision(

                decision="APPROVE",

                reasons=reasons

            )

        return ApprovalDecision(

            decision="REOPTIMIZE",

            reasons=reasons

        )