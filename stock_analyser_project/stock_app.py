import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="Stock Analyzer", layout="wide")

st.title("📈 Stock Price Analyzer")

# User input
stock = st.text_input("Enter Stock Symbol (Example: RELIANCE.NS, TCS.NS, AAPL)", "RELIANCE.NS")

if stock:
    data = yf.download(stock, period="6mo")

    if data.empty:
        st.error("Invalid stock symbol ❌")
    else:
        st.subheader(f"Showing data for {stock}")

        # Show data
        st.dataframe(data.tail())

        # Line chart
        st.line_chart(data['Close'])

        # Moving averages
        data['MA20'] = data['Close'].rolling(20).mean()
        data['MA50'] = data['Close'].rolling(50).mean()

        # Signal logic
        data['Signal'] = 0
        data.loc[data['MA20'] > data['MA50'], 'Signal'] = 1
        data.loc[data['MA20'] < data['MA50'], 'Signal'] = -1

        latest_signal = data['Signal'].iloc[-1]

        st.subheader("📊 Recommendation")

        if latest_signal == 1:
            st.success("🟢 BUY Signal")
        elif latest_signal == -1:
            st.error("🔴 SELL Signal")
        else:
            st.warning("⚪ HOLD")

        # Show MA chart
        st.subheader("Moving Averages")
        st.line_chart(data[['Close', 'MA20', 'MA50']])