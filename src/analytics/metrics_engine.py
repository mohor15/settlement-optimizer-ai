"""
metrics_engine.py

Converts raw simulation metrics into analytical metrics
consumed by:

- Genetic Algorithm
- Agentic AI
- Risk Agent
- Critic Agent
- Dashboards
- Reports
"""

from dataclasses import dataclass
from typing import Dict


@dataclass(slots=True)
class SettlementMetrics:
    """
    Analytical metrics generated after one simulation run.
    """

    # =====================================================
    # TRADE METRICS
    # =====================================================

    total_trades: int

    settled_trades: int

    failed_trades: int

    delayed_trades: int

    settlement_rate: float

    failure_rate: float

    delay_rate: float

    # =====================================================
    # LIQUIDITY
    # =====================================================

    initial_cash: float

    available_cash: float

    cash_inflow: float

    cash_outflow: float

    net_cash_flow: float

    peak_cash_usage: float

    cash_buffer: float

    borrowed_cash: float

    borrowing_cost: float

    liquidity_shortages: int

    liquidity_ratio: float

    # =====================================================
    # CONSTRAINTS
    # =====================================================

    dependency_blocks: int

    unresolved_dependency_blocks: int

    missed_deadlines: int

    # =====================================================
    # FINANCIAL RISK
    # =====================================================

    total_penalty: float

    # =====================================================
    # MARKET EVENTS
    # =====================================================

    borrowing_events: bool

    market_events: int

    market_stress_events: int

    custodian_outages: int

    liquidity_injections: int

    market_recoveries: int

    processed_market_events: int

    disruptive_market_events: int


