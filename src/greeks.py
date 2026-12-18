
"""
Options Greeks Engine
Black-Scholes analytical Greeks
NIFTY & BANK NIFTY Options Research
"""

import math
from scipy.stats import norm


def calculate_greeks(
    spot: float,
    strike: float,
    time_to_expiry: float,
    risk_free_rate: float,
    volatility: float,
    option_type: str,
    dividend_yield: float = 0.0
) -> dict:
    """
    Calculate Black-Scholes Greeks.

    Units:
    Delta: per index point
    Gamma: per index point squared
    Theta: per calendar day
    Vega: per 1 percentage-point volatility change
    Rho: per 1 percentage-point annual rate change

    Theta, Vega and Rho are reported for a long option.
    """

    if spot <= 0 or strike <= 0:
        raise ValueError("Spot and strike must be positive.")

    if time_to_expiry <= 0:
        raise ValueError("Time to expiry must be positive.")

    if volatility <= 0:
        raise ValueError("Volatility must be positive.")

    if option_type not in ("CE", "PE"):
        raise ValueError("Option type must be CE or PE.")

    if dividend_yield < 0:
        raise ValueError("Dividend yield cannot be negative.")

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

    pdf_d1 = norm.pdf(d1)
    discounted_spot = math.exp(-dividend_yield * time_to_expiry)
    discounted_strike = math.exp(-risk_free_rate * time_to_expiry)

    gamma = (
        discounted_spot * pdf_d1
        / (spot * volatility * sqrt_time)
    )

    vega = (
        spot * discounted_spot * pdf_d1
        * sqrt_time / 100
    )

    if option_type == "CE":

        delta = discounted_spot * norm.cdf(d1)

        theta = (
            -spot * discounted_spot * pdf_d1 * volatility
            / (2 * sqrt_time)
            - risk_free_rate * strike * discounted_strike
            * norm.cdf(d2)
            + dividend_yield * spot * discounted_spot
            * norm.cdf(d1)
        ) / 365

        rho = (
            strike * time_to_expiry * discounted_strike
            * norm.cdf(d2) / 100
        )

    else:

        delta = -discounted_spot * norm.cdf(-d1)

        theta = (
            -spot * discounted_spot * pdf_d1 * volatility
            / (2 * sqrt_time)
            + risk_free_rate * strike * discounted_strike
            * norm.cdf(-d2)
            - dividend_yield * spot * discounted_spot
            * norm.cdf(-d1)
        ) / 365

        rho = (
            -strike * time_to_expiry * discounted_strike
            * norm.cdf(-d2) / 100
        )

    return {
        "delta": float(delta),
        "gamma": float(gamma),
        "theta": float(theta),
        "vega": float(vega),
        "rho": float(rho)
    }
