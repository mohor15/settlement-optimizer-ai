"""
fx_engine.py

Foreign exchange conversion engine.

Responsibilities
----------------
- Convert supported currencies into USD
- Maintain base FX rates
- Apply temporary market FX shocks
- Reset temporary shocks
- Track active FX conditions

The simulation internally settles all financial
obligations in USD.

Trade amounts remain denominated in their original currency.

Only the USD conversion value changes.
"""

from typing import Dict

from src.data.enums import Currency


class FXEngine:
    """
    Central FX conversion engine.

    Every trade conversion into USD passes through this class.

    Example
    -------

    EUR 100,000
    base EUR/USD rate = 1.08

    Normal USD value:

        100,000 * 1.08 = 108,000 USD

    With +10% FX shock:

        effective rate = 1.08 * 1.10
                       = 1.188

        USD value = 118,800 USD
    """

    # =====================================================
    # BASE FX RATES
    # =====================================================

    BASE_RATES_TO_USD: Dict[str, float] = {

        # -------------------------------------------------
        # Base currency
        # -------------------------------------------------

        "USD": 1.00,

        # -------------------------------------------------
        # Major currencies
        # -------------------------------------------------

        "EUR": 1.08,

        "GBP": 1.27,

        "JPY": 0.0067,

        "CHF": 1.12,

        # -------------------------------------------------
        # Additional currencies
        # -------------------------------------------------

        "CAD": 0.73,

        "AUD": 0.66,

        # -------------------------------------------------
        # Emerging markets
        # -------------------------------------------------

        "INR": 0.012,

        "CNY": 0.138,

    }

    # =====================================================
    # DYNAMIC FX STATE
    # =====================================================

    _active_shocks: Dict[str, float] = {}

    # =====================================================
    # BASIC CONVERSION
    # =====================================================

    @classmethod
    def to_usd(
        cls,
        amount: float,
        currency,
    ) -> float:
        """
        Convert a native currency amount into USD.

        The currently active FX shock is applied
        to the base exchange rate.

        Supports:

            Currency.USD

        and:

            "USD"
    """

        if amount < 0:

            raise ValueError(

                "FX conversion amount "
                "cannot be negative."

            )

        normalized_currency = (

            cls._normalize_currency(

                currency

            )

        )

        effective_rate = (

            cls.get_effective_rate(

                normalized_currency

            )

        )

        return (

            amount
            * effective_rate

        )

    # =====================================================
    # CURRENCY NORMALIZATION
    # =====================================================

    @classmethod
    def _normalize_currency(
        cls,
        currency,
    ) -> str:
        """
        Normalize and validate a currency.

        Supported inputs:

            Currency.USD

            "USD"

            "usd"

        The important case here is:

            str(Currency.USD)
                -> "Currency.USD"

        Therefore enum values must be extracted
        using `.value`.
        """

        # -------------------------------------------------
        # Enum input
        # -------------------------------------------------

        if isinstance(

            currency,

            Currency,

        ):

            normalized = (

                currency.value

            )

        # -------------------------------------------------
        # String input
        # -------------------------------------------------

        else:

            normalized = (

                str(

                    currency

                )

                .strip()

                .upper()

            )

        # -------------------------------------------------
        # Validate
        # -------------------------------------------------

        if normalized not in (

            cls.BASE_RATES_TO_USD

        ):

            raise ValueError(

                f"Unsupported currency: "
                f"{normalized}"

            )

        return normalized

    # =====================================================
    # APPLY SINGLE-CURRENCY SHOCK
    # =====================================================

    @classmethod
    def apply_shock(
        cls,
        currency,
        shock_percentage: float,
    ) -> None:
        """
        Apply a temporary FX shock to one currency.

        Examples:

            0.10
                -> 10% stronger against USD

            -0.10
                -> 10% weaker against USD
        """

        normalized_currency = (

            cls._normalize_currency(

                currency

            )

        )

        if shock_percentage <= -1.0:

            raise ValueError(

                "FX shock cannot reduce "
                "the rate to zero or below."

            )

        cls._active_shocks[

            normalized_currency

        ] = shock_percentage

    # =====================================================
    # APPLY GLOBAL SHOCK
    # =====================================================

    @classmethod
    def apply_global_shock(
        cls,
        shock_percentage: float,
    ) -> None:
        """
        Apply the same FX shock to every
        supported non-USD currency.

        USD remains unchanged.
        """

        if shock_percentage <= -1.0:

            raise ValueError(

                "FX shock cannot reduce "
                "the rate to zero or below."

            )

        for currency in (

            cls.BASE_RATES_TO_USD

        ):

            if currency != "USD":

                cls._active_shocks[

                    currency

                ] = shock_percentage

    # =====================================================
    # CLEAR SINGLE SHOCK
    # =====================================================

    @classmethod
    def clear_shock(
        cls,
        currency,
    ) -> None:
        """
        Remove the active shock from one currency.
        """

        normalized_currency = (

            cls._normalize_currency(

                currency

            )

        )

        cls._active_shocks.pop(

            normalized_currency,

            None,

        )

    # =====================================================
    # RESET ALL SHOCKS
    # =====================================================

    @classmethod
    def reset_shocks(
        cls,
    ) -> None:
        """
        Remove all active FX shocks.

        Used:

        - before a fresh simulation run
        - after market recovery
        - when a shock expires
        """

        cls._active_shocks.clear()

    # =====================================================
    # GET EFFECTIVE RATE
    # =====================================================

    @classmethod
    def get_effective_rate(
        cls,
        currency,
    ) -> float:
        """
        Return the current effective FX rate.

        Formula:

            effective_rate =
                base_rate * (1 + shock)
        """

        normalized_currency = (

            cls._normalize_currency(

                currency

            )

        )

        base_rate = (

            cls.BASE_RATES_TO_USD[

                normalized_currency

            ]

        )

        shock = (

            cls._active_shocks.get(

                normalized_currency,

                0.0,

            )

        )

        return (

            base_rate

            * (

                1.0

                + shock

            )

        )

    # =====================================================
    # GET ACTIVE SHOCKS
    # =====================================================

    @classmethod
    def get_active_shocks(
        cls,
    ) -> Dict[str, float]:
        """
        Return a copy of all currently active
        FX shocks.
        """

        return dict(

            cls._active_shocks

        )