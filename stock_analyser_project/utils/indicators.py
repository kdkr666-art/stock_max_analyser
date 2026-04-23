import pandas as pd


def add_indicators(data: pd.DataFrame) -> pd.DataFrame:
    """
    Adds MA20, MA50, and RSI columns to the dataframe.
    """
    df = data.copy()
    close = pd.to_numeric(df["Close"], errors="coerce")

    df["MA20"] = close.rolling(window=20).mean().round(2)
    df["MA50"] = close.rolling(window=50).mean().round(2)

    # RSI (14-period)
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, float("nan"))
    df["RSI"] = (100 - (100 / (1 + rs))).round(2)

    return df