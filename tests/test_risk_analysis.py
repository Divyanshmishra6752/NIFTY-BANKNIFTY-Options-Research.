
import pytest

from src.strategy_builder import OptionLeg
from src.risk_analysis import (
    calculate_scenario_risk,
    calculate_position_exposure
)


def sample_legs():
    return [
        OptionLeg("CE", "BUY", 26000, 200, 1),
        OptionLeg("CE", "SELL", 26500, 100, 1)
    ]


def test_scenario_risk_returns_prices():
    result = calculate_scenario_risk(
        sample_legs(), 26000
    )

    assert len(result["scenario_prices"]) == 101


def test_transaction_costs():
    result = calculate_scenario_risk(
        sample_legs(),
        26000,
        brokerage_per_order=20,
        slippage_points_per_leg=1
    )

    assert result["brokerage"] == 40
    assert result["slippage"] == 2
    assert result["total_transaction_cost"] == 42


def test_net_pnl_includes_costs():
    result = calculate_scenario_risk(
        sample_legs(), 26000
    )

    assert all(
        result["net_pnl"] <= result["gross_pnl"]
    )


def test_exposure_summary():
    result = calculate_position_exposure(sample_legs())

    assert result["number_of_legs"] == 2
    assert result["total_quantity"] == 2
    assert result["long_legs"] == 1
    assert result["short_legs"] == 1


def test_empty_legs_rejected():
    with pytest.raises(ValueError):
        calculate_scenario_risk([], 26000)


def test_invalid_spot_rejected():
    with pytest.raises(ValueError):
        calculate_scenario_risk(sample_legs(), 0)
