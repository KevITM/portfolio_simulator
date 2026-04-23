import yfinance as yf
from models.asset import Asset

class Stock(Asset):
    """Representa un activo de renta variable (Acción)."""
    def __init__(self, ticker: str, quantity: float, purchase_price: float):
        super().__init__(symbol=ticker, quantity=quantity, purchase_price=purchase_price)
        self.ticker = ticker
        self.dividends_received = 0.0

    def fetch_close_price(self) -> float:
        """
        Trae el valor de cierre de la acción usando yfinance.
        Retorna el precio de cierre más reciente.
        """
        ticker_data = yf.Ticker(self.ticker)
        history = ticker_data.history(period="1d")
        if not history.empty:
            return float(history['Close'].iloc[-1])
        return self.purchase_price

    def current_value(self) -> float:
        """El valor actual es la cantidad de acciones por su precio de mercado."""
        return self.quantity * self.fetch_close_price()