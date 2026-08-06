"""
risk_rules.py

Deterministic settlement risk assessment.

The LLM must NEVER infer risk.

Risk is computed using deterministic business rules.
"""

from dataclasses import dataclass

from src.analytics.metrics_engine import SettlementMetrics


# ============================================================
# OUTPUT
# ============================================================

@dataclass
class RiskAssessment:

    risk_level: str

    reasons: list[str]

    recommendation: str


# ============================================================
# RULE ENGINE
# ============================================================

class RiskRules:

    @staticmethod
    def evaluate(
        metrics: SettlementMetrics,
    ) -> RiskAssessment:

        risk_level = "LOW"

        reasons = []

        # --------------------------------------------------
        # Settlement failures
        # --------------------------------------------------

        if metrics.failed_trades > 0:

            risk_level = "HIGH"

            reasons.append(
                f"{metrics.failed_trades} trades failed settlement."
            )

        # --------------------------------------------------
        # Delayed trades
        # --------------------------------------------------

        if metrics.delayed_trades > 0:

            if risk_level != "HIGH":

                risk_level = "MEDIUM"

            reasons.append(
                f"{metrics.delayed_trades} trades settled late."
            )

        # --------------------------------------------------
        # Missed deadlines
        # --------------------------------------------------

        if metrics.missed_deadlines > 0:

            risk_level = "HIGH"

            reasons.append(
                f"{metrics.missed_deadlines} settlement deadlines missed."
            )

        # --------------------------------------------------
        # Dependency chains
        # --------------------------------------------------

        if metrics.dependency_blocks > 10:

            if risk_level != "HIGH":

                risk_level = "MEDIUM"

            reasons.append(
                f"High dependency count ({metrics.dependency_blocks})."
            )

        # --------------------------------------------------
        # Liquidity shortages contribute to settlement risk
        # --------------------------------------------------

        if metrics.liquidity_shortages > 0:

            risk_level = "HIGH"

            reasons.append(
                "Liquidity shortages occurred."
            )

        # --------------------------------------------------
        # Emergency borrowing
        # --------------------------------------------------

        if metrics.borrowing_events:

            if risk_level != "HIGH":

                risk_level = "MEDIUM"

            reasons.append(
                "Emergency borrowing required."
            )

        # --------------------------------------------------
        # Market stress
        # --------------------------------------------------

        if metrics.market_stress_events > 0:

            if risk_level != "HIGH":

                risk_level = "MEDIUM"

            reasons.append(
                f"{metrics.market_stress_events} market stress event(s)."
            )

        # --------------------------------------------------
        # Healthy settlement
        # --------------------------------------------------

        if not reasons:

            reasons.extend([
                "100% settlement achieved.",
                "No failed trades.",
                "No delayed trades.",
                "No liquidity shortages.",
                "No missed deadlines."
            ])

        # --------------------------------------------------
        # Recommendation
        # --------------------------------------------------

        recommendation = {

            "LOW":
                "Current settlement risk is acceptable.",

            "MEDIUM":
                "Increase operational monitoring.",

            "HIGH":
                "Immediate investigation required."

        }[risk_level]

        return RiskAssessment(

            risk_level=risk_level,

            reasons=reasons,

            recommendation=recommendation,
        )