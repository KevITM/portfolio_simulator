import yfinance as yf
from typing import Dict, Optional
from datetime import date, timedelta

class MarketDataService:
    """Servicio dedicado a extraer datos financieros de internet."""
    
    @staticmethod
    def get_market_data_for_date(ticker: str, target_date: date) -> Optional[Dict[str, float]]:
        """
        Descarga los datos de una fecha específica.
        """
        # yfinance requiere que el end_date sea exclusivo (el día siguiente)
        end_date = target_date + timedelta(days=1)
        
        stock = yf.Ticker(ticker)
        history = stock.history(start=target_date, end=end_date)
        
        if history.empty:
            return None
            
        latest = history.iloc[0]
        
        return {
            "close": float(latest["Close"]),
            "low": float(latest["Low"]),
            "high": float(latest["High"])
        }