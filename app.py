
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Options Research Terminal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# 2. TERMINAL THEME
# ==================================================

st.markdown("""
<style>
    .stApp {
        background-color: #d6d2c4;
        color: #171717;
    }

    [data-testid="stSidebar"] {
        background-color: #c5c0ae;
    }

    h1, h2, h3, p, label {
        color: #171717 !important;
    }

    [data-testid="stMetric"] {
        background-color: #e8e4d8;
        border: 1px solid #aaa493;
        padding: 15px;
        border-radius: 5px;
    }

    [data-testid="stMetricValue"] {
        color: #171717;
    }

    div[data-baseweb="select"] {
        background-color: #e8e4d8;
    }

    .terminal-header {
        background-color: #292b28;
        padding: 18px;
        border-radius: 6px;
        margin-bottom: 20px;
    }

    .terminal-header h1 {
        color: #e8e4d8 !important;
        margin-bottom: 4px;
    }

    .terminal-header p {
        color: #b9b6a9 !important;
        margin-bottom: 0;
    }

    .notice {
        background-color: #e8e4d8;
        border-left: 4px solid #a47736;
        padding: 12px;
        margin-bottom: 15px;
        color: #292b28;
    }
</style>
""", unsafe_allow_html=True)

# Chart colours

CHART_BG = "#e8e4d8"
GRID = "#c9c4b5"
CALL_COLOR = "#a47736"
PUT_COLOR = "#596b55"
TEXT_COLOR = "#292b28"

# ==================================================
# 3. DATA LOADING
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent

DATA_PATH = (
    PROJECT_DIR
    / "data"
    / "sample"
    / "options_chain.csv"
)

@st.cache_data
def load_data(file_path, modified_time):

    from src.data_loader import load_options_csv

    return load_options_csv(Path(file_path))

try:

    if not DATA_PATH.exists():

        st.error("Options dataset not found.")

        st.info(
            "Run this command in your terminal: "
            "python generate_sample_data.py"
        )

        st.stop()

    df = load_data(
        str(DATA_PATH),
        DATA_PATH.stat().st_mtime
    )

except Exception as error:

    st.error(f"Unable to load options data: {error}")

    st.stop()

# Validate required columns

required_columns = [
    "index",
    "expiry",
    "strike",
    "option_type",
    "last_price",
    "volume",
    "open_interest",
    "implied_volatility"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:

    st.error(
        f"Missing columns: {missing_columns}"
    )

    st.stop()

# Clean dataset

df = df.copy()

df["index"] = df["index"].astype(str).str.upper()

df["expiry"] = df["expiry"].astype(str)

df["option_type"] = (
    df["option_type"].astype(str).str.upper()
)

numeric_columns = [
    "strike",
    "last_price",
    "volume",
    "open_interest",
    "implied_volatility"
]

for column in numeric_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

df = df.dropna(
    subset=required_columns
)

df = df[
    df["option_type"].isin(["CE", "PE"])
]

if df.empty:

    st.error("No valid options records found.")

    st.stop()

# ==================================================
# 4. HEADER
# ==================================================

st.markdown("""
<div class="terminal-header">

    <h1>OPTIONS RESEARCH TERMINAL</h1>

    <p>
        NIFTY | BANKNIFTY —
        Derivatives Research & Analytics
    </p>

</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="notice">

    <b>RESEARCH MODE:</b>

    Synthetic sample data.

    Prices, volume and open interest are illustrative
    and are NOT live NSE market data.

</div>
""", unsafe_allow_html=True)

# ==================================================
# 5. SIDEBAR CONTROLS
# ==================================================

st.sidebar.title("TERMINAL CONTROLS")

available_indices = sorted(
    df["index"].unique().tolist()
)

default_index = (
    "NIFTY"
    if "NIFTY" in available_indices
    else available_indices[0]
)

selected_index = st.sidebar.selectbox(
    "Select underlying",
    available_indices,
    index=available_indices.index(default_index)
)

index_data = df[
    df["index"] == selected_index
].copy()

available_expiries = sorted(
    index_data["expiry"].unique().tolist()
)

selected_expiry = st.sidebar.selectbox(
    "Expiry date",
    available_expiries
)

# ==================================================
# 6. FILTER OPTIONS DATA
# ==================================================

chain = index_data[
    index_data["expiry"] == selected_expiry
].copy()

calls = chain[
    chain["option_type"] == "CE"
].copy().sort_values("strike")

puts = chain[
    chain["option_type"] == "PE"
].copy().sort_values("strike")

if calls.empty or puts.empty:

    st.warning(
        "Both Call and Put data are required."
    )

    st.stop()

# ==================================================
# 7. MARKET CALCULATIONS
# ==================================================

call_oi = calls["open_interest"].sum()

put_oi = puts["open_interest"].sum()

call_volume = calls["volume"].sum()

put_volume = puts["volume"].sum()

# Open Interest PCR

pcr = (
    put_oi / call_oi
    if call_oi != 0
    else 0
)

# Volume PCR

volume_pcr = (
    put_volume / call_volume
    if call_volume != 0
    else 0
)

# Median strike reference

median_strike = float(
    chain["strike"].median()
)

# ==================================================
# 8. MARKET OVERVIEW
# ==================================================

st.subheader(
    f"{selected_index} MARKET OVERVIEW"
)

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Call OI",
    f"{call_oi:,.0f}"
)

