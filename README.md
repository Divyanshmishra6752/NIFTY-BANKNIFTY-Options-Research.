# NIFTY & BANKNIFTY Options Research Platform

A quantitative derivatives research platform built to analyse Indian index options, evaluate multi-leg options strategies, study volatility, and understand options risk using financial models.

## Overview

The **NIFTY & BANKNIFTY Options Research Platform** is a Python-based research dashboard designed to explore options pricing, Greeks, implied volatility, strategy payoffs, and scenario-based risk analysis.

The project combines financial mathematics with practical derivatives research to provide an interactive environment for analysing options market behaviour.

## Key Features

### 1. Options Pricing
- Black-Scholes options pricing model.
- Call and Put option valuation.
- Intrinsic value and time value analysis.
- Theoretical option price calculations.

### 2. Options Greeks
- Delta
- Gamma
- Theta
- Vega
- Rho

Understand how changes in underlying price, volatility, time, and interest rates affect option premiums.

### 3. Implied Volatility Analysis
- Implied volatility calculations.
- Volatility analysis across option contracts.
- Comparison of theoretical and market-based option values.

### 4. Options Strategy Builder
- Multi-leg options strategy modelling.
- Bull Call Spread.
- Bear Put Spread.
- Straddle and Strangle.
- Payoff and breakeven analysis.
- Maximum profit and maximum loss calculations.

### 5. Risk Analysis
- Scenario-based risk assessment.
- Payoff distribution analysis.
- Profit and loss calculations.
- Risk-reward evaluation.
- Breakeven identification.

### 6. Options Chain Analytics
- Options chain data analysis.
- Strike-wise Call and Put analysis.
- Open interest and volume exploration where data is available.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Core programming |
| Streamlit | Interactive dashboard |
| Pandas | Data analysis |
| NumPy | Numerical calculations |
| SciPy | Scientific computing |
| Plotly | Interactive visualisations |
| OpenPyXL | Excel data handling |
| Pytest | Unit testing |

## Project Structure

```text
NIFTY-BANKNIFTY-Options-Research/
│
├── app.py
├── config.py
├── generate_sample_data.py
├── requirements.txt
├── README.md
│
├── data/
│   └── sample/
│       └── options_chain.csv
│
├── src/
│   ├── data_loader.py
│   ├── greeks.py
│   ├── options_pricing.py
│   ├── payoff_engine.py
│   ├── risk_analysis.py
│   ├── strategy_builder.py
│   └── volatility.py
│
└── tests/
    ├── test_data_loader.py
    ├── test_greeks.py
    ├── test_payoff.py
    ├── test_risk_analysis.py
    ├── test_strategies.py
    └── test_volatility.py
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Divyanshmishra6752/NIFTY-BANKNIFTY-Options-Research..git
```

### 2. Navigate to the Project

```bash
cd NIFTY-BANKNIFTY-Options-Research.
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Dashboard

```bash
streamlit run app.py
```

## Testing

The project includes automated unit tests for core financial calculations and analytical modules.

Run the test suite:

```bash
pytest -v
```

## Research Methodology

The platform uses established financial modelling concepts, including:

- Black-Scholes option pricing.
- Option sensitivity analysis through Greeks.
- Implied volatility analysis.
- Multi-leg payoff modelling.
- Scenario-based profit and loss evaluation.

The objective is to understand how option prices and strategy outcomes respond to changing market conditions.

## Data Disclaimer

The repository includes sample options-chain data for research and demonstration purposes.

Unless explicitly connected to and verified against a live market-data provider, the displayed data should not be considered real-time market data or used for actual trading decisions.

Theoretical pricing models are subject to assumptions and may differ from actual market prices.

## Future Enhancements

- Dhan API integration for live market data.
- Real-time NIFTY and BANKNIFTY options-chain monitoring.
- Advanced volatility surface analysis.
- Historical options strategy backtesting.
- Portfolio-level Greeks and risk monitoring.
- Advanced market scenario simulations.

## Author

**Divyansh Mishra**

B.Tech Mechanical Engineering | Punjab Engineering College

Areas of Interest:
- Financial Markets
- Derivatives and Options Research
- Quantitative Analysis
- Risk Management
- Portfolio Analysis

---

*Developed as an independent financial-market research project.*
