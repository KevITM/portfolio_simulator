from datetime import datetime

class Transaction:
    def __init__(self, tx_type: str, asset_symbol: str, price: float, quantity: float, commission: float, timestamp: datetime = None):
        self.tx_type = tx_type
        self.asset_symbol = asset_symbol
        self.price = price
        self.quantity = quantity
        self.commission = commission
        # Si pasamos un timestamp lo usa, si no, usa el actual
        self.timestamp = timestamp if timestamp else datetime.now()