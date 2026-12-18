
"""
Black-Scholes Options Pricing Model
NIFTY & BANK NIFTY Options Research
"""

import math
from scipy.stats import norm


def black_scholes_price(
    spot: float,
    strike: float,
    time_to_expiry: float,
    risk_free_rate: float,
    volatility: float,
    option_type: str,
    dividend_yield: float = 0.0
) -> float:
    """
    Calculate European option theoretical price.

    Time to expiry is expressed in years.
    Rates and volatility are annualized decimals.
    """

    if spot <= 0 or strike <= 0:
        raise ValueError("Spot and strike must be positive.")

    if time_to_expiry < 0:
        raise ValueError("Time to expiry cannot be negative.")

    if volatility < 0:
        raise ValueError("Volatility cannot be negative.")

    if option_type not in ("CE", "PE"):
        raise ValueError("Option type must be CE or PE.")

    if dividend_yield < 0:
        raise ValueError("Dividend yield cannot be negative.")

    if time_to_expiry == 0:
        if option_type == "CE":
            return max(spot - strike, 0.0)
        return max(strike - spot, 0.0)

    discounted_spot = spot * math.exp(
        -dividend_yield * time_to_expiry
    )

    discounted_strike = strike * math.exp(
        -risk_free_rate * time_to_expiry
    )

    if volatility == 0:
        if option_type == "CE":
            return max(discounted_spot - discounted_strike, 0.0)
        return max(discounted_strike - discounted_spot, 0.0)

    sqrt_time = math.sqrt(time_to_expiry)

    d1 = (
        math.log(spot / strike)
        + (
            risk_free_rate
            - dividend_yield
            + 0.5 * volatility ** 2
        ) * time_to_expiry
    ) / (volatility * sqrt_time)

    d2 = d1 - volatility * sqrt_time

    if option_type == "CE":
        price = (
            discounted_spot * norm.cdf(d1)
            - discounted_strike * norm.cdf(d2)
        )

    else:
        price = (
            discounted_strike * norm.cdf(-d2)
            - discounted_spot * norm.cdf(-d1)
        )

    return float(price)


def calculate_intrinsic_value(
    spot: float,
    strike: float,
    option_type: str
) -> float:

    if spot <= 0 or strike <= 0:
        raise ValueError("Spot and strike must be positive.")

    if option_type == "CE":
        return max(spot - strike, 0.0)

    if option_type == "PE":
        return max(strike - spot, 0.0)

    raise ValueError("Option type must be CE or PE.")


def calculate_time_value(
    option_price: float,
    spot: float,
    strike: float,
    option_type: str
) -> float:
    """Calculate option time value."""

    if option_price < 0:
        raise ValueError("Option price cannot be negative.")

    intrinsic = calculate_intrinsic_value(
        spot, strike, option_type
    )

    return max(option_price - intrinsic, 0.0)
