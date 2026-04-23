import streamlit as st
import pandas as pd
from mftool import Mftool
from utils.fetch_data import get_stock_data
from utils.analyser import analyze_stock
from utils.indicators import add_indicators
from components.chart import show_chart
from components.stock_card import show_summary_cards
from components.navbar import show_navbar

st.set_page_config(page_title="StockMax — Mutual Funds", layout="wide")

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

st.markdown("## 💰 Mutual Fund ")
st.caption("Live AMFI NAV data · All Indian Mutual Funds · Last 6 months")

st.divider()

# ── Init mftool ───────────────────────────────────────────────────────────────
@st.cache_resource
def get_mftool():
    return Mftool()

mf = get_mftool()

# ── Search mutual funds via mftool ────────────────────────────────────────────
@st.cache_data(ttl=3600)
def search_mf(query: str) -> list:
    """Search Indian MFs by name using mftool. Returns list of (name, scheme_code)."""
    try:
        all_schemes = mf.get_scheme_codes()  # dict: {code: name}
        query_lower = query.lower()
        results = []
        for code, name in all_schemes.items():
            if query_lower in name.lower():
                results.append((name, code))
            if len(results) >= 10:
                break
        return results
    except Exception as e:
        print(f"[mftool] search error: {e}")
        return []


@st.cache_data(ttl=1800)
def get_mf_nav_history(scheme_code: str) -> pd.DataFrame | None:
    """Fetch 6 months of NAV history for a scheme code."""
    try:
        data = mf.get_scheme_historical_nav(scheme_code, as_Dataframe=True)

        if data is None or data.empty:
            return None

        # mftool returns date as index, nav as column
        data = data.reset_index()
        data.columns = [c.strip().lower() for c in data.columns]

        # Rename to standard format
        date_col = [c for c in data.columns if "date" in c][0]
        nav_col  = [c for c in data.columns if "nav" in c][0]

        data = data.rename(columns={date_col: "Date", nav_col: "Close"})
        data["Date"]  = pd.to_datetime(data["Date"], dayfirst=True)
        data["Close"] = pd.to_numeric(data["Close"], errors="coerce")
        data = data.dropna(subset=["Close"])
        data = data.sort_values("Date").set_index("Date")

        # Keep last 6 months
        cutoff = pd.Timestamp.today() - pd.DateOffset(months=6)
        data = data[data.index >= cutoff]

        # Add dummy OHLV so analyser/chart works
        data["Open"]   = data["Close"]
        data["High"]   = data["Close"]
        data["Low"]    = data["Close"]
        data["Volume"] = 0

        return data[["Open", "High", "Low", "Close", "Volume"]]

    except Exception as e:
        print(f"[mftool] NAV history error: {e}")
        return None


# ── UI ────────────────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["🏦 Mutual Funds (AMFI)", "📊 ETFs (NSE/BSE)"])

# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — Mutual Funds via mftool
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown("### 🔍 Search Indian Mutual Funds")
    st.caption("Data sourced directly from AMFI — all registered Indian MFs supported")

    mf_query = st.text_input("Search Fund", placeholder="e.g. Axis Small Cap, SBI Bluechip, HDFC Nifty...")

    selected_code = None
    selected_name = None

    if mf_query and len(mf_query.strip()) >= 3:
        with st.spinner("Searching AMFI database..."):
            results = search_mf(mf_query.strip())

        if not results:
            st.warning("❌ No funds found. Try shorter keywords e.g. 'Axis Small' or 'SBI Blue'")
        else:
            options = [f"{name}  [{code}]" for name, code in results]
            selected = st.selectbox("Select Fund", options)
            if selected:
                selected_code = selected.split("[")[-1].replace("]", "").strip()
                selected_name = selected.split("[")[0].strip()

    # Popular funds quick buttons
    if not mf_query:
        st.markdown("#### 🔥 Popular Funds")
        popular_mf = [
            ("SBI Bluechip",         "119598"),
            ("HDFC Mid-Cap Opp",     "119574"),
            ("Axis Small Cap",       "120843"),
            ("Mirae Large Cap",      "118834"),
            ("Parag Parikh Flexi",   "122639"),
            ("Nippon Small Cap",     "118778"),
            ("Kotak Flexi Cap",      "120255"),
            ("ICICI Pru Bluechip",   "120586"),
        ]
        cols = st.columns(4)
        for i, (label, code) in enumerate(popular_mf):
            with cols[i % 4]:
                if st.button(label, use_container_width=True, key=f"mf_{code}"):
                    selected_code = code
                    selected_name = label

    # ── Fetch & display ───────────────────────────────────────────────────
    if selected_code:
        with st.spinner(f"Fetching NAV data for **{selected_name or selected_code}**..."):
            data = get_mf_nav_history(selected_code)

        if data is None or data.empty:
            st.error("❌ Could not fetch NAV data for this fund.")
            st.stop()

        data_ind = add_indicators(data)
        summary, daily_table = analyze_stock(data)

        st.success(f"✅ Loaded {len(data)} NAV entries for **{selected_name or selected_code}**")

        st.markdown("### 💰 Performance Summary")
        show_summary_cards(summary)
        st.divider()

        st.markdown("### 📊 NAV Chart")
        show_chart(data_ind, buy_idx=summary["buy_idx"], sell_idx=summary["sell_idx"], symbol=selected_name or selected_code)
        st.divider()

        st.markdown("### 📅 NAV History Table")
        display_cols = ["Date", "Close", "Daily Change (₹)", "Daily Change (%)","Cumulative Return (%)"]
        display_df = daily_table[[c for c in display_cols if c in daily_table.columns]].iloc[::-1].reset_index(drop=True)
        display_df = display_df.rename(columns={"Close": "NAV (₹)"})

        st.dataframe(display_df, use_container_width=True, height=400)

        csv = display_df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download CSV", csv, f"{selected_code}_nav.csv", "text/csv")


# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — ETFs via yfinance (NSE/BSE)
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### 🔍 Search ETFs")
    st.caption("NSE/BSE listed ETFs via Yahoo Finance")

    etf_query = st.text_input("Search ETF", placeholder="e.g. Gold BeES, Nifty, Bank BeES...")

    selected_etf = None

    if etf_query and len(etf_query.strip()) >= 2:
        from utils.search import search_stocks
        suggestions = search_stocks(etf_query)
        etf_results = [(n, s) for n, s in suggestions if
                       any(k in n.lower() for k in ["etf", "bees", "nifty", "gold", "bond", "liquid", "silver"])]
        all_results = etf_results + [(n, s) for n, s in suggestions if (n, s) not in etf_results]

        if not all_results:
            st.warning("❌ No ETFs found. Try: NIFTYBEES, GOLDBEES, BANKBEES")
        else:
            options = [f"{name}  ({symbol})" for name, symbol in all_results]
            selected = st.selectbox("Select ETF", options)
            if selected:
                selected_etf = selected.split("(")[-1].replace(")", "").strip()

    if not etf_query:
        st.markdown("#### 🔥 Popular ETFs")
        popular_etf = [
            ("Nifty BeES",  "NIFTYBEES.NS"),
            ("Gold BeES",   "GOLDBEES.NS"),
            ("Bank BeES",   "BANKBEES.NS"),
            ("Junior BeES", "JUNIORBEES.NS"),
            ("Silver BeES", "SILVERBEES.NS"),
            ("IT BeES",     "ITBEES.NS"),
            ("Liquid BeES", "LIQUIDBEES.NS"),
            ("Pharma BeES", "PHARMABEES.NS"),
        ]
        cols = st.columns(4)
        for i, (label, sym) in enumerate(popular_etf):
            with cols[i % 4]:
                if st.button(label, use_container_width=True, key=f"etf_{sym}"):
                    selected_etf = sym

    if selected_etf:
        with st.spinner(f"Fetching data for **{selected_etf}**..."):
            data = get_stock_data(selected_etf)

        if data is None or data.empty:
            st.error(f"❌ Could not fetch data for `{selected_etf}`.")
            st.stop()

        data_ind = add_indicators(data)
        summary, daily_table = analyze_stock(data)

        st.success(f"✅ Loaded {len(data)} trading days for **{selected_etf}**")

        st.markdown("### 💰 Performance Summary")
        show_summary_cards(summary)
        st.divider()

        st.markdown("### 📊 Price Chart")
        show_chart(data_ind, buy_idx=summary["buy_idx"], sell_idx=summary["sell_idx"], symbol=selected_etf)
        st.divider()

        st.markdown("### 📅 Daily Data Table")
        display_cols = ["Date", "Open", "High", "Low", "Close", "Volume", "Daily Change (₹)", "Daily Change (%)"]
        display_df = daily_table[[c for c in display_cols if c in daily_table.columns]].iloc[::-1].reset_index(drop=True)
        st.dataframe(display_df, use_container_width=True, height=400)

        csv = display_df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download CSV", csv, f"{selected_etf}_6months.csv", "text/csv")