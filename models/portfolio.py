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

    def to_dict(self):
        return {
            "cash_balance": self.cash_balance,
            "transactions": [vars(tx) for tx in self.transactions],
            "assets": {
                symbol: {
                    "type": asset.__class__.__name__,
                    "data": vars(asset)
                } for symbol, asset in self.assets.items()
            }
        }

    @classmethod
    def from_dict(cls, data, broker):
        portfolio = cls(data.get("cash_balance", 0.0), broker)
        
        # Reconstruir Transacciones
        for tx_data in data.get("transactions", []):
            tx = Transaction(tx_data['tx_type'], tx_data['asset_symbol'], 
                             tx_data['price'], tx_data['quantity'], tx_data['commission'])
            portfolio.transactions.append(tx)
            
        # Reconstruir Activos por tipo (Polimorfismo)
        for symbol, info in data.get("assets", {}).items():
            type_name = info["type"]
            d = info["data"]
            if type_name == "Stock":
                asset = Stock(d['ticker'], d['quantity'], d['purchase_price'])
            elif type_name == "CDT":
                asset = CDT(d['symbol'], d['purchase_price'], d['rate_ea'], d['term_days'])
                asset.accrued_interest = d.get('accrued_interest', 0.0)
            # Agregar lógica para Bond...
            portfolio.assets[symbol] = asset
            
        return portfolio
        
    def to_dict(self) -> dict:
        """Convierte el estado actual del portafolio a un diccionario."""
        return {
            "cash_balance": self.cash_balance,
            "transactions": [
                {
                    "type": tx.tx_type,
                    "asset": tx.asset_symbol,
                    "price": tx.price,
                    "quantity": tx.quantity,
                    "commission": tx.commission,
                    "timestamp": tx.timestamp.isoformat()
                } for tx in self.transactions
            ]
            # Nota para tu desarrollo: Aquí también deberías serializar self.assets 
            # dependiendo de si son Stock, CDT o Bond.
        }

    @classmethod
    def from_dict(cls, data: dict, broker):
        """Reconstruye el objeto Portfolio a partir de un diccionario."""
        portfolio = cls(initial_cash=data.get("cash_balance", 0.0), broker=broker)
        
        # Aquí reconstruirías las transacciones y los activos
        # iterando sobre data.get("transactions", [])
        
        return portfolio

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