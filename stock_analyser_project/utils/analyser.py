import pandas as pd
import numpy as np


def analyze_stock(data: pd.DataFrame) -> dict:
    """
    Full analysis: best buy/sell days, daily P&L table, summary stats.
    Returns a dict with all results.
    """
    df = data.copy()

    # Flatten MultiIndex columns if needed
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    close = pd.to_numeric(df["Close"], errors="coerce").dropna()
    prices = close.values

    # ── Best buy / sell day (max profit) ──────────────────────────────────
    min_price = float("inf")
    max_profit = 0.0
    buy_idx = 0
    sell_idx = 0
    temp_buy = 0

    for i in range(len(prices)):
        if prices[i] < min_price:
            min_price = prices[i]
            temp_buy = i
        profit = prices[i] - min_price
        if profit > max_profit:
            max_profit = profit
            buy_idx = temp_buy
            sell_idx = i

    buy_date = close.index[buy_idx]
    sell_date = close.index[sell_idx]
    buy_price = float(prices[buy_idx])
    sell_price = float(prices[sell_idx])

    # ── Daily P&L table ───────────────────────────────────────────────────
    table = df.copy().reset_index()
    table["Date"] = pd.to_datetime(table["Date"]).dt.date

    for col in ["Open", "High", "Low", "Close", "Volume"]:
        if col in table.columns:
            table[col] = pd.to_numeric(table[col], errors="coerce")

    table["Daily Change (₹)"] = table["Close"].diff().round(2)
    table["Daily Change (%)"] = (table["Close"].pct_change() * 100).round(2)
    table["Cumulative Return (%)"] = (
        (table["Close"] / table["Close"].iloc[0] - 1) * 100
    ).round(2)

    # Format Volume with commas
    if "Volume" in table.columns:
        table["Volume"] = table["Volume"].apply(
            lambda x: f"{int(x):,}" if pd.notna(x) else "-"
        )

    # Round price columns
    for col in ["Open", "High", "Low", "Close"]:
        if col in table.columns:
            table[col] = table[col].round(2)

    # ── Summary stats ─────────────────────────────────────────────────────
    start_price = float(prices[0])
    end_price = float(prices[-1])
    total_return_pct = round((end_price / start_price - 1) * 100, 2)

    daily_changes = pd.to_numeric(
        pd.Series(prices).diff(), errors="coerce"
    ).dropna()

    best_day_val = round(float(daily_changes.max()), 2)
    worst_day_val = round(float(daily_changes.min()), 2)

    summary = {
        "buy_date": buy_date,
        "sell_date": sell_date,
        "buy_price": round(buy_price, 2),
        "sell_price": round(sell_price, 2),
        "max_profit": round(max_profit, 2),
        "start_price": round(start_price, 2),
        "end_price": round(end_price, 2),
        "total_return_pct": total_return_pct,
        "best_day": best_day_val,
        "worst_day": worst_day_val,
        "buy_idx": buy_idx,
        "sell_idx": sell_idx,
    }

    return summary, table