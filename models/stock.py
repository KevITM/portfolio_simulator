from .asset import Asset


class Stock(Asset):
    def __init__(self, symbol: str, name: str, purchase_date, purchase_price: float, quantity: float):
        super().__init__(symbol=symbol, name=name, purchase_date=purchase_date, purchase_price=purchase_price, quantity=quantity)

    def expected_dividends(self, dividend_yield: float) -> float:
        return self.current_value(self.purchase_price) * dividend_yield
