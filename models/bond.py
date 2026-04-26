from datetime import date
from models.asset import Asset

class Bond(Asset):
    def __init__(self, symbol: str, face_value: float, coupon_rate: float, maturity_date: date, purchase_date: date):
        super().__init__(symbol, 1, face_value, purchase_date)
        self.coupon_rate = coupon_rate
        self.maturity_date = maturity_date

    def current_value(self, observation_date: date) -> float:
        # Lógica simplificada: Acumulación lineal del cupón
        days_elapsed = (observation_date - self.purchase_date).days
        if days_elapsed < 0:
            return self.purchase_price
            
        # Asumiendo una tasa de cupón anual (ej. 0.05 para 5%)
        daily_coupon = (self.coupon_rate * self.purchase_price) / 365
        accrued_interest = daily_coupon * days_elapsed
        
        return self.purchase_price + accrued_interest