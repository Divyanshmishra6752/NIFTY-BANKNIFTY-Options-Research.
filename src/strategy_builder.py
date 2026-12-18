
"""
Multi-Leg Options Strategy Engine
NIFTY & BANK NIFTY Options Research

Supports:
- Bull Call Spread
- Bear Put Spread
- Long Straddle
- Long Strangle
"""

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd


OptionType = Literal["CE", "PE"]
PositionType = Literal["BUY", "SELL"]


@dataclass
class OptionLeg:
    option_type: OptionType
    position_type: PositionType
    strike_price: float
    premium: float
    quantity: int = 1

    def validate(self):
        if self.option_type not in ("CE", "PE"):
            raise ValueError("Option type must be CE or PE.")

        if self.position_type not in ("BUY", "SELL"):
            raise ValueError("Position must be BUY or SELL.")

        if self.strike_price <= 0:
            raise ValueError("Strike price must be positive.")

        if self.premium < 0:
            raise ValueError("Premium cannot be negative.")

        if (
            not isinstance(self.quantity, int)
            or isinstance(self.quantity, bool)
            or self.quantity <= 0
        ):
            raise ValueError("Quantity must be a positive integer.")


def calculate_leg_pnl(spot_price: float, leg: OptionLeg) -> float:
    """Calculate one option leg's expiry P&L."""

    leg.validate()

    if spot_price < 0:
        raise ValueError("Spot price cannot be negative.")

    if leg.option_type == "CE":
        intrinsic_value = max(spot_price - leg.strike_price, 0)

    else:
        intrinsic_value = max(leg.strike_price - spot_price, 0)

    if leg.position_type == "BUY":
        return (intrinsic_value - leg.premium) * leg.quantity

    return (leg.premium - intrinsic_value) * leg.quantity


def calculate_net_premium(legs: list[OptionLeg]) -> float:
    """
    Positive result = net debit.
    Negative result = net credit.
    """

    if not legs:
        raise ValueError("At least one option leg is required.")

    net_premium = 0.0

    for leg in legs:
        leg.validate()

        if leg.position_type == "BUY":
            net_premium += leg.premium * leg.quantity
        else:
            net_premium -= leg.premium * leg.quantity

    return net_premium


def calculate_strategy_pnl(
    spot_price: float,
    legs: list[OptionLeg]
) -> float:
    """Calculate combined expiry P&L across all option legs."""

    if not legs:
        raise ValueError("At least one option leg is required.")

    return sum(
        calculate_leg_pnl(spot_price, leg)
        for leg in legs
    )


def find_breakeven_points(
    payoff_table: pd.DataFrame
) -> list[float]:
    """Estimate breakeven prices using linear interpolation."""

    prices = payoff_table["Underlying_Price"].to_numpy()
    pnl = payoff_table["Profit_Loss"].to_numpy()

    breakevens = []

    for i in range(len(pnl) - 1):
        if np.isclose(pnl[i], 0, atol=1e-10):
            breakevens.append(float(prices[i]))

        elif pnl[i] * pnl[i + 1] < 0:
            x1, x2 = prices[i], prices[i + 1]
            y1, y2 = pnl[i], pnl[i + 1]

            breakeven = x1 - y1 * (x2 - x1) / (y2 - y1)
            breakevens.append(float(breakeven))

    if np.isclose(pnl[-1], 0, atol=1e-10):
        breakevens.append(float(prices[-1]))

    return sorted(set(round(x, 8) for x in breakevens))


def build_strategy_payoff(
    legs: list[OptionLeg],
    price_min: float,
    price_max: float,
    steps: int = 201
) -> pd.DataFrame:
    """Generate a combined expiry payoff table."""

    if not legs:
        raise ValueError("At least one option leg is required.")

    for leg in legs:
        leg.validate()

    if price_min < 0 or price_max <= price_min:
        raise ValueError("Invalid underlying price range.")

    if (
        not isinstance(steps, int)
        or isinstance(steps, bool)
        or steps < 2
    ):
        raise ValueError("Steps must be an integer of at least 2.")

    prices = np.linspace(price_min, price_max, steps)

    pnl_values = [
        calculate_strategy_pnl(float(price), legs)
        for price in prices
    ]

    return pd.DataFrame({
        "Underlying_Price": prices,
        "Profit_Loss": pnl_values
    })


def analyze_strategy(
    legs: list[OptionLeg],
    price_min: float,
    price_max: float,
    steps: int = 201
) -> dict:
    """
    Return payoff table and scenario-based risk statistics.

    Maximum profit/loss are calculated only inside the
    supplied price range. They are NOT necessarily the
    theoretical maximum profit/loss of the strategy.
    """

    payoff_table = build_strategy_payoff(
        legs, price_min, price_max, steps
    )

    pnl = payoff_table["Profit_Loss"]

    return {
        "payoff_table": payoff_table,
        "net_premium_debit": calculate_net_premium(legs),
        "breakeven_points": find_breakeven_points(payoff_table),
        "best_pnl_in_range": float(pnl.max()),
        "worst_pnl_in_range": float(pnl.min()),
        "best_price_in_range": float(
            payoff_table.loc[pnl.idxmax(), "Underlying_Price"]
        ),
        "worst_price_in_range": float(
            payoff_table.loc[pnl.idxmin(), "Underlying_Price"]
        )
    }


def bull_call_spread(
    lower_strike: float,
    upper_strike: float,
    lower_call_premium: float,
    upper_call_premium: float,
    quantity: int = 1
) -> list[OptionLeg]:
    """Buy lower-strike call and sell higher-strike call."""

    if lower_strike >= upper_strike:
        raise ValueError("Lower strike must be below upper strike.")

    return [
        OptionLeg("CE", "BUY", lower_strike, lower_call_premium, quantity),
        OptionLeg("CE", "SELL", upper_strike, upper_call_premium, quantity)
    ]


def bear_put_spread(
    lower_strike: float,
    upper_strike: float,
    lower_put_premium: float,
    upper_put_premium: float,
    quantity: int = 1
) -> list[OptionLeg]:
    """Buy higher-strike put and sell lower-strike put."""

    if lower_strike >= upper_strike:
        raise ValueError("Lower strike must be below upper strike.")

    return [
        OptionLeg("PE", "SELL", lower_strike, lower_put_premium, quantity),
        OptionLeg("PE", "BUY", upper_strike, upper_put_premium, quantity)
    ]


def long_straddle(
    strike_price: float,
    call_premium: float,
    put_premium: float,
    quantity: int = 1
) -> list[OptionLeg]:
    """Buy call and put at the same strike."""

    return [
        OptionLeg("CE", "BUY", strike_price, call_premium, quantity),
        OptionLeg("PE", "BUY", strike_price, put_premium, quantity)
    ]


def long_strangle(
    lower_strike: float,
    upper_strike: float,
    lower_put_premium: float,
    upper_call_premium: float,
    quantity: int = 1
) -> list[OptionLeg]:
    """Buy OTM put and OTM call."""

    if lower_strike >= upper_strike:
        raise ValueError("Put strike must be below call strike.")

    return [
        OptionLeg("PE", "BUY", lower_strike, lower_put_premium, quantity),
        OptionLeg("CE", "BUY", upper_strike, upper_call_premium, quantity)
    ]
