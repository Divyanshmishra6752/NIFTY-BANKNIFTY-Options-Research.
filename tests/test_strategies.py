
import pytest

from src.strategy_builder import (
    OptionLeg,
    calculate_leg_pnl,
    calculate_net_premium,
    calculate_strategy_pnl,
    build_strategy_payoff,
    analyze_strategy,
    bull_call_spread,
    bear_put_spread,
    long_straddle,
    long_strangle,
)


def test_long_call_leg():
    leg = OptionLeg("CE", "BUY", 26000, 150, 65)
    assert calculate_leg_pnl(26200, leg) == 3250


def test_short_call_leg():
    leg = OptionLeg("CE", "SELL", 26000, 150, 65)
    assert calculate_leg_pnl(26200, leg) == -3250


def test_net_premium():
    legs = bull_call_spread(26000, 26500, 300, 100, 65)
    assert calculate_net_premium(legs) == 13000


def test_bull_call_spread():
    legs = bull_call_spread(26000, 26500, 300, 100, 65)

    assert calculate_strategy_pnl(26000, legs) == -13000
    assert calculate_strategy_pnl(26500, legs) == 19500
    assert calculate_strategy_pnl(27000, legs) == 19500


def test_bear_put_spread():
    legs = bear_put_spread(25500, 26000, 100, 300, 65)

    assert calculate_strategy_pnl(26000, legs) == -13000
    assert calculate_strategy_pnl(25500, legs) == 19500
    assert calculate_strategy_pnl(25000, legs) == 19500


def test_long_straddle():
    legs = long_straddle(26000, 200, 180, 65)

    assert calculate_net_premium(legs) == 24700
    assert calculate_strategy_pnl(26000, legs) == -24700


def test_long_strangle():
    legs = long_strangle(25500, 26500, 100, 100, 65)

    assert calculate_net_premium(legs) == 13000
    assert calculate_strategy_pnl(26000, legs) == -13000


def test_payoff_table():
    legs = bull_call_spread(26000, 26500, 300, 100, 65)

    table = build_strategy_payoff(
        legs, 24000, 28000, 101
    )

    assert len(table) == 101
    assert "Underlying_Price" in table.columns
    assert "Profit_Loss" in table.columns


def test_strategy_analysis():
    legs = bull_call_spread(26000, 26500, 300, 100, 65)

    result = analyze_strategy(
        legs, 24000, 28000, 401
    )

    assert result["net_premium_debit"] == 13000
    assert result["breakeven_points"] == [26200.0]
    assert result["best_pnl_in_range"] == 19500
    assert result["worst_pnl_in_range"] == -13000


def test_invalid_strike_order():
    with pytest.raises(ValueError):
        bull_call_spread(26500, 26000, 300, 100)


def test_invalid_option_leg():
    with pytest.raises(ValueError):
        OptionLeg("XX", "BUY", 26000, 150).validate()


def test_empty_strategy():
    with pytest.raises(ValueError):
        calculate_strategy_pnl(26000, [])
