from abc import ABC, abstractmethod

class Asset(ABC):
    """Clase base abstracta para todos los activos del portafolio."""
    def __init__(self, symbol: str, quantity: float, purchase_price: float):
        self.symbol = symbol
        self.quantity = quantity
        self.purchase_price = purchase_price

    @abstractmethod
    def current_value(self) -> float:
        """Calcula y retorna el valor actual del activo."""
        pass