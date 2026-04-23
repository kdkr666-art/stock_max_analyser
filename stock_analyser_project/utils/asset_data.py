import yfinance as yf
import pandas as pd
import requests
from mftool import Mftool

mf = Mftool()

def get_asset_data(symbol: str, period="6mo"):

    try:
        symbol = symbol.strip().upper()

        # ===== MUTUAL FUND =====
        if symbol.isdigit():
            data = mf.get_scheme_historical_nav(symbol)

            if data and "data" in data:
                df = pd.DataFrame(data["data"])
                df["date"] = pd.to_datetime(df["date"])
                df = df.set_index("date")
                df = df.rename(columns={"nav": "Close"})
                df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
                return df[['Close']]

            return None

        # ===== YAHOO =====
        df = yf.download(symbol, period=period, progress=False, auto_adjust=True)

        if df is not None and not df.empty and 'Close' in df.columns:
            return df[['Close']]

        # ===== NSE FALLBACK =====
        url = f"https://www.nseindia.com/api/chart-databyindex?index={symbol.replace('.NS','')}"

        headers = {"User-Agent": "Mozilla/5.0"}
        session = requests.Session()
        session.get("https://www.nseindia.com", headers=headers)

        response = session.get(url, headers=headers)

        if response.status_code == 200:
            data = response.json()

            if "grapthData" in data:
                df = pd.DataFrame(data["grapthData"], columns=["Timestamp", "Close"])
                df["Date"] = pd.to_datetime(df["Timestamp"], unit='ms')
                df.set_index("Date", inplace=True)
                return df[['Close']]

        return None

    except Exception as e:
        print("Error:", e)
        return None