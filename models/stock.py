from datetime import date
from models.asset import Asset

class Stock(Asset):
    def __init__(self, ticker: str, quantity: float, purchase_price: float, purchase_date: date):
        super().__init__(ticker, quantity, purchase_price, purchase_date)
        self.dividends_received = 0.0

    def current_value(self, observation_date: date, market_price: float = None) -> float:
        """
        Calcula el valor. Recibe el precio de mercado inyectado desde afuera 
        para evitar cuellos de botella de red.
        """
        if market_price is None:
            return self.quantity * self.purchase_price # Valor refugio
            
        return self.quantity * market_price + self.dividends_received