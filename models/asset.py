from dataclasses import dataclass
from datetime import date


@dataclass
class Asset:
    symbol: str
    name: str
    purchase_date: date
    purchase_price: float
    quantity: float

    def current_value(self, current_price: float) -> float:
        return self.quantity * current_price

    def cost_basis(self) -> float:
        return self.quantity * self.purchase_price
