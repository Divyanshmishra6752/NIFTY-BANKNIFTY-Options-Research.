
"""
Risk Analysis Engine
NIFTY & BANK NIFTY Options Research
"""

import numpy as np

from src.strategy_builder import (
    OptionLeg,
    calculate_strategy_pnl
)


def calculate_scenario_risk(
    legs: list[OptionLeg],
    spot_price: float,
    price_range: float = 0.10,
    steps: int = 101,
    brokerage_per_order: float = 20.0,
    slippage_points_per_leg: float = 1.0
) -> dict:
    """
    Evaluate strategy P&L across expiry-price scenarios.

    Assumptions:
    - European option expiry payoff.
    - Brokerage charged per leg.
    - Slippage is applied to each leg's quantity.
    - Lot quantities are supplied through OptionLeg.quantity.

    This is scenario analysis, not a margin or probability model.
    """

    if not legs:
        raise ValueError("At least one option leg is required.")

    if not np.isfinite(spot_price) or spot_price <= 0:
        raise ValueError("Spot price must be positive.")

    if not np.isfinite(price_range) or not 0 < price_range <= 1:
        raise ValueError("Price range must be between 0 and 1.")

    if not isinstance(steps, int) or steps < 2:
        raise ValueError("Steps must be an integer of at least 2.")

    if brokerage_per_order < 0 or slippage_points_per_leg < 0:
        raise ValueError("Transaction costs cannot be negative.")

    for leg in legs:
        leg.validate()

    scenario_prices = np.linspace(
        spot_price * (1 - price_range),
        spot_price * (1 + price_range),
        steps
    )

    gross_pnl = np.array([
    calculate_strategy_pnl(price, legs)
    for price in scenario_prices
    ])

    brokerage = brokerage_per_order * len(legs)

    slippage = sum(
        slippage_points_per_leg * leg.quantity
        for leg in legs
    )

    total_cost = brokerage + slippage

    net_pnl = gross_pnl - total_cost

    best_index = int(np.argmax(net_pnl))
    worst_index = int(np.argmin(net_pnl))

    max_profit = float(net_pnl[best_index])
    max_loss = float(net_pnl[worst_index])

    if max_loss < 0:
        risk_reward = (
            max_profit / abs(max_loss)
            if max_profit > 0 else 0.0
        )
    else:
        risk_reward = None

    return {
        "scenario_prices": scenario_prices,
        "gross_pnl": gross_pnl,
        "net_pnl": net_pnl,
        "brokerage": float(brokerage),
        "slippage": float(slippage),
        "total_transaction_cost": float(total_cost),
        "best_scenario_profit": max_profit,
        "best_scenario_price": float(scenario_prices[best_index]),
        "worst_scenario_pnl": max_loss,
        "worst_scenario_price": float(scenario_prices[worst_index]),
        "risk_reward_ratio": risk_reward
    }


def calculate_position_exposure(
    legs: list[OptionLeg]
) -> dict:
    """
    Summarize the number of option legs and total contract quantities.
    """

    if not legs:
        raise ValueError("At least one option leg is required.")

    for leg in legs:
        leg.validate()

    return {
        "number_of_legs": len(legs),
        "total_quantity": sum(leg.quantity for leg in legs),
        "long_legs": sum(
            1 for leg in legs if leg.position_type == "BUY"
        ),
        "short_legs": sum(
            1 for leg in legs if leg.position_type == "SELL"
        )
    }
