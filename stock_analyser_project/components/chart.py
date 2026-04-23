import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


def show_chart(data: pd.DataFrame, buy_idx: int = None, sell_idx: int = None, symbol: str = ""):
    """
    Renders a professional candlestick chart with volume bars.
    Marks the optimal BUY and SELL points if provided.
    """
    df = data.copy()

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Make sure index is datetime
    df.index = pd.to_datetime(df.index)

    has_ohlc = all(c in df.columns for c in ["Open", "High", "Low", "Close"])
    has_volume = "Volume" in df.columns

    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.75, 0.25],
    ) if has_volume else make_subplots(rows=1, cols=1)

    # ── Candlestick ───────────────────────────────────────────────────────
    if has_ohlc:
        fig.add_trace(
            go.Candlestick(
                x=df.index,
                open=df["Open"],
                high=df["High"],
                low=df["Low"],
                close=df["Close"],
                name="Price",
                increasing=dict(line=dict(color="#00e5a0"), fillcolor="#00e5a0"),
                decreasing=dict(line=dict(color="#ff4d6d"), fillcolor="#ff4d6d"),
            ),
            row=1, col=1,
        )
    else:
        # Fallback: line chart
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["Close"],
                name="Close",
                line=dict(color="#00e5a0", width=2),
            ),
            row=1, col=1,
        )

    # ── MA20 line ─────────────────────────────────────────────────────────
    if "MA20" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["MA20"],
                name="MA 20",
                line=dict(color="#ffb347", width=1.8, dash="dot"),
            ),
            row=1, col=1,
        )

    # ── BUY marker ───────────────────────────────────────────────────────
    if buy_idx is not None and buy_idx < len(df):
        buy_date = df.index[buy_idx]
        buy_price = float(df["Low"].iloc[buy_idx]) if "Low" in df.columns else float(df["Close"].iloc[buy_idx])
        fig.add_trace(
            go.Scatter(
                x=[buy_date],
                y=[buy_price * 0.985],
                mode="markers+text",
                marker=dict(symbol="triangle-up", size=18, color="#ffe600", line=dict(color="#fff", width=1)),
                text=["BUY"],
                textposition="bottom center",
                textfont=dict(color="#ffe600", size=12, family="Space Grotesk"),
                name="Best Buy",
                showlegend=True,
            ),
            row=1, col=1,
        )

    # ── SELL marker ──────────────────────────────────────────────────────
    if sell_idx is not None and sell_idx < len(df):
        sell_date = df.index[sell_idx]
        sell_price = float(df["High"].iloc[sell_idx]) if "High" in df.columns else float(df["Close"].iloc[sell_idx])
        fig.add_trace(
            go.Scatter(
                x=[sell_date],
                y=[sell_price * 1.015],
                mode="markers+text",
                marker=dict(symbol="triangle-down", size=18, color="#ff4d6d", line=dict(color="#fff", width=1)),
                text=["SELL"],
                textposition="top center",
                textfont=dict(color="#ff6b8a", size=12, family="Space Grotesk"),
                name="Best Sell",
                showlegend=True,
            ),
            row=1, col=1,
        )

    # ── Volume bars ───────────────────────────────────────────────────────
    if has_volume:
        colors = []
        for i in range(len(df)):
            if i == 0:
                colors.append("#4a5568")
            elif float(df["Close"].iloc[i]) >= float(df["Close"].iloc[i - 1]):
                colors.append("#00e5a0")
            else:
                colors.append("#ff4d6d")

        fig.add_trace(
            go.Bar(
                x=df.index,
                y=df["Volume"],
                name="Volume",
                marker_color=colors,
                opacity=0.7,
            ),
            row=2, col=1,
        )

    # ── Layout ────────────────────────────────────────────────────────────
    title = f"{symbol} — Last 6 Months" if symbol else "Stock Price — Last 6 Months"

    fig.update_layout(
        title=dict(text=title, font=dict(size=17, color="#f0f4ff", family="Space Grotesk")),
        plot_bgcolor="#0a0f1a",
        paper_bgcolor="#0a0f1a",
        font=dict(color="#c9d6f0", family="Space Grotesk"),
        xaxis_rangeslider_visible=False,
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="right", x=1,
            bgcolor="rgba(0,0,0,0)",
        ),
        margin=dict(l=10, r=10, t=60, b=10),
        hovermode="x unified",
    )

    fig.update_xaxes(
        gridcolor="#1e2630",
        showgrid=True,
        zeroline=False,
    )
    fig.update_yaxes(
        gridcolor="#1e2630",
        showgrid=True,
        zeroline=False,
    )

    st.plotly_chart(fig, use_container_width=True)