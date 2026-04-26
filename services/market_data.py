import yfinance as yf
from typing import List, Dict, Optional
from datetime import date, timedelta
import pandas as pd

class MarketDataService:
    """Servicio resiliente para extracción de datos financieros con manejo de excepciones."""
    
    @staticmethod
    def get_todays_market_data(ticker: str) -> Optional[Dict[str, float]]:
        try:
            stock = yf.Ticker(ticker)
            # Lookback de 5 días: Asegura encontrar el último día hábil 
            # incluso si hoy es sábado, domingo o lunes festivo.
            history = stock.history(period="5d")
            
            if history.empty: 
                return None
                
            latest = history.iloc[-1]
            return {
                "close": float(latest["Close"]),
                "low": float(latest["Low"]),
                "high": float(latest["High"])
            }
        except Exception as e:
            print(f"[MarketData] Error crítico obteniendo datos actuales para {ticker}: {e}")
            return None

    @staticmethod
    def get_market_data_for_date(ticker: str, target_date: date) -> Optional[Dict[str, float]]:
        try:
            # Ventana de búsqueda: 5 días antes hasta 1 día después de la fecha objetivo
            start_date = target_date - timedelta(days=5)
            end_date = target_date + timedelta(days=1)
            
            stock = yf.Ticker(ticker)
            history = stock.history(start=start_date, end=end_date)
            
            if history.empty:
                return None
                
            # Filtramos para asegurarnos de no tomar datos del "futuro"
            # Eliminamos la zona horaria para poder comparar fechas limpiamente
            history.index = history.index.tz_localize(None)
            target_datetime = pd.to_datetime(target_date)
            
            history_filtered = history.loc[:target_datetime]
            
            if history_filtered.empty: 
                return None
                
            latest = history_filtered.iloc[-1]
            return {
                "close": float(latest["Close"]),
                "low": float(latest["Low"]),
                "high": float(latest["High"])
            }
        except Exception as e:
            print(f"[MarketData] Error crítico obteniendo datos históricos para {ticker}: {e}")
            return None

    @staticmethod
    def get_bulk_market_data(tickers: List[str], target_date: date) -> Dict[str, Dict[str, float]]:
        if not tickers: return {}
        
        try:
            start_date = target_date - timedelta(days=5)
            end_date = target_date + timedelta(days=1)
            
            # El parámetro threads=False a veces evita bloqueos de IP masivos en Yahoo
            data = yf.download(tickers, start=start_date, end=end_date, progress=False, threads=False)
            
            if data.empty: return {}

            results = {}
            # Limpiamos zonas horarias
            data.index = data.index.tz_localize(None)
            target_datetime = pd.to_datetime(target_date)
            
            # Filtramos hasta la fecha objetivo
            data = data.loc[:target_datetime]
            if data.empty: return {}

            for ticker in tickers:
                try:
                    ticker_df = data.xs(ticker, axis=1, level=1) if len(tickers) > 1 else data
                    if not ticker_df.empty:
                        results[ticker] = {
                            "close": float(ticker_df['Close'].iloc[-1]),
                            "low": float(ticker_df['Low'].iloc[-1]),
                            "high": float(ticker_df['High'].iloc[-1])
                        }
                except KeyError:
                    continue
            return results
        except Exception as e:
            print(f"[MarketData] Error en el procesamiento por lotes (Bulk): {e}")
            return {}