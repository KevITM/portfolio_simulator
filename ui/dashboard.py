import streamlit as st
from models.portfolio import Portfolio


def run_dashboard(portfolio: Portfolio):
    st.title("Portfolio Simulator")
    st.write("Bienvenido al simulador de portafolios.")
    st.sidebar.title("Navegación")
    st.sidebar.write("Opciones de análisis y visualización")
