"""
settlement_rules.py

Deterministic business rules.

NO LLM DECISIONS.

Every judgement used by the agents
comes from here.
"""

from dataclasses import dataclass

from src.analytics.metrics_engine import SettlementMetrics


# ==========================================================
# DECISION MODEL
# ==========================================================

@dataclass
class SettlementDecision:

    settlement_health: str

    liquidity_health: str

    risk_level: str

    approve_schedule: bool

    findings: list[str]

    warnings: list[str]


# ==========================================================
# RULE ENGINE
# ==========================================================

class SettlementRuleEngine:

    @staticmethod
    def evaluate(
        metrics: SettlementMetrics,
    ) -> SettlementDecision:

        findings = []

        warnings = []

        # ----------------------------------------
        # Settlement
        # ----------------------------------------

        if metrics.settlement_rate == 100:

            settlement = "EXCELLENT"

            findings.append(
                "100% of trades settled successfully."
            )

        elif metrics.settlement_rate >= 98:

            settlement = "GOOD"

            warnings.append(
                "Minor settlement failures detected."
            )

        else:

            settlement = "POOR"

            warnings.append(
                "Settlement performance below acceptable threshold."
            )

        # ----------------------------------------
        # Liquidity
        # ----------------------------------------

        if metrics.liquidity_shortages > 0:

            liquidity = "CRITICAL"

            warnings.append(
                "Liquidity shortages occurred."
            )

        elif metrics.borrowed_cash > 0:

            liquidity = "WATCH"

            warnings.append(
                "Borrowing required."
            )

        elif metrics.liquidity_ratio < 1.2:

            liquidity = "WATCH"

            warnings.append(
                "Liquidity buffer is thin."
            )

        else:

            liquidity = "HEALTHY"

            findings.append(
                "Liquidity reserves sufficient."
            )

        # ----------------------------------------
        # Dependency Risk
        # ----------------------------------------

        if metrics.dependency_blocks > 20:

            risk = "HIGH"

            warnings.append(
                "Large number of dependency blocks."
            )

        elif metrics.dependency_blocks > 5:

            risk = "MEDIUM"

            warnings.append(
                "Dependency chains should be monitored."
            )

        else:

            risk = "LOW"

            findings.append(
                "Dependency risk acceptable."
            )

        # ----------------------------------------
        # Approval Logic
        # ----------------------------------------

        approve = (

            settlement == "EXCELLENT"

            and liquidity == "HEALTHY"

            and risk != "HIGH"

            and metrics.market_stress_events == 0

            and metrics.custodian_outages == 0

        )

        return SettlementDecision(

            settlement_health=settlement,

            liquidity_health=liquidity,

            risk_level=risk,

            approve_schedule=approve,

            findings=findings,

            warnings=warnings,
        )