col2.metric(
    "Total Put OI",
    f"{put_oi:,.0f}"
)

col3.metric(
    "OI Put-Call Ratio",
    f"{pcr:.3f}"
)

col4.metric(
    "Total Contracts",
    f"{len(chain):,}"
)

col5.metric(
    "Median Strike",
    f"{median_strike:,.0f}"
)

st.caption(
    f"Expiry: {selected_expiry} | "
    f"Call Volume: {call_volume:,.0f} | "
    f"Put Volume: {put_volume:,.0f} | "
    f"Volume PCR: {volume_pcr:.3f}"
)

st.divider()

# ==================================================
# 9. OPTIONS CHAIN
# ==================================================

st.subheader("OPTIONS CHAIN")

left, right = st.columns(2)

display_columns = [
    "strike",
    "last_price",
    "volume",
    "open_interest",
    "implied_volatility"
]

with left:

    st.markdown("### CALL OPTIONS (CE)")

    st.dataframe(
        calls[display_columns],
        width="stretch",
        hide_index=True,
        column_config={

            "last_price": st.column_config.NumberColumn(
                "Last Price",
                format="%.2f"
            ),

            "implied_volatility": st.column_config.NumberColumn(
                "IV (decimal)",
                format="%.4f"
            )
        }
    )

with right:

    st.markdown("### PUT OPTIONS (PE)")

    st.dataframe(
        puts[display_columns],
        width="stretch",
        hide_index=True,
        column_config={

            "last_price": st.column_config.NumberColumn(
                "Last Price",
                format="%.2f"
            ),

            "implied_volatility": st.column_config.NumberColumn(
                "IV (decimal)",
                format="%.4f"
            )
        }
    )

st.divider()

# ==================================================
# 10. OPEN INTEREST ANALYSIS
# ==================================================

st.subheader("OPEN INTEREST ANALYSIS")

st.caption(
    "Identify strikes with the largest outstanding "
    "Call and Put contract concentrations."
)

oi_by_strike = chain.pivot_table(
    index="strike",
    columns="option_type",
    values="open_interest",
    aggfunc="sum",
    fill_value=0
).sort_index()

oi_fig = go.Figure()

if "CE" in oi_by_strike.columns:

    oi_fig.add_bar(
        x=oi_by_strike.index,
        y=oi_by_strike["CE"],
        name="Call OI",
        marker_color=CALL_COLOR
    )

if "PE" in oi_by_strike.columns:

    oi_fig.add_bar(
        x=oi_by_strike.index,
        y=oi_by_strike["PE"],
        name="Put OI",
        marker_color=PUT_COLOR
    )

