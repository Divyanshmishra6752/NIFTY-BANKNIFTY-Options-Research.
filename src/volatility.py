
"""
Volatility Research Engine
Historical and Implied Volatility
NIFTY & BANK NIFTY Options Research
"""

import numpy as np
from scipy.optimize import brentq

from src.options_pricing import black_scholes_price


def calculate_historical_volatility(
    prices,
    periods_per_year: int = 252
) -> float:
    """
    Calculate annualized historical volatility using log returns.

    Default assumption: 252 trading days per year.
    Returns volatility as a decimal.
    """

    prices = np.asarray(prices, dtype=float)

    if prices.ndim != 1 or len(prices) < 3:
        raise ValueError("At least three valid prices are required.")

    if not np.all(np.isfinite(prices)) or np.any(prices <= 0):
        raise ValueError("Prices must be finite and positive.")

    if periods_per_year <= 0:
        raise ValueError("Periods per year must be positive.")

    log_returns = np.diff(np.log(prices))

    volatility = np.std(log_returns, ddof=1) * np.sqrt(periods_per_year)

    return float(volatility)


def calculate_implied_volatility(
    market_price: float,
    spot: float,
    strike: float,
    time_to_expiry: float,
    risk_free_rate: float,
    option_type: str,
    dividend_yield: float = 0.0
) -> float:
    """
    Calculate implied volatility using the Black-Scholes model.

    Returns volatility as a decimal.
    Example: 0.20 means 20% implied volatility.
    """

    if not np.all(np.isfinite([
        market_price, spot, strike, time_to_expiry,
        risk_free_rate, dividend_yield
    ])):
        raise ValueError("Inputs must be finite numbers.")

    if market_price <= 0:
        raise ValueError("Market option price must be positive.")

    if spot <= 0 or strike <= 0:
        raise ValueError("Spot and strike must be positive.")

    if time_to_expiry <= 0:
        raise ValueError("Time to expiry must be positive.")

    if dividend_yield < 0:
        raise ValueError("Dividend yield cannot be negative.")

    if option_type not in ("CE", "PE"):
        raise ValueError("Option type must be CE or PE.")

    # European option no-arbitrage price bounds
    discounted_spot = spot * np.exp(-dividend_yield * time_to_expiry)
    discounted_strike = strike * np.exp(-risk_free_rate * time_to_expiry)

    if option_type == "CE":
        lower_bound = max(discounted_spot - discounted_strike, 0)
        upper_bound = discounted_spot
    else:
        lower_bound = max(discounted_strike - discounted_spot, 0)
        upper_bound = discounted_strike

    if not lower_bound < market_price < upper_bound:
        raise ValueError(
            "Market price is outside the valid Black-Scholes bounds."
        )

    def pricing_error(volatility):
        theoretical_price = black_scholes_price(
            spot=spot,
            strike=strike,
            time_to_expiry=time_to_expiry,
            risk_free_rate=risk_free_rate,
            volatility=volatility,
            option_type=option_type,
            dividend_yield=dividend_yield
        )

        return theoretical_price - market_price

    try:
        implied_volatility = brentq(
            pricing_error,
            1e-6,
            5.0
        )
    except ValueError as error:
        raise ValueError(
            "Could not solve implied volatility within the supported range."
        ) from error

    return float(implied_volatility)
