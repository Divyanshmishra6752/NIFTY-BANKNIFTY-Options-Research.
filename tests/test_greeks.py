
import pytest

from src.options_pricing import (
    black_scholes_price,
    calculate_intrinsic_value,
    calculate_time_value
)


def test_call_option_price():
    price = black_scholes_price(
        26000, 26000, 30 / 365,
        0.065, 0.15, "CE"
    )
    assert price > 0


def test_put_option_price():
    price = black_scholes_price(
        26000, 26000, 30 / 365,
        0.065, 0.15, "PE"
    )
    assert price > 0


def test_put_call_parity():
    spot = 26000
    strike = 26000
    time = 30 / 365
    rate = 0.065
    volatility = 0.15
    dividend = 0.0

    call = black_scholes_price(
        spot, strike, time, rate, volatility, "CE", dividend
    )

    put = black_scholes_price(
        spot, strike, time, rate, volatility, "PE", dividend
    )

    lhs = call - put
    rhs = (
        spot * __import__("math").exp(-dividend * time)
        - strike * __import__("math").exp(-rate * time)
    )

    assert lhs == pytest.approx(rhs, abs=1e-8)


def test_expiry_call_price():
    assert black_scholes_price(
        26200, 26000, 0, 0.065, 0.15, "CE"
    ) == 200


def test_expiry_put_price():
    assert black_scholes_price(
        25800, 26000, 0, 0.065, 0.15, "PE"
    ) == 200


def test_intrinsic_value():
    assert calculate_intrinsic_value(
        26200, 26000, "CE"
    ) == 200


def test_time_value():
    assert calculate_time_value(
        250, 26000, 26000, "CE"
    ) == 250


def test_invalid_option_type():
    with pytest.raises(ValueError):
        black_scholes_price(
            26000, 26000, 30 / 365,
            0.065, 0.15, "XX"
        )


def test_invalid_volatility():
    with pytest.raises(ValueError):
        black_scholes_price(
            26000, 26000, 30 / 365,
            0.065, -0.15, "CE"
        )

from src.greeks import calculate_greeks


def test_call_delta():
    greeks = calculate_greeks(
        26000, 26000, 30 / 365,
        0.065, 0.15, "CE"
    )
    assert 0 < greeks["delta"] < 1


def test_put_delta():
    greeks = calculate_greeks(
        26000, 26000, 30 / 365,
        0.065, 0.15, "PE"
    )
    assert -1 < greeks["delta"] < 0


def test_gamma_positive():
    greeks = calculate_greeks(
        26000, 26000, 30 / 365,
        0.065, 0.15, "CE"
    )
    assert greeks["gamma"] > 0


def test_vega_positive():
    greeks = calculate_greeks(
        26000, 26000, 30 / 365,
        0.065, 0.15, "CE"
    )
    assert greeks["vega"] > 0


def test_theta_finite():
    greeks = calculate_greeks(
        26000, 26000, 30 / 365,
        0.065, 0.15, "CE"
    )
    assert isinstance(greeks["theta"], float)


def test_rho_finite():
    greeks = calculate_greeks(
        26000, 26000, 30 / 365,
        0.065, 0.15, "PE"
    )
    assert isinstance(greeks["rho"], float)


def test_invalid_expiry():
    import pytest

    with pytest.raises(ValueError):
        calculate_greeks(
            26000, 26000, 0,
            0.065, 0.15, "CE"
        )
