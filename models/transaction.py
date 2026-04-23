from dataclasses import dataclass
from datetime import datetime


@dataclass
class Transaction:
    symbol: str
    date: datetime
    quantity: float
    price: float
    type: str  # 'buy' or 'sell'

    def total(self) -> float:
        return self.quantity * self.price
