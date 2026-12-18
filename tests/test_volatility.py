
import pytest

from src.volatility import (
    calculate_historical_volatility,
    calculate_implied_volatility
)


def test_historical_volatility_positive():
    prices = [100, 102, 101, 104, 103, 106]

    result = calculate_historical_volatility(prices)

    assert result > 0


def test_historical_volatility_returns_float():
    prices = [100, 102, 101, 104, 103, 106]

    result = calculate_historical_volatility(prices)

    assert isinstance(result, float)


def test_historical_volatility_invalid_prices():
    with pytest.raises(ValueError):
        calculate_historical_volatility([100, 0, 105])


def test_historical_volatility_insufficient_data():
    with pytest.raises(ValueError):
        calculate_historical_volatility([100, 105])


def test_call_implied_volatility():
    result = calculate_implied_volatility(
        market_price=500,
        spot=26000,
        strike=26000,
        time_to_expiry=30 / 365,
        risk_free_rate=0.065,
        option_type="CE"
    )

    assert 0 < result < 5


def test_put_implied_volatility():
    result = calculate_implied_volatility(
        market_price=450,
        spot=26000,
        strike=26000,
        time_to_expiry=30 / 365,
        risk_free_rate=0.065,
        option_type="PE"
    )

    assert 0 < result < 5


def test_invalid_option_type():
    with pytest.raises(ValueError):
        calculate_implied_volatility(
            500, 26000, 26000,
            30 / 365, 0.065, "XX"
        )


def test_invalid_market_price():
    with pytest.raises(ValueError):
        calculate_implied_volatility(
            50000, 26000, 26000,
            30 / 365, 0.065, "CE"
        )
