
"""
Options Payoff Engine
NIFTY & BANK NIFTY Options Research

Calculates expiry payoff and profit/loss for basic
European call and put option positions.
"""

from typing import Literal

import numpy as np
import pandas as pd


OptionType = Literal["CE", "PE"]
PositionType = Literal["BUY", "SELL"]


def calculate_intrinsic_value(
    spot_price: float,
    strike_price: float,
    option_type: OptionType
) -> float:
    """Calculate intrinsic value of a call or put option."""

    if spot_price <= 0 or strike_price <= 0:
        raise ValueError("Spot and strike prices must be positive.")

    if option_type == "CE":
        return max(spot_price - strike_price, 0.0)

    if option_type == "PE":
        return max(strike_price - spot_price, 0.0)

    raise ValueError("Option type must be CE or PE.")


def calculate_option_payoff(
    spot_price: float,
    strike_price: float,
    premium: float,
    option_type: OptionType,
    position_type: PositionType = "BUY",
    quantity: int = 1
) -> float:
    """
    Calculate total expiry P&L.

    quantity represents the number of option units,
    not the number of lots.
    """

    if premium < 0:
        raise ValueError("Premium cannot be negative.")

    if not isinstance(quantity, (int, np.integer)) or isinstance(
        quantity, (bool, np.bool_)
    ) or quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")

    intrinsic_value = calculate_intrinsic_value(
        spot_price,
        strike_price,
        option_type
    )

    if position_type == "BUY":
        pnl_per_unit = intrinsic_value - premium

    elif position_type == "SELL":
        pnl_per_unit = premium - intrinsic_value

    else:
        raise ValueError("Position type must be BUY or SELL.")

    return pnl_per_unit * quantity


def generate_payoff_table(
    strike_price: float,
    premium: float,
    option_type: OptionType,
    position_type: PositionType = "BUY",
    quantity: int = 1,
    price_range: float = 0.10,
    steps: int = 101
) -> pd.DataFrame:
    """
    Generate expiry P&L across a range of underlying prices.
    """

    if strike_price <= 0:
        raise ValueError("Strike price must be positive.")

    if not 0 < price_range <= 1:
        raise ValueError("Price range must be between 0 and 1.")

    if not isinstance(steps, (int, np.integer)) or isinstance(
        steps, (bool, np.bool_)
    ) or steps < 2:
        raise ValueError("Steps must be an integer of at least 2.")

    if premium < 0:
        raise ValueError("Premium cannot be negative.")

    prices = np.linspace(
        strike_price * (1 - price_range),
        strike_price * (1 + price_range),
        steps
    )

    pnl_values = [
        calculate_option_payoff(
            spot_price=float(price),
            strike_price=strike_price,
            premium=premium,
            option_type=option_type,
            position_type=position_type,
            quantity=quantity
        )
        for price in prices
    ]

    return pd.DataFrame({
        "Underlying_Price": prices,
        "Intrinsic_Value": [
            calculate_intrinsic_value(
                float(price), strike_price, option_type
            )
            for price in prices
        ],
        "Profit_Loss": pnl_values
    })


def calculate_breakeven(
    strike_price: float,
    premium: float,
    option_type: OptionType
) -> float:
    """Calculate the expiry breakeven price."""

    if strike_price <= 0:
        raise ValueError("Strike price must be positive.")

    if premium < 0:
        raise ValueError("Premium cannot be negative.")

    if option_type == "CE":
        return strike_price + premium

    if option_type == "PE":
        return strike_price - premium

    raise ValueError("Option type must be CE or PE.")


def calculate_max_profit_loss(
    premium: float,
    option_type: OptionType,
    position_type: PositionType,
    quantity: int = 1
) -> dict:
    """Calculate theoretical maximum profit and loss at expiry."""

    if premium < 0:
        raise ValueError("Premium cannot be negative.")

    if not isinstance(quantity, (int, np.integer)) or isinstance(
        quantity, (bool, np.bool_)
    ) or quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")

    if option_type not in ("CE", "PE"):
        raise ValueError("Option type must be CE or PE.")

    if position_type not in ("BUY", "SELL"):
        raise ValueError("Position type must be BUY or SELL.")

    if position_type == "BUY":
        return {
            "maximum_profit": (
                float("inf") if option_type == "CE" else -premium * quantity
            ),
            "maximum_loss": -premium * quantity
        }

    return {
        "maximum_profit": premium * quantity,
        "maximum_loss": (
            float("-inf") if option_type == "CE" else -float("inf")
        )
    }

def calculate_max_profit_loss(
    strike_price: float,
    premium: float,
    option_type: OptionType,
    position_type: PositionType,
    quantity: int = 1
) -> dict:
    """Calculate theoretical maximum profit and loss at expiry."""

    if strike_price <= 0:
        raise ValueError("Strike price must be positive.")

    if premium < 0:
        raise ValueError("Premium cannot be negative.")

    if not isinstance(quantity, (int, np.integer)) or isinstance(
        quantity, (bool, np.bool_)
    ) or quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")

    if option_type not in ("CE", "PE"):
        raise ValueError("Option type must be CE or PE.")

    if position_type not in ("BUY", "SELL"):
        raise ValueError("Position type must be BUY or SELL.")

    if option_type == "CE" and position_type == "BUY":
        return {
            "maximum_profit": float("inf"),
            "maximum_loss": -premium * quantity
        }

    if option_type == "CE" and position_type == "SELL":
        return {
            "maximum_profit": premium * quantity,
            "maximum_loss": float("-inf")
        }

    if option_type == "PE" and position_type == "BUY":
        return {
            "maximum_profit": (strike_price - premium) * quantity,
            "maximum_loss": -premium * quantity
        }

    return {
        "maximum_profit": premium * quantity,
        "maximum_loss": -(strike_price - premium) * quantity
    }
