from .transaction import Transaction


class Broker:
    def __init__(self, commission_rate: float = 0.001):
        self.commission_rate = commission_rate

    def calculate_commission(self, transaction: Transaction) -> float:
        return abs(transaction.total()) * self.commission_rate

    def validate_transaction(self, transaction: Transaction) -> bool:
        return transaction.quantity > 0 and transaction.price >= 0
