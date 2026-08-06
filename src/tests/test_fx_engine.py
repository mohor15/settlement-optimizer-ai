"""
test_fx_engine.py

Focused tests for the FX conversion engine.
"""

import pytest

from src.data.enums import Currency
from src.simulation.fx_engine import FXEngine


def test_currency_enum_conversion():

    FXEngine.reset_shocks()

    result = FXEngine.to_usd(

        amount=100.0,

        currency=Currency.EUR,

    )

    assert result == pytest.approx(

        108.0

    )


def test_string_currency_conversion():

    FXEngine.reset_shocks()

    result = FXEngine.to_usd(

        amount=100.0,

        currency="EUR",

    )

    assert result == pytest.approx(

        108.0

    )


def test_lowercase_currency_conversion():

    FXEngine.reset_shocks()

    result = FXEngine.to_usd(

        amount=100.0,

        currency="eur",

    )

    assert result == pytest.approx(

        108.0

    )


def test_usd_conversion_is_identity():

    FXEngine.reset_shocks()

    result = FXEngine.to_usd(

        amount=1000.0,

        currency=Currency.USD,

    )

    assert result == pytest.approx(

        1000.0

    )


def test_fx_shock_changes_conversion():

    FXEngine.reset_shocks()

    normal_value = FXEngine.to_usd(

        amount=100.0,

        currency=Currency.EUR,

    )

    FXEngine.apply_shock(

        currency=Currency.EUR,

        shock_percentage=0.10,

    )

    shocked_value = FXEngine.to_usd(

        amount=100.0,

        currency=Currency.EUR,

    )

    assert normal_value == pytest.approx(

        108.0

    )

    assert shocked_value == pytest.approx(

        118.8

    )

    FXEngine.reset_shocks()


def test_fx_shock_can_be_cleared():

    FXEngine.reset_shocks()

    FXEngine.apply_shock(

        currency=Currency.GBP,

        shock_percentage=0.20,

    )

    assert "GBP" in (

        FXEngine.get_active_shocks()

    )

    FXEngine.clear_shock(

        Currency.GBP

    )

    assert "GBP" not in (

        FXEngine.get_active_shocks()

    )


def test_global_fx_shock():

    FXEngine.reset_shocks()

    FXEngine.apply_global_shock(

        shock_percentage=0.10

    )

    assert FXEngine.to_usd(

        100.0,

        Currency.EUR,

    ) == pytest.approx(

        118.8

    )

    assert FXEngine.to_usd(

        100.0,

        Currency.GBP,

    ) == pytest.approx(

        139.7

    )

    assert FXEngine.to_usd(

        100.0,

        Currency.USD,

    ) == pytest.approx(

        100.0

    )

    FXEngine.reset_shocks()


def test_negative_amount_is_rejected():

    FXEngine.reset_shocks()

    with pytest.raises(

        ValueError

    ):

        FXEngine.to_usd(

            amount=-100.0,

            currency=Currency.USD,

        )


def test_unsupported_currency_is_rejected():

    FXEngine.reset_shocks()

    with pytest.raises(

        ValueError

    ):

        FXEngine.to_usd(

            amount=100.0,

            currency="XYZ",

        )