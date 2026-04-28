from typing import List, Dict
from datetime import date, datetime

# Importaciones de la arquitectura de dominio
from models.asset import Asset
from models.stock import Stock
from models.cdt import CDT
from models.transaction import Transaction
from models.broker import Broker
from services.market_data import MarketDataService

class Portfolio:
    """
    Orquestador central del simulador. Gestiona la lógica de negocio,
    el capital y la integridad histórica de los activos.
    """
    
    def __init__(self, initial_cash: float, broker: Broker):
        self.cash_balance = initial_cash
        self.assets: Dict[str, Asset] = {}
        self.transactions: List[Transaction] = []
        self.broker = broker

    def _get_timestamp(self, tx_date: date) -> datetime:
        """
        Convierte una fecha de simulación en un objeto datetime completo.
        Vital para que la línea de tiempo del gráfico no sea un solo punto.
        """
        if tx_date:
            return datetime.combine(tx_date, datetime.min.time())
        return datetime.now()

    def to_dict(self) -> dict:
        """Serializa el estado para persistencia en JSON."""
        return {
            "cash_balance": self.cash_balance,
            "transactions": [
                {**vars(tx), "timestamp": tx.timestamp.isoformat()} 
                for tx in self.transactions
            ],
            "assets": {
                symbol: {
                    "type": asset.__class__.__name__,
                    "data": {
                        **vars(asset),
                        "purchase_date": asset.purchase_date.isoformat() 
                        if hasattr(asset, 'purchase_date') else None
                    }
                } for symbol, asset in self.assets.items()
            }
        }

    @classmethod
    def from_dict(cls, data: dict, broker: Broker):
        """Reconstruye el portafolio manejando evolución de esquemas (ticker vs symbol)."""
        portfolio = cls(data.get("cash_balance", 0.0), broker)
        
        for tx_data in data.get("transactions", []):
            ts_str = tx_data.get('timestamp')
            ts = datetime.fromisoformat(ts_str) if ts_str else datetime.now()
            
            tx = Transaction(
                tx_data['tx_type'], 
                tx_data['asset_symbol'], 
                tx_data['price'], 
                tx_data['quantity'], 
                tx_data['commission'],
                timestamp=ts
            )
            portfolio.transactions.append(tx)
            
        for symbol, info in data.get("assets", {}).items():
            type_name = info.get("type")
            d = info.get("data", {})
            
            p_date_str = d.get('purchase_date')
            p_date = date.fromisoformat(p_date_str) if p_date_str else date.today()
            
            if type_name == "Stock":
                # Resolución de compatibilidad: busca 'symbol' o 'ticker'
                t_val = d.get('symbol', d.get('ticker', symbol))
                asset = Stock(t_val, d.get('quantity', 0.0), d.get('purchase_price', 0.0), p_date)
                asset.dividends_received = d.get('dividends_received', 0.0)
            elif type_name == "CDT":
                c_val = d.get('symbol', symbol)
                asset = CDT(c_val, d.get('purchase_price', 0.0), d.get('rate_ea', 0.0), d.get('term_days', 0), p_date)
                asset.accrued_interest = d.get('accrued_interest', 0.0)
            else: continue
            
            portfolio.assets[symbol] = asset
            
        return portfolio

    def buy_stock(self, ticker: str, quantity: float, attempted_price: float, tx_date: date = None) -> bool:
        """Compra acciones validando fondos, rangos y calendario bursátil."""
        fecha_operacion = tx_date or date.today()
        
        # 1. Nueva Regla: Bloqueo de Fines de Semana
        if fecha_operacion.weekday() >= 5:
            raise ValueError(f"Operación rechazada: El mercado bursátil está cerrado los fines de semana ({fecha_operacion}).")

        # Obtenemos datos según la fecha de la transacción para validar el rango histórico
        m_data = MarketDataService.get_market_data_for_date(ticker, tx_date or date.today())
        
        if not m_data:
            raise ValueError(f"No hay datos de mercado disponibles para {ticker} en la fecha seleccionada.")

        if not self.broker.validate_price_in_range(attempted_price, m_data['low'], m_data['high']):
            raise ValueError(f"Precio ${attempted_price} fuera de rango (${m_data['low']} - ${m_data['high']}).")

        cost_bruto = attempted_price * quantity
        comm = self.broker.calculate_commission(cost_bruto)
        total = cost_bruto + comm

        if not self.broker.validate_capital(self.cash_balance, total):
            raise ValueError(f"Saldo insuficiente. Requieres ${total:,.2f} y tienes ${self.cash_balance:,.2f}.")

        self.cash_balance -= total
        
        if ticker in self.assets:
            # Promedio ponderado para nuevos lotes
            a = self.assets[ticker]
            new_qty = a.quantity + quantity
            a.purchase_price = ((a.quantity * a.purchase_price) + (quantity * attempted_price)) / new_qty
            a.quantity = new_qty
        else:
            self.assets[ticker] = Stock(ticker, quantity, attempted_price, tx_date or date.today())
            
        self.transactions.append(Transaction("BUY", ticker, attempted_price, quantity, comm, self._get_timestamp(tx_date)))
        return True

    def sell_stock(self, ticker: str, quantity: float, attempted_price: float, m_low: float, m_high: float, tx_date: date = None) -> bool:
        """Vende acciones validando existencia, rangos y calendario bursátil."""
        fecha_operacion = tx_date or date.today()
        
        # 1. Nueva Regla: Bloqueo de Fines de Semana
        if fecha_operacion.weekday() >= 5:
            raise ValueError(f"Operación rechazada: El mercado bursátil está cerrado los fines de semana ({fecha_operacion}).")

        if ticker not in self.assets or not isinstance(self.assets[ticker], Stock):
            raise ValueError(f"No posees {ticker} en tu inventario.")
            
        asset = self.assets[ticker]
        if quantity > asset.quantity:
            raise ValueError(f"Solo tienes {asset.quantity} unidades de {ticker}.")

        if not self.broker.validate_price_in_range(attempted_price, m_low, m_high):
            raise ValueError(f"Precio ${attempted_price} fuera de rango de mercado (${m_low} - ${m_high}).")

        bruto = attempted_price * quantity
        comm = self.broker.calculate_commission(bruto)
        
        self.cash_balance += (bruto - comm)
        asset.quantity -= quantity

        if asset.quantity <= 0: del self.assets[ticker]

        self.transactions.append(Transaction("SELL", ticker, attempted_price, quantity, comm, self._get_timestamp(tx_date)))
        return True
    
    def open_cdt(self, principal: float, rate_ea: float, term_days: int, start_date: date) -> bool:
        """Apertura de CDT con validación de capital."""
        if not self.broker.validate_capital(self.cash_balance, principal):
            raise ValueError(f"Faltan ${principal - self.cash_balance:,.2f} para abrir este CDT.")
            
        self.cash_balance -= principal
        s = f"CDT-{start_date.strftime('%Y%m%d')}-{term_days}D"
        
        self.assets[s] = CDT(s, principal, rate_ea, term_days, start_date)
        self.transactions.append(Transaction("OPEN_CDT", s, principal, 1, 0.0, self._get_timestamp(start_date)))
        return True