class MetricsEngine:

    # =====================================================
    # MAIN COMPUTATION
    # =====================================================

    @staticmethod
    def compute(state) -> SettlementMetrics:

        raw_metrics = state.metrics

        ledger = state.ledger

        event_log = state.event_log

        # =================================================
        # TRADE METRICS
        # =================================================

        total = raw_metrics.total_trades

        settled = raw_metrics.settled_trades

        failed = raw_metrics.failed_trades

        delayed = raw_metrics.delayed_trades

        settlement_rate = (

            settled / total * 100.0

            if total > 0

            else 0.0

        )

        failure_rate = (

            failed / total * 100.0

            if total > 0

            else 0.0

        )

        delay_rate = (

            delayed / total * 100.0

            if total > 0

            else 0.0

        )

        # =================================================
        # CASH METRICS
        # =================================================

        initial_cash = ledger.initial_cash

        available_cash = ledger.available_cash

        inflow = ledger.total_cash_inflow

        outflow = ledger.total_cash_outflow

        net_cash_flow = inflow - outflow

        peak_usage = ledger.peak_cash_usage

        # Cash buffer means current cash available
        # above the historical maximum cash usage.

        cash_buffer = (

            available_cash - peak_usage

        )

        borrowed_cash = ledger.borrowed_cash

        borrowing_cost = ledger.borrowing_cost

        shortages = (

            raw_metrics.liquidity_shortages

        )

        liquidity_ratio = (

            available_cash / peak_usage

            if peak_usage > 0

            else float("inf")

        )

        # =================================================
        # MARKET EVENTS
        # =================================================

        market_events = (

            event_log.get_market_events()

        )

        stress_events = 0

        custodian_outages = 0

        liquidity_injections = 0

        market_recoveries = 0

        disruptive_events = 0

        for event in market_events:

            event_type = (

                event.event_type.value

            )

            # -----------------------------------------
            # MARKET STRESS
            # -----------------------------------------

            if event_type == "MARKET_STRESS":

                stress_events += 1

                disruptive_events += 1

            # -----------------------------------------
            # CUSTODIAN OUTAGE
            # -----------------------------------------

            elif event_type == "CUSTODIAN_OUTAGE":

                custodian_outages += 1

                disruptive_events += 1

            # -----------------------------------------
            # LIQUIDITY INJECTION
            # -----------------------------------------

            elif event_type == "LIQUIDITY_INJECTION":

                liquidity_injections += 1

            # -----------------------------------------
            # RECOVERY
            # -----------------------------------------

            elif event_type == "MARKET_RECOVERY":

                market_recoveries += 1

            # -----------------------------------------
            # OTHER DISRUPTIVE EVENTS
            # -----------------------------------------

            elif event_type in {

                "FX_DELAY",

                "FX_SHOCK",

                "MARKET_SHOCK",

                "COUNTERPARTY_FAILURE",

                "CUSTODIAN_DELAY",

                "NETWORK_DELAY",

            }:

                disruptive_events += 1

        # =================================================
        # RETURN
        # =================================================

        return SettlementMetrics(

            total_trades=total,

            settled_trades=settled,

            failed_trades=failed,

            delayed_trades=delayed,

            settlement_rate=settlement_rate,

            failure_rate=failure_rate,

            delay_rate=delay_rate,

            initial_cash=initial_cash,

            available_cash=available_cash,

            cash_inflow=inflow,

            cash_outflow=outflow,

            net_cash_flow=net_cash_flow,

            peak_cash_usage=peak_usage,

            cash_buffer=cash_buffer,

            borrowed_cash=borrowed_cash,

            borrowing_cost=borrowing_cost,

            liquidity_shortages=shortages,

            liquidity_ratio=liquidity_ratio,

            dependency_blocks=(

                raw_metrics.dependency_blocks

            ),

            unresolved_dependency_blocks=(

                raw_metrics.unresolved_dependency_blocks

            ),

            missed_deadlines=(

                raw_metrics.missed_deadlines

            ),

            total_penalty=(

                raw_metrics.total_penalty

            ),

            borrowing_events=(

                borrowed_cash > 0.0

            ),

            market_events=len(market_events),

            market_stress_events=stress_events,

            custodian_outages=custodian_outages,

            liquidity_injections=liquidity_injections,

            market_recoveries=market_recoveries,

            processed_market_events=len(

                market_events

            ),

            disruptive_market_events=(

                disruptive_events

            ),

        )

    # =====================================================
    # SERIALIZATION
    # =====================================================

    @staticmethod
    def to_dict(

        metrics: SettlementMetrics,

    ) -> Dict:

        return {

            field: getattr(

                metrics,

                field,

            )

            for field

            in metrics.__dataclass_fields__

        }

    # =====================================================
    # RISK VIEW
    # =====================================================

    @staticmethod
    def risk_view(

        metrics: SettlementMetrics,

    ) -> Dict:

        return {

            "settlement_rate":

                metrics.settlement_rate,

            "failure_rate":

                metrics.failure_rate,

            "delay_rate":

                metrics.delay_rate,

            "failed_trades":

                metrics.failed_trades,

            "delayed_trades":

                metrics.delayed_trades,

            "dependency_blocks":

                metrics.dependency_blocks,

            "unresolved_dependency_blocks":

                metrics.unresolved_dependency_blocks,

            "missed_deadlines":

                metrics.missed_deadlines,

            "total_penalty":

                metrics.total_penalty,

            "liquidity_shortages":

                metrics.liquidity_shortages,

            "borrowing_events":

                metrics.borrowing_events,

            "market_stress_events":

                metrics.market_stress_events,

            "custodian_outages":

                metrics.custodian_outages,

            "disruptive_market_events":

                metrics.disruptive_market_events,

        }

    # =====================================================
    # LIQUIDITY VIEW
    # =====================================================

    @staticmethod
    def liquidity_view(

        metrics: SettlementMetrics,

    ) -> Dict:

        return {

            "initial_cash":

                metrics.initial_cash,

            "available_cash":

                metrics.available_cash,

            "cash_inflow":

                metrics.cash_inflow,

            "cash_outflow":

                metrics.cash_outflow,

            "net_cash_flow":

                metrics.net_cash_flow,

            "peak_cash_usage":

                metrics.peak_cash_usage,

            "cash_buffer":

                metrics.cash_buffer,

            "borrowed_cash":

                metrics.borrowed_cash,

            "borrowing_cost":

                metrics.borrowing_cost,

            "liquidity_shortages":

                metrics.liquidity_shortages,

            "liquidity_ratio":

                metrics.liquidity_ratio,

            "market_stress_events":

                metrics.market_stress_events,

            "processed_market_events":

                metrics.processed_market_events,

            "disruptive_market_events":

                metrics.disruptive_market_events,

        }