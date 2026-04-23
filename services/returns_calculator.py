from datetime import date
from services.market_data import MarketDataService

class ReturnsCalculator:
    
    @staticmethod
    def calculate_net_return(portfolio, observation_date: date) -> float:
        total_invested = 0.0
        current_total_value = 0.0

        for symbol, asset in portfolio.assets.items():
            invested = asset.purchase_price * asset.quantity
            total_invested += invested
            
            # Polimorfismo en acción:
            if asset.__class__.__name__ == "Stock":
                # Idealmente, esto se optimiza descargando todos los tickers de un solo golpe
                market_data = MarketDataService.get_market_data_for_date(symbol, observation_date)
                price = market_data['close'] if market_data else asset.purchase_price
                current_total_value += asset.current_value(observation_date, price)
            else:
                # CDT o Bonos se calculan solos
                current_total_value += asset.current_value(observation_date)

        total_commissions = sum(tx.commission for tx in portfolio.transactions)

        if total_invested == 0:
            return 0.0

        net_profit = (current_total_value - total_invested) - total_commissions
        return (net_profit / total_invested) * 100