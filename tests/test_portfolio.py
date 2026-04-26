import pytest
from unittest.mock import patch
from datetime import date

from models.portfolio import Portfolio
from models.broker import Broker
from models.stock import Stock

# --- Configuración Base (Fixtures) ---
@pytest.fixture
def portfolio_base():
    """Crea un portafolio fresco con $10,000 para cada prueba."""
    broker = Broker(commission_rate=0.01) # 1% de comisión
    return Portfolio(initial_cash=10000.0, broker=broker)

@pytest.fixture
def portfolio_con_acciones(portfolio_base):
    """Crea un portafolio que ya tiene 10 acciones de AAPL."""
    portfolio_base.assets["AAPL"] = Stock(
        ticker="AAPL", 
        quantity=10.0, 
        purchase_price=150.0, 
        purchase_date=date(2024, 1, 1)
    )
    return portfolio_base


# --- PRUEBAS DE CASOS LÍMITE (EDGE CASES) ---

@patch('models.portfolio.MarketDataService.get_todays_market_data')
def test_compra_fondos_insuficientes(mock_market_data, portfolio_base):
    """Prueba el rechazo al intentar comprar más de lo que el capital permite."""
    mock_market_data.return_value = {'low': 190.0, 'high': 210.0, 'close': 200.0}
    
    # Validamos que el bloque de código lance un ValueError con un mensaje específico
    with pytest.raises(ValueError, match="Capital insuficiente"):
        portfolio_base.buy_stock("AAPL", quantity=100.0, attempted_price=200.0)
    
    # El dinero no debió descontarse porque la excepción abortó la transacción
    assert portfolio_base.cash_balance == 10000.0

@patch('models.portfolio.MarketDataService.get_todays_market_data')
def test_compra_fuera_de_rango(mock_market_data, portfolio_base):
    """Prueba el rechazo si el precio objetivo es menor al mínimo histórico."""
    mock_market_data.return_value = {'low': 145.0, 'high': 155.0, 'close': 150.0}
    
    with pytest.raises(ValueError, match="fuera del rango"):
        portfolio_base.buy_stock("AAPL", quantity=10.0, attempted_price=140.0)

def test_venta_en_corto_rechazada(portfolio_base):
    """Prueba que el sistema bloquee la venta de activos que no existen."""
    with pytest.raises(ValueError, match="No puedes vender MSFT"):
        portfolio_base.sell_stock("MSFT", quantity=5.0, attempted_price=300.0, market_low=290.0, market_high=310.0)

def test_venta_excesiva_rechazada(portfolio_con_acciones):
    """Prueba que no se puedan vender más unidades de las que se poseen."""
    with pytest.raises(ValueError, match="solo tienes 10.0"):
        portfolio_con_acciones.sell_stock("AAPL", quantity=15.0, attempted_price=160.0, market_low=150.0, market_high=170.0)

def test_venta_fuera_de_rango(portfolio_con_acciones):
    """Prueba que la venta respete los límites de mercado estipulados."""
    with pytest.raises(ValueError, match="fuera del rango"):
        portfolio_con_acciones.sell_stock("AAPL", quantity=5.0, attempted_price=200.0, market_low=150.0, market_high=170.0)

def test_venta_exitosa_flujo_completo(portfolio_con_acciones):
    """Verifica que una venta válida actualice el dinero y los activos sin lanzar errores."""
    capital_inicial = portfolio_con_acciones.cash_balance
    
    # Esta operación es válida, así que no usamos pytest.raises
    # En su lugar, validamos que devuelva True
    resultado = portfolio_con_acciones.sell_stock("AAPL", quantity=5.0, attempted_price=160.0, market_low=150.0, market_high=170.0)
    
    assert resultado is True
    assert portfolio_con_acciones.assets["AAPL"].quantity == 5.0
    assert len(portfolio_con_acciones.transactions) == 1
    
    # Verificación matemática: (5 * 160) = 800. Comisión 1% = 8. Ganancia neta = 792.
    assert portfolio_con_acciones.cash_balance == capital_inicial + 792.0