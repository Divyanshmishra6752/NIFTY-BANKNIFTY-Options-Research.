
"""
Project configuration
NIFTY & BANK NIFTY Options Research
"""

# Project information
PROJECT_NAME = "NIFTY & BANK NIFTY Options Research"
PROJECT_VERSION = "1.0.0"

# Supported indices
SUPPORTED_INDICES = {
    "NIFTY": {
        "symbol": "NIFTY",
        "exchange": "NSE",
        "description": "NIFTY 50 Index"
    },
    "BANKNIFTY": {
        "symbol": "BANKNIFTY",
        "exchange": "NSE",
        "description": "NIFTY Bank Index"
    }
}

# Option types
OPTION_TYPES = ["CE", "PE"]

# Position types
POSITION_TYPES = ["BUY", "SELL"]

# Pricing model defaults
RISK_FREE_RATE = 0.065
DEFAULT_VOLATILITY = 0.15

# Trading assumptions
BROKERAGE_PER_ORDER = 20.0
SLIPPAGE_POINTS = 1.0

# Initial research settings
DEFAULT_SPOT_PRICE = 26000.0
DEFAULT_STRIKE_PRICE = 26000.0
DEFAULT_PREMIUM = 150.0

# Payoff analysis
PRICE_SCENARIO_RANGE = 0.10
PRICE_SCENARIO_STEPS = 101

# Display settings
CURRENCY = "INR"
CURRENCY_SYMBOL = "₹"
