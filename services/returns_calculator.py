from datetime import date
from services.market_data import MarketDataService

class ReturnsCalculator:
    """
    Servicio analítico para calcular las métricas de rendimiento del portafolio.
    Implementa procesamiento por lotes (batching) para optimizar la latencia de red.
    """
    
    @staticmethod
    def calculate_net_return(portfolio, observation_date: date) -> float:
        """
        Calcula la Rentabilidad Neta Porcentual (ROI) consolidando el valor 
        estocástico de las acciones, el valor determinista de la renta fija 
        y los costos de fricción (comisiones).
        """
        # Si el portafolio está completamente vacío (sin activos ni historia)
        if not portfolio.assets and not portfolio.transactions:
            return 0.0

        total_invested = 0.0
        current_total_value = 0.0
        
        # 1. Preparación del Batch de Renta Variable
        # Extraemos solo los símbolos de las acciones para hacer una consulta vectorizada
        stock_tickers = [symbol for symbol, asset in portfolio.assets.items() if asset.__class__.__name__ == "Stock"]
        
        # Descargamos la matriz de precios en una sola operación de red
        market_prices = MarketDataService.get_bulk_market_data(stock_tickers, observation_date)

        # 2. Evaluación del Valor Actual (Mark-to-Market)
        for symbol, asset in portfolio.assets.items():
            # Capital inmovilizado en este activo
            invested = asset.purchase_price * asset.quantity
            total_invested += invested
            
            # Resolución polimórfica según la naturaleza del activo
            if asset.__class__.__name__ == "Stock":
                # Si el mercado estaba cerrado ese día (ej. fin de semana), 
                # usamos el precio de compra como 'fallback' para no distorsionar el cálculo.
                current_price = market_prices.get(symbol, {}).get("close", asset.purchase_price)
                
                # Valor actual = (Precio * Cantidad) + Dividendos acumulados
                asset_current_val = (asset.quantity * current_price) + getattr(asset, 'dividends_received', 0.0)
                current_total_value += asset_current_val
                
            elif asset.__class__.__name__ == "CDT":
                # La renta fija liquida sus intereses matemáticamente según la fecha de observación
                current_total_value += asset.current_value(observation_date)

        # 3. Sumar el costo de fricción del bróker
        total_commissions = sum(tx.commission for tx in portfolio.transactions)

        # 4. Cálculo final de la Rentabilidad Neta
        if total_invested == 0:
            # Caso borde: El usuario vendió absolutamente todos sus activos hoy.
            # El capital invertido activo es 0. Para evitar división por cero, 
            # en un MVP retornamos 0. (En sistemas avanzados se usaría la TIR).
            return 0.0

        # Fórmula: (Valor Final - Valor Inicial) - Costos / Valor Inicial
        net_profit = (current_total_value - total_invested) - total_commissions
        net_return_percentage = (net_profit / total_invested) * 100.0

        return net_return_percentage