from typing import List, Dict
from models.asset import Asset
from models.transaction import Transaction
from models.broker import Broker
from services.market_data import MarketDataService

class Portfolio:
    """Gestiona los activos, el capital y el histórico de transacciones."""
    def __init__(self, initial_cash: float, broker: Broker):
        self.cash_balance = initial_cash
        self.assets: Dict[str, Asset] = {}
        self.transactions: List[Transaction] = []
        self.broker = broker

    def buy_stock(self, ticker: str, quantity: float, attempted_price: float) -> bool:
        """Ejecuta una orden de compra validando reglas de mercado y capital."""
        market_data = MarketDataService.get_todays_market_data(ticker)
        
        if not market_data:
            print(f"Error: No se pudo obtener datos de internet para {ticker}.")
            return False

        # Validación 1: Precio dentro de la jornada 
        if not self.broker.validate_price_in_range(attempted_price, market_data['low'], market_data['high']):
            print(f"Error: El precio {attempted_price} está fuera del rango de hoy ({market_data['low']} - {market_data['high']}).")
            return False

        transaction_value = attempted_price * quantity
        commission = self.broker.calculate_commission(transaction_value)
        total_cost = transaction_value + commission

        # Validación 2: Capital disponible 
        if not self.broker.validate_capital(self.cash_balance, total_cost):
            print("Error: Capital insuficiente para cubrir la compra y comisiones.")
            return False

        # Ejecutar compra
        self.cash_balance -= total_cost
        
        # Guardar transacción 
        tx = Transaction("BUY", ticker, attempted_price, quantity, commission)
        self.transactions.append(tx)
        
        # Añadir al portafolio (simplificado para este paso)
        # En una versión completa, aquí instanciarías models.stock.Stock y lo guardarías en self.assets
        print(f"Compra exitosa: {quantity} de {ticker} a {attempted_price}. Comisión: {commission}")
        return True