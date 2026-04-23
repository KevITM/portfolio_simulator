import streamlit as st
import pandas as pd

def render_dashboard():
    st.set_page_config(page_title="Simulador de Portafolio", layout="wide")
    
    st.title("📈 Simulador de Portafolio de Inversión")
    st.markdown("Gestión y monitoreo de rentabilidad de activos de renta fija y variable.")

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="Balance de Efectivo", value="$10,000.00") # Valores mockeados por ahora
    with col2:
        st.metric(label="Valor del Portafolio", value="$15,200.00")
    with col3:
        st.metric(label="Rentabilidad Neta", value="5.2%", delta="0.5%")

    st.divider()

    chart_col, tx_col = st.columns([2, 1])

    with chart_col:
        st.subheader("Evolución Histórica")
        st.info("Espacio para el gráfico de líneas (Evolución del portafolio)")

    with tx_col:
        st.subheader("Operaciones")
        st.info("Formularios de compra y venta")

if __name__ == "__main__":
    render_dashboard()