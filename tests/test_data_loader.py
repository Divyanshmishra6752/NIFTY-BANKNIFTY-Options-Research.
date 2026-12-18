
import pandas as pd
import pytest

from src.data_loader import (
    validate_options_data,
    filter_options_chain
)


def create_sample_data():
    """Create sample options-chain data for testing."""

    return pd.DataFrame({
        "index": ["NIFTY", "NIFTY", "BANKNIFTY", "BANKNIFTY"],
        "timestamp": [
            "2026-12-18 10:00:00",
            "2026-12-18 10:00:00",
            "2026-12-18 10:00:00",
            "2026-12-18 10:00:00"
        ],
        "expiry": [
            "2026-12-24",
            "2026-12-24",
            "2026-12-31",
            "2026-12-31"
        ],
        "strike": [26000, 26100, 60000, 60100],
        "option_type": ["CE", "PE", "CE", "PE"],
        "last_price": [200, 180, 350, 320],
        "volume": [1000, 1200, 800, 900],
        "open_interest": [5000, 6000, 4000, 4500],
        "implied_volatility": [0.15, 0.16, 0.18, 0.19]
    })


def test_valid_data():
    result = validate_options_data(create_sample_data())

    assert len(result) == 4
    assert "timestamp" in result.columns


def test_invalid_index():
    data = create_sample_data()
    data.loc[0, "index"] = "SENSEX"

    with pytest.raises(ValueError):
        validate_options_data(data)


def test_invalid_option_type():
    data = create_sample_data()
    data.loc[0, "option_type"] = "XX"

    with pytest.raises(ValueError):
        validate_options_data(data)


def test_negative_price():
    data = create_sample_data()
    data.loc[0, "last_price"] = -100

    with pytest.raises(ValueError):
        validate_options_data(data)


def test_missing_column():
    data = create_sample_data().drop(columns=["strike"])

    with pytest.raises(ValueError):
        validate_options_data(data)


def test_filter_by_index():
    result = filter_options_chain(
        create_sample_data(), index="NIFTY"
    )

    assert len(result) == 2
    assert (result["index"] == "NIFTY").all()


def test_filter_by_option_type():
    result = filter_options_chain(
        create_sample_data(), option_type="CE"
    )

    assert len(result) == 2
    assert (result["option_type"] == "CE").all()


def test_filter_by_strike():
    result = filter_options_chain(
        create_sample_data(),
        min_strike=26000,
        max_strike=26000
    )

    assert len(result) == 1
    assert result.iloc[0]["strike"] == 26000


def test_filter_by_expiry():
    result = filter_options_chain(
        create_sample_data(), expiry="2026-12-24"
    )

    assert len(result) == 2


def test_invalid_strike_range():
    with pytest.raises(ValueError):
        filter_options_chain(
            create_sample_data(),
            min_strike=27000,
            max_strike=26000
        )
