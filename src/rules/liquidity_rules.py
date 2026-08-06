"""
liquidity_rules.py

Deterministic liquidity risk assessment.

No LLM calculations.

Implements objective liquidity risk rules that
can be audited by treasury and risk teams.
"""

from dataclasses import dataclass

from src.analytics.metrics_engine import SettlementMetrics


# ============================================================
# OUTPUT
# ============================================================

@dataclass
class LiquidityAssessment:

    risk_level: str

    reasons: list[str]

    recommendation: str


# ============================================================
# RULE ENGINE
# ============================================================

class LiquidityRules:

    @staticmethod
    def evaluate(
        metrics: SettlementMetrics,
    ) -> LiquidityAssessment:

        reasons = []

        risk_level = "LOW"

        # --------------------------------------------------
        # Liquidity shortages
        # --------------------------------------------------

        if metrics.liquidity_shortages > 0:

            risk_level = "HIGH"

            reasons.append(
                f"{metrics.liquidity_shortages} liquidity shortages occurred."
            )

        # --------------------------------------------------
        # Borrowing required
        # --------------------------------------------------

        if metrics.borrowed_cash > 0:

            if risk_level != "HIGH":

                risk_level = "MEDIUM"

            reasons.append(
                "Borrowing was required."
            )

        # --------------------------------------------------
        # Liquidity ratio
        # --------------------------------------------------

        if metrics.liquidity_ratio < 1.0:

            risk_level = "HIGH"

            reasons.append(
                "Liquidity ratio below 1.0."
            )

        elif metrics.liquidity_ratio < 1.5:

            if risk_level != "HIGH":

                risk_level = "MEDIUM"

            reasons.append(
                "Liquidity ratio below preferred threshold (1.5)."
            )

        # --------------------------------------------------
        # Cash buffer
        # --------------------------------------------------

        if metrics.cash_buffer <= 0:

            risk_level = "HIGH"

            reasons.append(
                "Cash buffer exhausted."
            )

        # --------------------------------------------------
        # Healthy liquidity
        # --------------------------------------------------

        if not reasons:

            reasons.extend([
                "No liquidity shortages.",
                "No borrowing required.",
                "Liquidity ratio within acceptable limits."
            ])

        # --------------------------------------------------
        # Recommendation
        # --------------------------------------------------

        recommendation = {

            "LOW":
                "Current liquidity position is acceptable.",

            "MEDIUM":
                "Monitor liquidity and borrowing requirements.",

            "HIGH":
                "Liquidity intervention recommended."

        }[risk_level]

        return LiquidityAssessment(

            risk_level=risk_level,

            reasons=reasons,

            recommendation=recommendation,
        )