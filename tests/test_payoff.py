
import pytest

from src.payoff_engine import (
    calculate_intrinsic_value,
    calculate_option_payoff,
    calculate_breakeven,
    calculate_max_profit_loss,
)


def test_long_call():
    result = calculate_option_payoff(
        26200, 26000, 150, "CE", "BUY", 65
    )
    assert result == 3250


def test_long_put():
    result = calculate_option_payoff(
        25800, 26000, 150, "PE", "BUY", 65
    )
    assert result == 3250


def test_short_call():
    result = calculate_option_payoff(
        26200, 26000, 150, "CE", "SELL", 65
    )
    assert result == -3250


def test_short_put():
    result = calculate_option_payoff(
        25800, 26000, 150, "PE", "SELL", 65
    )
    assert result == -3250


def test_call_breakeven():
    assert calculate_breakeven(26000, 150, "CE") == 26150


def test_put_breakeven():
    assert calculate_breakeven(26000, 150, "PE") == 25850


def test_intrinsic_value():
    assert calculate_intrinsic_value(26200, 26000, "CE") == 200
    assert calculate_intrinsic_value(25800, 26000, "PE") == 200


def test_invalid_option_type():
    with pytest.raises(ValueError):
        calculate_intrinsic_value(26000, 26000, "XX")


def test_max_profit_long_call():
    result = calculate_max_profit_loss(150, "CE", "BUY", 65)
    assert result["maximum_profit"] == float("inf")
    assert result["maximum_loss"] == -9750


def test_max_profit_short_put():
    result = calculate_max_profit_loss(150, "PE", "SELL", 65)
    assert result["maximum_profit"] == 9750
    assert result["maximum_loss"] == float("-inf")
def test_max_profit_long_call():
    result = calculate_max_profit_loss(26000, 150, "CE", "BUY", 65)
    assert result["maximum_profit"] == float("inf")
    assert result["maximum_loss"] == -9750


def test_max_profit_short_put():
    result = calculate_max_profit_loss(26000, 150, "PE", "SELL", 65)
    assert result["maximum_profit"] == 9750
    assert result["maximum_loss"] == -1680250