class ReturnsCalculator:
    """Servicio dedicado a calcular las métricas de rendimiento del portafolio."""

    @staticmethod
    def calculate_net_return(portfolio) -> float:
        """
        Calcula la rentabilidad neta porcentual del portafolio considerando 
        el valor actual de los activos, los dividendos y las comisiones pagadas.
        """
        total_invested = 0.0
        current_total_value = 0.0
        total_dividends = 0.0

        for asset in portfolio.assets.values():
            total_invested += asset.purchase_price * asset.quantity
            current_total_value += asset.current_value()
            
            if hasattr(asset, 'dividends_received'):
                total_dividends += asset.dividends_received

        total_commissions = sum(tx.commission for tx in portfolio.transactions)

        if total_invested == 0:
            return 0.0

a        net_profit = (current_total_value - total_invested) + total_dividends - total_commissions
        net_return_percentage = (net_profit / total_invested) * 100

        return net_return_percentage