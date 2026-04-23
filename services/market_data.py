import yfinance as yf
from typing import Dict, Optional

class MarketDataService:
    """Servicio dedicado a extraer datos financieros de internet vía Yahoo Finance."""
    
    @staticmethod
    def get_todays_market_data(ticker: str) -> Optional[Dict[str, float]]:
        """
        Descarga los datos de la jornada actual (o la última disponible).
        Retorna un diccionario con los precios de Cierre, Mínimo y Máximo.
        """
        stock = yf.Ticker(ticker)
        history = stock.history(period="1d")
        
        if history.empty:
            return None
            
        latest = history.iloc[-1]
        
        return {
            "close": float(latest["Close"]),
            "low": float(latest["Low"]),
            "high": float(latest["High"])
        }