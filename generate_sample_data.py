"""
Generate illustrative NIFTY and BANKNIFTY options-chain data.
Synthetic research data only — NOT live exchange data.
"""

from pathlib import Path
import pandas as pd

from src.options_pricing import black_scholes_price


def generate_options_data():
    timestamp = "2026-12-18 10:00:00"
    expiry = "2026-12-24"
    risk_free_rate = 0.065
    time_to_expiry = 6 / 365

    indices = {
        "NIFTY": {"spot": 26000, "strike_step": 100},
        "BANKNIFTY": {"spot": 60000, "strike_step": 200},
    }

    rows = []

    for index_name, settings in indices.items():
        spot = settings["spot"]
        step = settings["strike_step"]

        for offset in range(-4, 5):
            strike = spot + offset * step
            moneyness = abs(strike - spot) / spot
            volatility = 0.14 + (moneyness * 1.5)

            for option_type in ["CE", "PE"]:
                premium = black_scholes_price(
                    spot=spot,
                    strike=strike,
                    time_to_expiry=time_to_expiry,
                    risk_free_rate=risk_free_rate,
                    volatility=volatility,
                    option_type=option_type,
                )

                premium = round(premium, 2)

                rows.append({
                    "index": index_name,
                    "timestamp": timestamp,
                    "expiry": expiry,
                    "strike": strike,
                    "option_type": option_type,
                    "last_price": premium,
                    "bid_price": round(max(0, premium - 0.5), 2),
                    "ask_price": round(premium + 0.5, 2),
                    "volume": 1000 + abs(offset) * 150,
                    "open_interest": 5000 + abs(offset) * 500,
                    "implied_volatility": round(volatility, 4),
                })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    data = generate_options_data()

    output_directory = Path("data/sample")
    output_directory.mkdir(parents=True, exist_ok=True)

    output_file = output_directory / "options_chain.csv"
    data.to_csv(output_file, index=False)

    print("Sample options dataset generated successfully!")
    print(f"File: {output_file}")
    print(f"Total records: {len(data)}")
    print(data.head(5).to_string(index=False))
