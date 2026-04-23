from datetime import date
from models.asset import Asset

class Bond(Asset):
    """Representa un Bono de deuda."""
    def __init__(self, symbol: str, face_value: float, coupon_rate: float, maturity_date: date):
        super().__init__(symbol=symbol, quantity=1, purchase_price=face_value)
        self.coupon_rate = coupon_rate
        self.maturity_date = maturity_date
        self.accrued_interest = 0.0

    def accrue_daily_interest(self):
        """Liquida y acumula el interés del cupón de manera diaria."""
        daily_coupon_rate = self.coupon_rate / 365
        self.accrued_interest += self.purchase_price * daily_coupon_rate

    def current_value(self) -> float:
        return self.purchase_price + self.accrued_interest