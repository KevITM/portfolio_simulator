from typing import List
from .asset import Asset
from .transaction import Transaction


class Portfolio:
    def __init__(self):
        self.assets: List[Asset] = []
        self.transactions: List[Transaction] = []

    def add_asset(self, asset: Asset):
        self.assets.append(asset)

    def add_transaction(self, transaction: Transaction):
        self.transactions.append(transaction)

    def total_value(self, market_prices: dict) -> float:
        return sum(asset.current_value(market_prices.get(asset.symbol, asset.purchase_price)) for asset in self.assets)
