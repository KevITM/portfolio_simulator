from models.asset import Asset

class CDT(Asset):
    """Representa un Certificado de Depósito a Término (Renta Fija)."""
    def __init__(self, symbol: str, principal: float, rate_ea: float, term_days: int):
        super().__init__(symbol=symbol, quantity=1, purchase_price=principal)
        self.rate_ea = rate_ea  
        self.term_days = term_days
        self.accrued_interest = 0.0

    def accrue_daily_interest(self):
        """Liquida y acumula el interés de manera diaria."""
        daily_rate = (1 + self.rate_ea) ** (1 / 365) - 1
        self.accrued_interest += self.purchase_price * daily_rate

    def current_value(self) -> float:
        """El valor es el capital inicial más los intereses liquidados."""
        return self.purchase_price + self.accrued_interest