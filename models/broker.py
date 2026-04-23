class Broker:
    """Maneja las reglas de negocio de las transacciones, comisiones y validaciones."""
    def __init__(self, commission_rate: float = 0.01):
        self.commission_rate = commission_rate  # Ejemplo: 1% por transacción

    def calculate_commission(self, transaction_value: float) -> float:
        """Calcula el costo de comisión aplicable a la orden."""
        return transaction_value * self.commission_rate

    def validate_capital(self, available_cash: float, total_cost: float) -> bool:
        """Valida la disponibilidad de capital antes de ejecutar la transacción."""
        return available_cash >= total_cost

    def validate_price_in_range(self, attempted_price: float, low: float, high: float) -> bool:
        """Verifica que el precio sea coherente con el mínimo y máximo de la jornada."""
        return low <= attempted_price <= high