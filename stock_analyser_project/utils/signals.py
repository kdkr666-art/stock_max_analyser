import pandas as pd


def generate_signal(data: pd.DataFrame) -> str:
    """
    Returns BUY / SELL / HOLD based on MA20 vs MA50 crossover.
    """
    try:
        close = pd.to_numeric(data["Close"], errors="coerce").dropna()

        if len(close) < 50:
            return "HOLD"

        ma20 = close.rolling(20).mean().iloc[-1]
        ma50 = close.rolling(50).mean().iloc[-1]

        if ma20 > ma50:
            return "BUY"
        elif ma20 < ma50:
            return "SELL"
        else:
            return "HOLD"

    except Exception:
        return "HOLD"