oi_fig.update_layout(

    barmode="group",

    title="Call and Put Open Interest by Strike",

    xaxis_title="Strike Price",

    yaxis_title="Open Interest",

    paper_bgcolor=CHART_BG,

    plot_bgcolor=CHART_BG,

    font_color=TEXT_COLOR,

    xaxis=dict(
        type="category",
        gridcolor=GRID
    ),

    yaxis=dict(
        gridcolor=GRID
    ),

    height=420,

    margin=dict(
        l=20,
        r=20,
        t=55,
        b=20
    )

)

st.plotly_chart(
    oi_fig,
    width="stretch"
)

# Highest OI concentrations

top_call = calls.nlargest(
    3,
    "open_interest"
)[
    ["strike", "open_interest"]
]

top_put = puts.nlargest(
    3,
    "open_interest"
)[
    ["strike", "open_interest"]
]

oi_left, oi_right = st.columns(2)

with oi_left:

    st.markdown("**Largest Call OI Concentrations**")

    st.dataframe(
        top_call,
        width="stretch",
        hide_index=True
    )

with oi_right:

    st.markdown("**Largest Put OI Concentrations**")

    st.dataframe(
        top_put,
        width="stretch",
        hide_index=True
    )

st.caption(
    "OI concentrations indicate positioning, "
    "not confirmed support or resistance."
)

st.divider()

# ==================================================
# 11. VOLUME ANALYSIS
# ==================================================

st.subheader("CALL VS PUT VOLUME")

volume_by_strike = chain.pivot_table(
    index="strike",
    columns="option_type",
    values="volume",
    aggfunc="sum",
    fill_value=0
).sort_index()

volume_fig = go.Figure()

if "CE" in volume_by_strike.columns:

    volume_fig.add_bar(
        x=volume_by_strike.index,
        y=volume_by_strike["CE"],
        name="Call Volume",
        marker_color=CALL_COLOR
    )

if "PE" in volume_by_strike.columns:

    volume_fig.add_bar(
        x=volume_by_strike.index,
        y=volume_by_strike["PE"],
        name="Put Volume",
        marker_color=PUT_COLOR
    )

volume_fig.update_layout(

    barmode="group",

    title="Traded Volume by Strike",

    xaxis_title="Strike Price",

    yaxis_title="Volume",

    paper_bgcolor=CHART_BG,

    plot_bgcolor=CHART_BG,

    font_color=TEXT_COLOR,

    xaxis=dict(
        type="category",
        gridcolor=GRID
    ),

    yaxis=dict(
        gridcolor=GRID
    ),

    height=400

)

st.plotly_chart(
    volume_fig,
    width="stretch"
)

st.divider()

# ==================================================
# 12. PCR ANALYSIS
# ==================================================

st.subheader("PUT-CALL RATIO ANALYSIS")

pcr_by_strike = oi_by_strike.copy()

# Avoid division by zero

pcr_by_strike["PCR"] = pcr_by_strike.apply(

    lambda row: (
        row["PE"] / row["CE"]
        if row["CE"] != 0
        else float("nan")
    ),

    axis=1

)

pcr_fig = go.Figure()

pcr_fig.add_bar(

    x=pcr_by_strike.index,

    y=pcr_by_strike["PCR"],

    name="Strike-wise PCR",

    marker_color=PUT_COLOR

)

pcr_fig.add_hline(

    y=1.0,

    line_dash="dash",

    line_color=CALL_COLOR,

    annotation_text="PCR = 1.0"

)

pcr_fig.update_layout(

    title="Strike-wise Put OI / Call OI",

    xaxis_title="Strike Price",

    yaxis_title="OI PCR",

    paper_bgcolor=CHART_BG,

    plot_bgcolor=CHART_BG,

    font_color=TEXT_COLOR,

    xaxis=dict(
        type="category",
        gridcolor=GRID
    ),

    yaxis=dict(
        gridcolor=GRID
    ),

    height=370

)

st.plotly_chart(
    pcr_fig,
    width="stretch"
)

st.caption(
    f"Aggregate OI PCR = {pcr:.3f}. "
    "PCR is a positioning statistic and should not "
    "be used as a standalone trading signal."
)

