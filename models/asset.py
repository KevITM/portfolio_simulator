from abc import ABC, abstractmethod
from datetime import date

class Asset(ABC):
    def __init__(self, symbol: str, quantity: float, purchase_price: float, purchase_date: date):
        self.symbol = symbol
        self.quantity = quantity
        self.purchase_price = purchase_price
        self.purchase_date = purchase_date

    @abstractmethod
    def current_value(self, observation_date: date) -> float:
        pass