import streamlit as st
from utils.search import search_stocks


def show_navbar():
    """
    Renders a fixed top navigation bar with a dropdown menu
    linking to all pages: Stocks, ETFs, Mutual Funds.
    """
    st.markdown("""
    <style>
    /* Kill ALL top space and sidebar completely */
    [data-testid="stHeader"]        { display: none !important; }
    [data-testid="stSidebar"]       { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }
    section[data-testid="stSidebarNav"] { display: none !important; }
    [data-testid="stToolbar"]       { display: none !important; }
    #MainMenu                       { display: none !important; }
    footer                          { display: none !important; }
    .block-container                { padding-top: 0 !important; margin-top: 0 !important; }

    /* ── Custom Navbar ── */
    .stockmax-nav {
        position: sticky;
        top: 0;
        z-index: 9999;
        background: #1c1c2e;
        border-bottom: 1px solid #2e2e4a;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 10px 24px;
        font-family: 'Space Grotesk', sans-serif;
    }
    .stockmax-nav .brand {
        font-size: 18px;
        font-weight: 700;
        color: #00b37e;
        letter-spacing: 0.5px;
    }
    .stockmax-nav .nav-links {
        display: flex;
        gap: 8px;
    }
    .stockmax-nav .nav-links a {
        color: #c8c6d4;
        text-decoration: none;
        padding: 6px 14px;
        border-radius: 6px;
        font-size: 14px;
        font-weight: 500;
        transition: all 0.2s ease;
        border: 1px solid transparent;
    }
    .stockmax-nav .nav-links a:hover,
    .stockmax-nav .nav-links a.active {
        color: #00b37e;
        background: rgba(0,179,126,0.12);
        border-color: #00b37e55;
    }
    </style>

    <div class="stockmax-nav">
        <span class="brand">📈 StockMax</span>
        <div class="nav-links">
            <a href="/Stocks" target="_self">📊 Stocks</a>
            <a href="/ETFs" target="_self">📦 ETFs</a>
            <a href="/mutualfunds" target="_self">💰 Mutual Funds</a>
            <a href="/f&0" target="_self">📉 F&amp;O</a>
        </div>
    </div>
    """, unsafe_allow_html=True)


def show_search(placeholder: str = "Search stock, ETF, index...") -> str | None:
    """
    Renders a search box + dropdown.
    Returns the selected symbol string, or None.
    """
    query = st.text_input("🔍 Search", placeholder=placeholder)

    if not query:
        return None

    suggestions = search_stocks(query)

    if not suggestions:
        st.warning("❌ No matching stocks found. Try: RELIANCE, TCS, HDFCBANK, GOLDBEES")
        return None

    options = [f"{name}  ({symbol})" for name, symbol in suggestions]
    selected = st.selectbox("Select stock", options)

    if selected:
        symbol = selected.split("(")[-1].replace(")", "").strip()
        return symbol

    return None