st.divider()

# ==================================================
# 13. IMPLIED VOLATILITY SKEW
# CORRECTED VERSION
# ==================================================

st.subheader("IMPLIED VOLATILITY SKEW")

# Prepare Call IV data

call_iv = calls[
    ["strike", "implied_volatility"]
].copy()

# Prepare Put IV data

put_iv = puts[
    ["strike", "implied_volatility"]
].copy()

# Convert columns to numeric

call_iv["strike"] = pd.to_numeric(
    call_iv["strike"],
    errors="coerce"
)

put_iv["strike"] = pd.to_numeric(
    put_iv["strike"],
    errors="coerce"
)

call_iv["implied_volatility"] = pd.to_numeric(
    call_iv["implied_volatility"],
    errors="coerce"
)

put_iv["implied_volatility"] = pd.to_numeric(
    put_iv["implied_volatility"],
    errors="coerce"
)

# Merge Call and Put IV by strike

iv_data = pd.merge(

    call_iv,

    put_iv,

    on="strike",

    how="outer",

    suffixes=("_call", "_put")

).sort_values("strike")

# Convert decimal IV into percentage

iv_data["call_iv_pct"] = (
    iv_data["implied_volatility_call"] * 100
)

iv_data["put_iv_pct"] = (
    iv_data["implied_volatility_put"] * 100
)

iv_data = iv_data.dropna(
    subset=["strike"]
)

# Create IV chart

iv_fig = go.Figure()

# Call IV curve

iv_fig.add_trace(

    go.Scatter(

        x=iv_data["strike"],

        y=iv_data["call_iv_pct"],

        mode="lines+markers",

        name="Call IV",

        connectgaps=False,

        line=dict(
            color=CALL_COLOR,
            width=3
        ),

        marker=dict(
            size=8
        )

    )

)

# Put IV curve

iv_fig.add_trace(

    go.Scatter(

        x=iv_data["strike"],

        y=iv_data["put_iv_pct"],

        mode="lines+markers",

        name="Put IV",

        connectgaps=False,

        line=dict(
            color=PUT_COLOR,
            width=3
        ),

        marker=dict(
            size=8
        )

    )

)

# Median strike reference

iv_fig.add_vline(

    x=median_strike,

    line_dash="dash",

    line_color="#55534b",

    annotation_text="Median Strike"

)

# Chart layout

iv_fig.update_layout(

    title="Implied Volatility Across Strikes",

    xaxis_title="Strike Price",

    yaxis_title="Implied Volatility (%)",

    paper_bgcolor=CHART_BG,

    plot_bgcolor=CHART_BG,

    font_color=TEXT_COLOR,

    xaxis=dict(
        type="linear",
        gridcolor=GRID
    ),

    yaxis=dict(
        gridcolor=GRID,
        ticksuffix="%"
    ),

    height=420,

    hovermode="x unified",

    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    )

)

st.plotly_chart(
    iv_fig,
    width="stretch"
)

st.caption(
    "Call and Put implied volatility compared across "
    "strike prices. Values are synthetic sample data."
)

st.divider()

# ==================================================
# 14. DATA INFORMATION
# ==================================================

st.subheader("DATA INFORMATION")

info1, info2, info3, info4 = st.columns(4)

info1.metric(
    "Underlying",
    selected_index
)

info2.metric(
    "Expiry",
    selected_expiry
)

info3.metric(
    "Available Strikes",
    f"{chain['strike'].nunique():,}"
)

info4.metric(
    "Option Records",
    f"{len(chain):,}"
)

if "timestamp" in chain.columns:

    timestamps = (
        chain["timestamp"]
        .dropna()
        .astype(str)
        .unique()
    )

    if len(timestamps):

        st.caption(
            "Dataset Timestamp: "
            + ", ".join(timestamps)
        )

st.caption(
    "OPTIONS RESEARCH TERMINAL | "
    "Educational and analytical use only. "
    "Synthetic data must not be treated as live "
    "or executable market quotes."
)