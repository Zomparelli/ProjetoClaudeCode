import requests
import pandas as pd

TICKERS = {
    "PETR4": "PETR4",
    "ITUB4": "ITUB4",
    "VALE3": "VALE3",
}

BASE_URL = "https://brapi.dev/api/quote"


def _fetch(ticker: str) -> dict:
    url = f"{BASE_URL}/{ticker}"
    params = {
        "range": "ytd",
        "interval": "1d",
        "fundamental": "false",
        "dividends": "false",
    }
    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("results", [])
    if not results:
        raise ValueError(f"Nenhum dado retornado para {ticker}")
    return results[0]


def get_all_stocks() -> list[dict]:
    stocks = []

    for name, symbol in TICKERS.items():
        raw = _fetch(symbol)

        # --- Histórico ---
        hist_raw = raw.get("historicalDataPrice", [])
        if not hist_raw:
            raise ValueError(f"Sem dados históricos para {name}")

        df = pd.DataFrame(hist_raw)
        df["date"] = pd.to_datetime(df["date"], unit="s")
        df.set_index("date", inplace=True)
        df.sort_index(inplace=True)
        df.rename(columns={
            "open": "Open", "high": "High", "low": "Low",
            "close": "Close", "volume": "Volume"
        }, inplace=True)
        df = df[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])

        # Médias móveis
        df["MA20"] = df["Close"].rolling(20).mean()
        df["MA50"] = df["Close"].rolling(50).mean()
        df["MA200"] = df["Close"].rolling(200).mean()

        # --- Métricas do card ---
        price = float(raw.get("regularMarketPrice", df["Close"].iloc[-1]))
        change_abs = float(raw.get("regularMarketChange", 0))
        change_pct = float(raw.get("regularMarketChangePercent", 0))

        def pct(days_back):
            if len(df) < days_back + 1:
                return None
            past = float(df["Close"].iloc[-(days_back + 1)])
            return ((price - past) / past * 100) if past != 0 else None

        variation_week = pct(5)
        variation_month = pct(21)

        ytd_start = float(df["Close"].iloc[0]) if len(df) > 0 else None
        variation_ytd = ((price - ytd_start) / ytd_start * 100) if ytd_start else None

        high52w = raw.get("fiftyTwoWeekHigh") or float(df["Close"].max())
        low52w = raw.get("fiftyTwoWeekLow") or float(df["Close"].min())

        logo_url = raw.get("logourl") or raw.get("logo_url") or ""

        stocks.append({
            "name": name,
            "symbol": symbol,
            "logo_url": logo_url,
            "price": round(price, 2),
            "change_abs": round(change_abs, 2),
            "change_pct": round(change_pct, 2),
            "variation_week": round(variation_week, 2) if variation_week is not None else None,
            "variation_month": round(variation_month, 2) if variation_month is not None else None,
            "variation_ytd": round(variation_ytd, 2) if variation_ytd is not None else None,
            "high52w": round(float(high52w), 2),
            "low52w": round(float(low52w), 2),
            "history": df,
        })

    return stocks
