from .asset import Asset


class Bond(Asset):
    def __init__(self, symbol: str, name: str, purchase_date, purchase_price: float, quantity: float, coupon_rate: float = 0.0):
        super().__init__(symbol=symbol, name=name, purchase_date=purchase_date, purchase_price=purchase_price, quantity=quantity)
        self.coupon_rate = coupon_rate

    def annual_coupon(self) -> float:
        return self.quantity * self.purchase_price * self.coupon_rate
