import streamlit as st
from datetime import date
import pandas as pd

# Importaciones de tu arquitectura
from models.portfolio import Portfolio
from models.broker import Broker
from services.storage import StorageService
from services.market_data import MarketDataService
# from services.returns_calculator import ReturnsCalculator # Descomentar cuando esté listo

TICKERS = [
    "EC", "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", 
    "TSLA", "BTC-USD", "PFBCOLOM.CL", "ISA.CL", "NUTRESA.CL"
]

def init_session_state():
    """
    Inicializa el portafolio en la sesión de Streamlit. 
    Esto evita leer el disco cada vez que el usuario hace un clic.
    """
    if 'portfolio' not in st.session_state:
        broker = Broker(commission_rate=0.01) # 1% de comisión según tu plan
        saved_data = StorageService.load_state()
        
        if saved_data:
            # Reconstruimos desde el JSON
            st.session_state.portfolio = Portfolio.from_dict(saved_data, broker)
        else:
            # Creamos uno nuevo con un capital inicial base
            st.session_state.portfolio = Portfolio(initial_cash=10000000.0, broker=broker)

def render_trade_form():
    """Renderiza el formulario de operaciones y maneja su lógica."""
    st.subheader("📝 Nueva Operación")
    
    # Obtenemos la referencia en memoria del portafolio actual
    portfolio = st.session_state.portfolio

    with st.form("trade_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            target_date = st.date_input("Fecha", max_value=date.today())
            
        with col2:
            selected_ticker = st.selectbox("Activo", TICKERS)
            
        tx_type = st.radio("Tipo de Orden", ["Compra", "Venta"], horizontal=True)
        quantity = st.number_input("Cantidad a transar", min_value=1.0, step=1.0)
        attempted_price = st.number_input("Precio objetivo", min_value=0.0, help="Debe estar entre el min/max del día.")
        
        submitted = st.form_submit_button("Consultar y Ejecutar")
        
        if submitted:
            st.info(f"Consultando mercado para {selected_ticker}...")
            market_data = MarketDataService.get_market_data_for_date(selected_ticker, target_date)
            
            if market_data:
                st.success(f"Cierre: ${market_data['close']:.2f} | Mín: ${market_data['low']:.2f} | Máx: ${market_data['high']:.2f}")
                
                if tx_type == "Compra":
                    # Intentamos ejecutar la lógica de negocio
                    if portfolio.buy_stock(selected_ticker, quantity, attempted_price):
                        # Si fue exitoso, persistimos en disco
                        StorageService.save_state(portfolio.to_dict())
                        st.success("Transacción registrada con éxito.")
                        st.rerun() # Fuerza la recarga de la página para actualizar los KPIs
                    else:
                        st.error("Rechazada: Verifica el rango de precio o tus fondos disponibles.")
                else:
                    st.warning("La lógica de venta aún no está implementada en el modelo.")
            else:
                st.error("No hay datos de mercado para esta fecha (mercado cerrado).")

def render_dashboard():
    """Punto de entrada principal de la interfaz."""
    st.set_page_config(page_title="Simulador de Portafolio", layout="wide")
    
    # 1. Cargar estado en memoria
    init_session_state()
    portfolio = st.session_state.portfolio

    # 2. Renderizar Encabezado
    st.title("📈 Simulador de Portafolio de Inversión")
    st.markdown("Gestión y monitoreo de rentabilidad de activos financieros.")

    # 3. Renderizar KPIs (Indicadores Clave)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Efectivo Disponible", value=f"${portfolio.cash_balance:,.2f}")
    with col2:
        st.metric(label="Operaciones Realizadas", value=f"{len(portfolio.transactions)}")
    with col3:
        st.metric(label="Rentabilidad Neta", value="Pendiente") # Se conectará a ReturnsCalculator

    st.divider()

    # 4. Renderizar Cuerpo Principal
    chart_col, tx_col = st.columns([2, 1])

    with chart_col:
        st.subheader("Evolución del Portafolio")
        st.info("Aquí inyectaremos los gráficos de Matplotlib o st.line_chart()")
        
        # Opcional: Mostrar tabla del historial temporalmente para depuración
        if portfolio.transactions:
            st.subheader("Historial de Transacciones")
            tx_data = [{
                "Fecha": t.timestamp.strftime("%Y-%m-%d %H:%M"),
                "Tipo": t.tx_type, 
                "Activo": t.asset_symbol, 
                "Cant.": t.quantity, 
                "Precio": f"${t.price:,.2f}", 
                "Comisión": f"${t.commission:,.2f}"
            } for t in portfolio.transactions]
            st.dataframe(pd.DataFrame(tx_data), use_container_width=True)

    with tx_col:
        render_trade_form()

if __name__ == "__main__":
    render_dashboard()