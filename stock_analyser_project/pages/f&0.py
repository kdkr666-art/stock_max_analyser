import streamlit as st
from utils.fetch_data import get_stock_data
from utils.analyser import analyze_stock
from utils.indicators import add_indicators
from utils.signals import generate_signal
from components.chart import show_chart
from components.stock_card import show_summary_cards
from components.navbar import show_navbar, show_search

st.set_page_config(page_title="StockMax — F&O", layout="wide")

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
</style>
""", unsafe_allow_html=True)

show_navbar()

st.markdown("## 📉 F&O Analyser")
st.caption("Futures & Options stocks · NSE · Last 6 months")

st.info("💡 F&O stocks: **RELIANCE.NS**, **TCS.NS**, **HDFCBANK.NS**, **NIFTY index**")

st.divider()

selected_symbol = show_search("Search F&O stock: RELIANCE, BANKNIFTY, TCS...")

st.divider()

if not selected_symbol:
    st.markdown("#### Popular F&O Stocks")
    cols = st.columns(4)
    fo_stocks = ["RELIANCE.NS", "HDFCBANK.NS", "TCS.NS", "^NSEBANK"]
    for i, sym in enumerate(fo_stocks):
        with cols[i]:
            label = sym.replace(".NS", "").replace("^", "")
            if st.button(label, use_container_width=True):
                selected_symbol = sym
                st.rerun()

if selected_symbol:
    with st.spinner(f"Fetching F&O data for {selected_symbol}..."):
        data = get_stock_data(selected_symbol)

    if data is None or data.empty:
        st.error("❌ Data not available for this symbol.")
        st.stop()

    data_ind = add_indicators(data)
    summary, daily_table = analyze_stock(data)
    signal = generate_signal(data)

    st.success(f"✅ {len(data)} days loaded | Signal: **{signal}**")

    show_summary_cards(summary)
    st.divider()

    show_chart(data_ind, buy_idx=summary["buy_idx"], sell_idx=summary["sell_idx"], symbol=selected_symbol)
    st.divider()

    display_cols = ["Date", "Open", "High", "Low", "Close", "Volume", "Daily Change (₹)", "Daily Change (%)"]
    display_df = daily_table[[c for c in display_cols if c in daily_table.columns]].iloc[::-1].reset_index(drop=True)
    st.dataframe(display_df, use_container_width=True, height=400)