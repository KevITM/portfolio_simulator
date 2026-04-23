from datetime import datetime
from models.asset import Asset

class Transaction:
    """Registra los detalles de una operación de compra o venta."""
    def __init__(self, tx_type: str, asset_symbol: str, price: float, quantity: float, commission: float):
        self.tx_type = tx_type  # "BUY" o "SELL"
        self.asset_symbol = asset_symbol
        self.price = price
        self.quantity = quantity
        self.commission = commission
        self.timestamp = datetime.now()