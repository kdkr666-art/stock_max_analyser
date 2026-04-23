import streamlit as st
import pandas as pd

from utils.fetch_data import get_stock_data, BHARAT_AVAILABLE
from utils.analyser import analyze_stock
from utils.indicators import add_indicators
from utils.signals import generate_signal
from components.chart import show_chart
from components.stock_card import show_summary_cards
from components.navbar import show_navbar, show_search

st.set_page_config(page_title="StockMax — Stocks", layout="wide")

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600&display=swap');
html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }
.stApp { background-color: #f9f7f4; color: #1c1c2e; }
p, span, label, div, h1, h2, h3, h4, h5, h6 { color: #1c1c2e; }
.stMetric { background: #ffffff; border: 1px solid #d4cfc8; border-radius: 12px; padding: 16px !important; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
[data-testid="stMetricLabel"] { color: #6b7280 !important; font-size: 13px !important; }
[data-testid="stMetricValue"] { color: #1c1c2e !important; font-size: 22px !important; font-weight: 600 !important; }
[data-testid="stMetricDelta"] > div { font-size: 13px !important; }
div[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }
.stTextInput > div > div > input { background-color: #ffffff !important; color: #1c1c2e !important; border: 1px solid #d4cfc8 !important; }
.stSelectbox > div > div { background-color: #ffffff !important; color: #1c1c2e !important; }
.stButton > button { background-color: #ffffff; color: #007a5e; border: 1px solid #007a5e; font-weight: 600; border-radius: 8px; transition: all 0.2s ease; }
.stButton > button:hover { background-color: #007a5e; color: #ffffff; }
hr { border-color: #d4cfc8 !important; }
.signal-buy { background: linear-gradient(135deg,#00b37e18,#00b37e30); border: 2px solid #007a5e; color: #007a5e; padding: 12px 24px; border-radius: 10px; font-weight: 700; font-size: 18px; display: inline-block; }
.signal-sell { background: linear-gradient(135deg,#e5303018,#e5303030); border: 2px solid #c0392b; color: #c0392b; padding: 12px 24px; border-radius: 10px; font-weight: 700; font-size: 18px; display: inline-block; }
.signal-hold { background: linear-gradient(135deg,#f39c1218,#f39c1230); border: 2px solid #d68910; color: #d68910; padding: 12px 24px; border-radius: 10px; font-weight: 700; font-size: 18px; display: inline-block; }
.source-badge { font-size: 12px; padding: 4px 10px; border-radius: 20px; font-weight: 500; display: inline-block; margin-left: 8px; }
.source-yfinance { background: #eef2ff; border: 1px solid #6366f1; color: #4f46e5; }
.source-bharat { background: #ecfdf5; border: 1px solid #007a5e; color: #007a5e; }
</style>
""", unsafe_allow_html=True)

show_navbar()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("### 📈 StockMax — Indian Stock Analyser")
st.caption("Real-time data · NSE/BSE · Last 6 months · Daily OHLCV")

st.divider()

# ── Search ────────────────────────────────────────────────────────────────────
selected_symbol = show_search("Search: RELIANCE, TCS, HDFCBANK, GOLDBEES, Nifty...")

st.divider()

if not selected_symbol:
    st.info("👆 Search for any Indian stock, ETF, or index above to begin.")

    st.markdown("#### 🔥 Popular Stocks")
    cols = st.columns(5)
    popular = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "SBIN.NS"]
    for i, sym in enumerate(popular):
        with cols[i]:
            if st.button(sym.replace(".NS", ""), use_container_width=True):
                selected_symbol = sym
                st.rerun()

if selected_symbol:

    # ── Fetch data ───────────────────────────────────────────────────────
    with st.spinner(f"Fetching 6-month data for **{selected_symbol}**..."):
        raw_data = get_stock_data(selected_symbol)

    if raw_data is None or raw_data.empty:
        st.error(
            f"❌ Could not fetch data for `{selected_symbol}`.\n\n"
            "**Tips:**\n"
            "- NSE stocks: add `.NS` (e.g. `RELIANCE.NS`)\n"
            "- BSE stocks: add `.BO` (e.g. `RELIANCE.BO`)\n"
            "- ETFs: try `NIFTYBEES.NS`, `GOLDBEES.NS`"
        )
        st.stop()

    # ── Add indicators ───────────────────────────────────────────────────
    data_with_indicators = add_indicators(raw_data)

    # ── Analysis ─────────────────────────────────────────────────────────
    summary, daily_table = analyze_stock(raw_data)

    signal = generate_signal(raw_data)

    st.success(f"✅ Loaded {len(raw_data)} trading days for **{selected_symbol}**")

    st.divider()

    # ── Summary cards ─────────────────────────────────────────────────────
    st.markdown("### 💰 Profit Summary")
    show_summary_cards(summary)

    st.divider()

    # ── Chart ─────────────────────────────────────────────────────────────
    st.markdown("### 📊 Price Chart (Candlestick)")
    show_chart(
        data_with_indicators,
        buy_idx=summary["buy_idx"],
        sell_idx=summary["sell_idx"],
        symbol=selected_symbol,
    )

    st.divider()

    # ── Daily Data Table ──────────────────────────────────────────────────
    st.markdown("### 📅 Daily Data Table")

    # Colour rows: green if up, red if down
    def colour_rows(row):
        try:
            val = float(str(row["Daily Change (₹)"]).replace(",", ""))
            if val > 0:
                return ["background-color: rgba(0,200,150,0.08)"] * len(row)
            elif val < 0:
                return ["background-color: rgba(255,77,109,0.08)"] * len(row)
        except Exception:
            pass
        return [""] * len(row)

    display_cols = ["Date", "Open", "High", "Low", "Close", "Volume",
                    "Daily Change (₹)", "Daily Change (%)", "Cumulative Return (%)"]
    display_df = daily_table[[c for c in display_cols if c in daily_table.columns]]

    # Sort newest first
    display_df = display_df.iloc[::-1].reset_index(drop=True)

    st.dataframe(
        display_df.style.apply(colour_rows, axis=1),
        use_container_width=True,
        height=450,
    )

    # ── Download ──────────────────────────────────────────────────────────
    csv = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download CSV",
        data=csv,
        file_name=f"{selected_symbol}_6months.csv",
        mime="text/csv",
    )