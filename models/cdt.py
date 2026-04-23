from .asset import Asset


class CDT(Asset):
    def __init__(self, symbol: str, name: str, purchase_date, purchase_price: float, quantity: float, maturity_date=None):
        super().__init__(symbol=symbol, name=name, purchase_date=purchase_date, purchase_price=purchase_price, quantity=quantity)
        self.maturity_date = maturity_date

    def is_matured(self, current_date) -> bool:
        return self.maturity_date is not None and current_date >= self.maturity_date
