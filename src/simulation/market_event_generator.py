import random

from src.simulation.events import MarketEvent
from src.data.enums import EventType


class MarketEventGenerator:

    REGIONS = [
        "APAC",
        "EMEA",
        "Americas",
    ]

    CUSTODIANS = [
        "BNY Mellon",
        "Euroclear",
        "DTCC",
        "State Street",
        "Clearstream",
    ]

    CURRENCIES = [
        "EUR",
        "GBP",
        "JPY",
        "CHF",
        "CAD",
        "AUD",
        "INR",
        "CNY",
    ]

    def __init__(
        self,
        seed: int = 42,
        force_events: bool = False,
    ):
        self.random = random.Random(seed)
        self.force_events = force_events

    # =====================================================
    # RANDOM MARKET SCENARIO
    # =====================================================

    def generate_events(self):

        if self.force_events:
            return self._generate_demo_events()

        events = []

        # -------------------------------------------------
        # PRIMARY MARKET STRESS
        # -------------------------------------------------

        primary_region = self.random.choice(self.REGIONS)

        stress_time = self.random.randint(35, 70)

        stress_severity = self.random.uniform(
            0.65,
            0.90,
        )

        events.append(
            MarketEvent(
                timestamp=stress_time,
                event_type=EventType.MARKET_STRESS,
                severity=stress_severity,
                description=f"Liquidity crisis in {primary_region}.",
                metadata={
                    "region": primary_region,
                },
            )
        )

        # -------------------------------------------------
        # OPTIONAL CUSTODIAN OUTAGE
        # -------------------------------------------------

        if self.random.random() < 0.75:

            custodian = self.random.choice(self.CUSTODIANS)

            outage_time = stress_time + self.random.randint(
                20,
                50,
            )

            outage_severity = self.random.uniform(
                0.70,
                1.00,
            )

            events.append(
                MarketEvent(
                    timestamp=outage_time,
                    event_type=EventType.CUSTODIAN_OUTAGE,
                    severity=outage_severity,
                    description=f"{custodian} unavailable.",
                    metadata={
                        "custodian": custodian,
                    },
                )
            )

        # -------------------------------------------------
        # OPTIONAL FX SHOCK
        # -------------------------------------------------

        if self.random.random() < 0.80:

            currency = self.random.choice(self.CURRENCIES)

            fx_time = stress_time + self.random.randint(
                35,
                80,
            )

            shock = self.random.uniform(
                0.10,
                0.25,
            )

            events.append(
                MarketEvent(
                    timestamp=fx_time,
                    event_type=EventType.FX_DELAY,
                    severity=shock,
                    description=f"{currency} appreciated by {shock:.1%}.",
                    metadata={
                        "currency": currency,
                        "shock_percentage": shock,
                    },
                )
            )

        # -------------------------------------------------
        # OPTIONAL SECONDARY STRESS
        # -------------------------------------------------

        if self.random.random() < 0.55:

            region_choices = [
                r
                for r in self.REGIONS
                if r != primary_region
            ]

            second_region = self.random.choice(region_choices)

            second_time = stress_time + self.random.randint(
                70,
                130,
            )

            second_severity = self.random.uniform(
                0.45,
                0.75,
            )

            events.append(
                MarketEvent(
                    timestamp=second_time,
                    event_type=EventType.MARKET_STRESS,
                    severity=second_severity,
                    description=f"Liquidity stress spreads to {second_region}.",
                    metadata={
                        "region": second_region,
                    },
                )
            )

        # -------------------------------------------------
        # LIQUIDITY SUPPORT
        # -------------------------------------------------

        injection_time = stress_time + self.random.randint(
            140,
            190,
        )

        injection_region = self.random.choice(self.REGIONS)

        injection_strength = self.random.uniform(
            0.60,
            0.90,
        )

        events.append(
            MarketEvent(
                timestamp=injection_time,
                event_type=EventType.LIQUIDITY_INJECTION,
                severity=injection_strength,
                description=f"Liquidity injected into {injection_region}.",
                metadata={
                    "region": injection_region,
                },
            )
        )

        # -------------------------------------------------
        # RECOVERY
        # -------------------------------------------------

        recovery_time = injection_time + self.random.randint(
            60,
            90,
        )

        events.append(
            MarketEvent(
                timestamp=recovery_time,
                event_type=EventType.MARKET_RECOVERY,
                severity=1.0,
                description="Market conditions recovered.",
                metadata={
                    "reset_fx": True,
                },
            )
        )

        events.sort(key=lambda e: e.timestamp)

        return events

    # =====================================================
    # DEMONSTRATION SCENARIO
    # =====================================================

    @staticmethod
    def _generate_demo_events():

        return [

            MarketEvent(
                timestamp=40,
                event_type=EventType.MARKET_STRESS,
                severity=0.90,
                description="Severe liquidity shortage in Americas.",
                metadata={
                    "region": "Americas",
                },
            ),

            MarketEvent(
                timestamp=70,
                event_type=EventType.CUSTODIAN_OUTAGE,
                severity=1.0,
                description="Euroclear unavailable.",
                metadata={
                    "custodian": "Euroclear",
                },
            ),

            MarketEvent(
                timestamp=110,
                event_type=EventType.FX_DELAY,
                severity=0.20,
                description="EUR strengthened by 20%.",
                metadata={
                    "currency": "EUR",
                    "shock_percentage": 0.20,
                },
            ),

            MarketEvent(
                timestamp=155,
                event_type=EventType.MARKET_STRESS,
                severity=0.70,
                description="Liquidity shortage spreads to APAC.",
                metadata={
                    "region": "APAC",
                },
            ),

            MarketEvent(
                timestamp=230,
                event_type=EventType.LIQUIDITY_INJECTION,
                severity=0.80,
                description="Emergency liquidity injected.",
                metadata={
                    "region": "Americas",
                },
            ),

            MarketEvent(
                timestamp=310,
                event_type=EventType.MARKET_RECOVERY,
                severity=1.0,
                description="Market recovered.",
                metadata={
                    "reset_fx": True,
                },
            ),

        ]