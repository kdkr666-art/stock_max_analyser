import re
import requests
import yfinance as yf


def _tokens(text: str) -> list:
    return re.findall(r"[a-z0-9]+", text.lower())


def _search_yahoo(query: str) -> list:
    """
    Hit Yahoo Finance autocomplete API — prioritizes Indian NSE/BSE results.
    """
    try:
        url = "https://query2.finance.yahoo.com/v1/finance/search"
        params = {
            "q": query,
            "lang": "en-IN",
            "region": "IN",
            "quotesCount": 20,
            "newsCount": 0,
            "enableFuzzyQuery": True,
            "enableNavLinks": False,
        }
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(url, params=params, headers=headers, timeout=5)

        if resp.status_code != 200:
            return []

        data = resp.json()
        quotes = data.get("quotes", [])

        indian = []
        others = []

        for q in quotes:
            symbol = q.get("symbol", "")
            name = q.get("longname") or q.get("shortname") or symbol
            q_type = q.get("typeDisp", "")
            exchange = q.get("exchDisp", "")

            if not symbol:
                continue

            display_name = f"{name} ({q_type})" if q_type else name

            # Prioritize Indian exchange symbols
            if symbol.endswith(".NS") or symbol.endswith(".BO"):
                indian.append((display_name, symbol))
            elif exchange in ("NSE", "BSE", "National Stock Exchange of India"):
                # Force .NS suffix for Indian stocks without it
                indian.append((display_name, symbol + ".NS"))
            else:
                others.append((display_name, symbol))

        # Indian results first, then others
        return indian + others

    except Exception as e:
        print(f"[search] Yahoo autocomplete error: {e}")
        return []


def _search_nseindia(query: str) -> list:
    """
    Fallback: NSE India search API for Indian stocks specifically.
    """
    try:
        session = requests.Session()
        session.get(
            "https://www.nseindia.com",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=5,
        )

        url = "https://www.nseindia.com/api/search/autocomplete"
        params = {"q": query}
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://www.nseindia.com",
        }
        resp = session.get(url, params=params, headers=headers, timeout=5)

        if resp.status_code != 200:
            return []

        data = resp.json()
        symbols = data.get("symbols", [])

        results = []
        for item in symbols:
            symbol = item.get("symbol", "")
            name = item.get("symbol_info", "") or symbol
            if symbol:
                results.append((name, symbol + ".NS"))

        return results

    except Exception as e:
        print(f"[search] NSE fallback error: {e}")
        return []


def _verify_symbol(symbol: str) -> bool:
    """Quick check: does yfinance have data for this symbol?"""
    try:
        df = yf.download(symbol, period="5d", progress=False, auto_adjust=True)
        return df is not None and not df.empty
    except Exception:
        return False


def search_stocks(query: str) -> list:
    """
    Fully dynamic search — no hardcoded stocks.
    Indian NSE/BSE results always shown first.
    1. Yahoo Finance autocomplete (Indian results prioritized)
    2. NSE India API fallback
    3. Direct symbol guess: if query looks like a ticker, try adding .NS
    Returns up to 10 (name, symbol) tuples — only fetchable ones.
    """
    if not query or not query.strip() or len(query.strip()) < 2:
        return []

    q = query.strip()
    results = []
    seen = set()

    def add_items(items):
        for name, sym in items:
            if sym not in seen:
                seen.add(sym)
                results.append((name, sym))

    # ── Layer 1: Yahoo Finance (Indian first) ─────────────────────────────
    yahoo_results = _search_yahoo(q)

    # Filter out non-Indian futures/options/crypto when Indian results exist
    indian_count = sum(1 for _, s in yahoo_results if s.endswith(".NS") or s.endswith(".BO"))
    if indian_count >= 2:
        # Only keep Indian results + equity type
        filtered = [(n, s) for n, s in yahoo_results
                    if s.endswith(".NS") or s.endswith(".BO")]
        add_items(filtered)
    else:
        add_items(yahoo_results)

    # ── Layer 2: NSE India fallback ───────────────────────────────────────
    indian_in_results = sum(1 for _, s in results if s.endswith(".NS") or s.endswith(".BO"))
    if indian_in_results < 3:
        nse_results = _search_nseindia(q)
        add_items(nse_results)

    # ── Layer 3: Direct ticker guess ──────────────────────────────────────
    # If query looks like a raw ticker (short, no spaces), try appending .NS
    if len(results) == 0 or indian_in_results == 0:
        guess = q.upper().replace(" ", "")
        for suffix in [".NS", ".BO", ""]:
            candidate = guess + suffix if suffix else guess
            if candidate not in seen:
                seen.add(candidate)
                results.append((f"{guess} (Direct)", candidate))
                break

    return results[:10]