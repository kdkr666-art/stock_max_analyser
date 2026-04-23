import yfinance as yf
import pandas as pd

try:
    from bharat_sm_data import NSE
    BHARAT_AVAILABLE = True
except ImportError:
    BHARAT_AVAILABLE = False


def _fetch_via_bharat(symbol: str, period: str = "6mo") -> pd.DataFrame | None:
    """
    Fallback: fetch OHLCV data using bharat-sm-data (NSE).
    Strips .NS / .BO suffix before querying.
    """
    try:
        clean_symbol = symbol.replace(".NS", "").replace(".BO", "").strip().upper()
        nse = NSE()

        period_days = {
            "1mo": 30, "3mo": 90, "6mo": 180,
            "1y": 365, "2y": 730, "5y": 1825,
        }
        days = period_days.get(period, 180)

        df = nse.get_historical_data(clean_symbol, days=days)

        if df is None or df.empty:
            return None

        df.columns = [c.strip().title() for c in df.columns]

        rename_map = {
            "Ch": "Change", "Chper": "Change%",
            "Vwap": "VWAP", "Ltp": "Close",
        }
        df.rename(columns=rename_map, inplace=True)

        required = ["Open", "High", "Low", "Close", "Volume"]
        df = df[[c for c in required if c in df.columns]]

        if "Date" in df.columns:
            df["Date"] = pd.to_datetime(df["Date"])
            df.set_index("Date", inplace=True)
        else:
            df.index = pd.to_datetime(df.index)
            df.index.name = "Date"

        df.sort_index(inplace=True)
        return df

    except Exception as e:
        print(f"[fetch_data] bharat-sm-data fallback error for {symbol}: {e}")
        return None


def get_stock_data(symbol: str, period: str = "6mo") -> pd.DataFrame | None:
    """
    Fetch 6-month daily OHLCV data for any stock/ETF/index.
    Primary  → yfinance
    Fallback → bharat-sm-data (if installed and yfinance fails)
    """
    try:
        symbol = symbol.strip().upper()

        # Indices like ^NSEI, ^BSESN need no suffix
        # Symbols already having .NS / .BO keep as-is
        # Everything else gets .NS
        if not symbol.startswith("^") and "." not in symbol:
            symbol = symbol + ".NS"

        df = yf.download(symbol, period=period, progress=False, auto_adjust=True)

        if df is None or df.empty:
            raise ValueError("yfinance returned no data")

        # Flatten MultiIndex columns (yfinance sometimes returns them)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Keep only OHLCV columns
        required = ["Open", "High", "Low", "Close", "Volume"]
        df = df[[c for c in required if c in df.columns]]

        # Ensure index is datetime
        df.index = pd.to_datetime(df.index)
        df.index.name = "Date"

        return df

    except Exception as e:
        print(f"[fetch_data] yfinance error for {symbol}: {e}")

        # ── Fallback to bharat-sm-data ────────────────────────────────
        if BHARAT_AVAILABLE:
            print(f"[fetch_data] Trying bharat-sm-data for {symbol}...")
            return _fetch_via_bharat(symbol, period)

        return None