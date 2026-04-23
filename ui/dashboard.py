import streamlit as st
from models.portfolio import Portfolio
from models.broker import Broker
from services.storage import StorageService

def initialize_portfolio():
    """Inicializa el portafolio cargándolo del disco o creando uno nuevo."""
    broker = Broker(commission_rate=0.01)
    
    # 1. Intentar cargar de disco
    saved_data = StorageService.load_state()
    
    if saved_data:
        # 2. Reconstruir si existe
        portfolio = Portfolio.from_dict(saved_data, broker)
    else:
        # 3. Crear nuevo si no existe (ej. 10 millones de pesos/dólares iniciales)
        portfolio = Portfolio(initial_cash=10000000.0, broker=broker)
        
    return portfolio

# En tu función render_dashboard() o render_trade_form()
def execute_trade():
    portfolio = initialize_portfolio()
    """Renderiza el formulario de operaciones."""
    st.subheader("📝 Nueva Operación")
    
    with st.form("trade_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            # Filtro de fecha (limitado hasta hoy para evitar consultas futuras)
            target_date = st.date_input("Fecha de Operación", max_value=date.today())
            
        with col2:
            # Filtro de acción
            selected_ticker = st.selectbox("Activo (Ticker)", TICKERS)
            
        # Controles adicionales necesarios para la transacción
        tx_type = st.radio("Tipo de Orden", ["Compra", "Venta"], horizontal=True)
        quantity = st.number_input("Cantidad", min_value=0.01, step=1.0)
        
        # Botón para ejecutar
        submitted = st.form_submit_button("Consultar y Ejecutar")
        
        if submitted:
            st.info(f"Consultando mercado para {selected_ticker} en la fecha {target_date}...")
            
            # Conectamos con el backend
            market_data = MarketDataService.get_market_data_for_date(selected_ticker, target_date)
            
            if market_data:
                st.success(f"Datos obtenidos: Cierre ${market_data['close']:.2f} | Mín ${market_data['low']:.2f} | Máx ${market_data['high']:.2f}")
                # Aquí iría el llamado a portfolio.buy_stock() o sell_stock()
            else:
                st.error("No hay datos de mercado para esta fecha (puede ser fin de semana o festivo).")