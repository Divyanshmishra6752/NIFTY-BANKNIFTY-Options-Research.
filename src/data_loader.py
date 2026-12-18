
"""
Options Data Loader
NIFTY & BANK NIFTY Options Research
"""

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = [
    "index",
    "timestamp",
    "expiry",
    "strike",
    "option_type",
    "last_price",
    "volume",
    "open_interest",
    "implied_volatility"
]

OPTIONAL_COLUMNS = [
    "bid_price",
    "ask_price"
]


def validate_options_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validate and standardize an options-chain DataFrame.
    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Options data is empty.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    data = df.copy()

    data["index"] = data["index"].astype(str).str.upper().str.strip()
    data["option_type"] = (
        data["option_type"].astype(str).str.upper().str.strip()
    )

    if not data["index"].isin(["NIFTY", "BANKNIFTY"]).all():
        raise ValueError("Index must be NIFTY or BANKNIFTY.")

    if not data["option_type"].isin(["CE", "PE"]).all():
        raise ValueError("Option type must be CE or PE.")

    data["timestamp"] = pd.to_datetime(
        data["timestamp"], errors="coerce"
    )

    data["expiry"] = pd.to_datetime(
        data["expiry"], errors="coerce"
    )

    if data["timestamp"].isna().any():
        raise ValueError("Invalid or missing timestamps found.")

    if data["expiry"].isna().any():
        raise ValueError("Invalid or missing expiry dates found.")

    numeric_columns = [
        "strike",
        "last_price",
        "volume",
        "open_interest",
        "implied_volatility"
    ]

    for column in OPTIONAL_COLUMNS:
        if column in data.columns:
            numeric_columns.append(column)

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

        if data[column].isna().any():
            raise ValueError(
                f"Invalid or missing numeric values in {column}."
            )

    if (data["strike"] <= 0).any():
        raise ValueError("Strike prices must be positive.")

    if (data["last_price"] < 0).any():
        raise ValueError("Option prices cannot be negative.")

    if (data["volume"] < 0).any():
        raise ValueError("Volume cannot be negative.")

    if (data["open_interest"] < 0).any():
        raise ValueError("Open interest cannot be negative.")

    if (data["implied_volatility"] < 0).any():
        raise ValueError("Implied volatility cannot be negative.")

    if "bid_price" in data.columns:
        if (data["bid_price"] < 0).any():
            raise ValueError("Bid prices cannot be negative.")

    if "ask_price" in data.columns:
        if (data["ask_price"] < 0).any():
            raise ValueError("Ask prices cannot be negative.")

    if {"bid_price", "ask_price"}.issubset(data.columns):
        if (data["bid_price"] > data["ask_price"]).any():
            raise ValueError("Bid price cannot exceed ask price.")

    return data.sort_values(
        ["index", "expiry", "strike", "option_type"]
    ).reset_index(drop=True)


def load_options_csv(file_path: str | Path) -> pd.DataFrame:
    """
    Load and validate an options-chain CSV file.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported.")

    try:
        data = pd.read_csv(path)
    except Exception as error:
        raise ValueError(
            f"Could not read CSV file: {error}"
        ) from error

    return validate_options_data(data)


def filter_options_chain(
    df: pd.DataFrame,
    index: str | None = None,
    expiry=None,
    option_type: str | None = None,
    min_strike: float | None = None,
    max_strike: float | None = None
) -> pd.DataFrame:
    """
    Filter a validated options dataset.
    """

    data = validate_options_data(df)

    if index is not None:
        index = index.upper().strip()

        if index not in ["NIFTY", "BANKNIFTY"]:
            raise ValueError("Index must be NIFTY or BANKNIFTY.")

        data = data[data["index"] == index]

    if expiry is not None:
        expiry = pd.to_datetime(expiry, errors="coerce")

        if pd.isna(expiry):
            raise ValueError("Invalid expiry date.")

        data = data[
            data["expiry"].dt.normalize() == expiry.normalize()
        ]

    if option_type is not None:
        option_type = option_type.upper().strip()

        if option_type not in ["CE", "PE"]:
            raise ValueError("Option type must be CE or PE.")

        data = data[data["option_type"] == option_type]

    if min_strike is not None:
        if min_strike <= 0:
            raise ValueError("Minimum strike must be positive.")

        data = data[data["strike"] >= min_strike]

    if max_strike is not None:
        if max_strike <= 0:
            raise ValueError("Maximum strike must be positive.")

        data = data[data["strike"] <= max_strike]

    if (
        min_strike is not None
        and max_strike is not None
        and min_strike > max_strike
    ):
        raise ValueError("Minimum strike cannot exceed maximum strike.")

    return data.reset_index(drop=True)
