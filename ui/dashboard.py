import streamlit as st
from datetime import date
import pandas as pd
import plotly.express as px

# Importaciones de la arquitectura
from models.portfolio import Portfolio
from models.broker import Broker
from services.storage import StorageService
from services.market_data import MarketDataService
from services.returns_calculator import ReturnsCalculator
from utils.helpers import generate_history_chart

TICKERS = [
    "EC", "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", 
    "TSLA", "BTC-USD", "PFBCOLOM.CL", "ISA.CL", "NUTRESA.CL"
]

def init_session_state():
    """Inicializa el estado persistente en la memoria de la sesión."""
    if 'portfolio' not in st.session_state:
        broker = Broker(commission_rate=0.01)
        saved_data = StorageService.load_state()
        if saved_data:
            st.session_state.portfolio = Portfolio.from_dict(saved_data, broker)
        else:
            st.session_state.portfolio = Portfolio(initial_cash=10000000.0, broker=broker)

def render_trade_form():
    """Renderiza la lógica de consulta de mercado y ejecución de órdenes."""
    st.subheader("📝 Operaciones de Mercado")
    portfolio = st.session_state.portfolio

    # 1. SELECTORES DE ENTRADA (Fuera del formulario para reactividad)
    col_date, col_ticker = st.columns(2)
    with col_date:
        target_date = st.date_input("Fecha de interés", value=date.today(), max_value=date.today(), key="global_date")
    with col_ticker:
        selected_ticker = st.selectbox("Activo a consultar", TICKERS, key="global_ticker")

    # 2. BOTÓN DE CONSULTA PREVIA
    # Este botón debe estar fuera del st.form para que las métricas se actualicen al instante
    if st.button(f"🔍 Consultar Rango de {selected_ticker}"):
        with st.spinner("Consultando Yahoo Finance..."):
            data = MarketDataService.get_market_data_for_date(selected_ticker, target_date)
            if data:
                st.session_state['last_market_data'] = data
                st.session_state['last_ticker'] = selected_ticker
                st.session_state['last_date'] = target_date
            else:
                st.error("No se encontraron datos para esta fecha.")

    # Mostrar métricas si hay una consulta previa exitosa
    if 'last_market_data' in st.session_state:
        d = st.session_state['last_market_data']
        st.markdown(f"**Datos del {st.session_state['last_date']} para {st.session_state['last_ticker']}:**")
        m1, m2, m3 = st.columns(3)
        m1.metric("Mínimo", f"${d['low']:,.2f}")
        m2.metric("Cierre", f"${d['close']:,.2f}")
        m3.metric("Máximo", f"${d['high']:,.2f}")

    st.divider()

    # 3. FORMULARIO DE EJECUCIÓN (Agrupa la transacción)
    with st.form("execution_form"):
        st.markdown("### Detalles de la Orden")
        tx_type = st.radio("Acción", ["Compra", "Venta"], horizontal=True)
        quantity = st.number_input("Cantidad de unidades", min_value=1.0, step=1.0)
        attempted_price = st.number_input("Precio de ejecución ($)", min_value=0.0)
        
        submitted = st.form_submit_button("Confirmar Transacción")
        
        if submitted:
            m_data = st.session_state.get('last_market_data')
            current_ticker = st.session_state.get('last_ticker')

            if m_data and current_ticker == selected_ticker:
                # Usamos try/except para capturar las reglas de negocio
                try:
                    if tx_type == "Compra":
                        portfolio.buy_stock(selected_ticker, quantity, attempted_price, tx_date=st.session_state.get('last_date'))
                    elif tx_type == "Venta":
                        portfolio.sell_stock(selected_ticker, quantity, attempted_price, m_data['low'], m_data['high'], tx_date=st.session_state.get('last_date'))
                    
                    # Si llegamos a esta línea, ningún ValueError fue lanzado
                    StorageService.save_state(portfolio.to_dict())
                    st.success(f"✅ ¡Operación de {tx_type} completada exitosamente!")
                    st.rerun()
                    
                except ValueError as error_message:
                    # Aquí Streamlit captura el mensaje exacto de tu backend y lo muestra en rojo
                    st.error(f"❌ Transacción rechazada: {error_message}")
            else:
                st.warning("Debes consultar primero el rango de precios del activo seleccionado arriba.")

def render_dashboard():
    """Renderiza el layout principal y los componentes visuales."""
    st.set_page_config(page_title="Portfolio Simulator Pro", layout="wide", page_icon="📈")
    init_session_state()
    portfolio = st.session_state.portfolio

    st.title("📈 Simulador de Portafolio de Inversión")
    
    # KPIs Superiores
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("Liquidez (Cash)", f"${portfolio.cash_balance:,.2f}")
    kpi2.metric("Activos en Cartera", f"{len(portfolio.assets)}")
    
    net_ret = ReturnsCalculator.calculate_net_return(portfolio, date.today())
    kpi3.metric("Rentabilidad Neta", f"{net_ret:.2f}%", delta=f"{net_ret:.2f}%")

    st.divider()

    # Cuerpo del Dashboard
    col_main, col_side = st.columns([2, 1])

    with col_main:
        st.subheader("📊 Visualización de Datos")
        if not portfolio.transactions:
            st.info("Inicia una transacción para generar el historial gráfico.")
        else:
            t_history, t_alloc = st.tabs(["Línea de Tiempo", "Asignación de Activos"])
            with t_history:
                fig_line = generate_history_chart(portfolio)
                if fig_line: st.plotly_chart(fig_line, use_container_width=True)
            with t_alloc:
                if portfolio.assets:
                    pie_df = pd.DataFrame([{"Activo": s, "Valor": a.quantity * a.purchase_price} 
                                         for s, a in portfolio.assets.items()])
                    st.plotly_chart(px.pie(pie_df, values='Valor', names='Activo', hole=0.4), use_container_width=True)

    with col_side:
        render_trade_form()

if __name__ == "__main__":
    render_dashboard()