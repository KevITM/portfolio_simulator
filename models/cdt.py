from datetime import date
from models.asset import Asset

class CDT(Asset):
    def __init__(self, symbol: str, principal: float, rate_ea: float, term_days: int, purchase_date: date):
        super().__init__(symbol, 1, principal, purchase_date)
        self.rate_ea = rate_ea
        self.term_days = term_days

    def current_value(self, observation_date: date) -> float:
        # 1. Calcular días transcurridos
        days_elapsed = (observation_date - self.purchase_date).days
        
        # Validación de seguridad temporal
        if days_elapsed < 0:
            return self.purchase_price 
            
        # Limitamos los días de interés al plazo máximo del CDT
        effective_days = min(days_elapsed, self.term_days)
        
        # 2. Equivalencia de tasas (EA a Diaria)
        daily_rate = (1 + self.rate_ea) ** (1 / 365) - 1
        
        # 3. Interés compuesto
        return self.purchase_price * ((1 + daily_rate) ** effective_days)