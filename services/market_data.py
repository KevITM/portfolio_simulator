import yfinance as yf


class MarketDataService:
    def get_price(self, symbol: str) -> float:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d")
        return float(data['Close'].iloc[-1]) if not data.empty else 0.0

    def get_dividends(self, symbol: str):
        ticker = yf.Ticker(symbol)
        return ticker.dividends
