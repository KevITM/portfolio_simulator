import pandas as pd
import plotly.express as px
from datetime import date

def generate_history_chart(portfolio, initial_capital: float = 10000000.0):
    """
    Reconstruye la evolución de la liquidez del portafolio a partir del 
    historial de transacciones usando operaciones vectorizadas. [cite: 7]
    """
    if not portfolio.transactions:
        return None

    # 1. Extracción de eventos a una estructura tabular (DataFrame)
    # Convertimos cada transacción en un impacto financiero inmediato
    data = []
    for tx in portfolio.transactions:
        # Impacto en efectivo: 
        # Compras y aperturas de CDT restan liquidez; las ventas la suman.
        if tx.tx_type in ['BUY', 'OPEN_CDT']:
            cash_impact = -((tx.price * tx.quantity) + tx.commission)
        elif tx.tx_type == 'SELL':
            cash_impact = (tx.price * tx.quantity) - tx.commission
        else:
            cash_impact = 0
        
        data.append({
            "Fecha": tx.timestamp.date(),
            "Impacto_Efectivo": cash_impact
        })
        
    df_tx = pd.DataFrame(data)
    
    # 2. Agrupación diaria
    # Consolidamos múltiples operaciones que ocurran en un mismo día
    df_daily = df_tx.groupby("Fecha").agg({"Impacto_Efectivo": "sum"}).reset_index()
    
    # 3. Cálculo de la Suma Acumulada (Cumulative Sum)
    # Este es el paso clave para convertir cambios individuales en una línea de tiempo
    df_daily = df_daily.sort_values("Fecha")
    df_daily["Balance_Efectivo"] = initial_capital + df_daily["Impacto_Efectivo"].cumsum()
    
    # 4. Generación del gráfico interactivo con Plotly
    # Cumplimos con el requisito de visualización histórica [cite: 7]
    fig = px.line(
        df_daily, 
        x="Fecha", 
        y="Balance_Efectivo",
        title="Evolución de la Liquidez en el Tiempo",
        markers=True,
        template="plotly_white"
    )
    
    # Estilización profesional del eje Y
    fig.update_layout(
        yaxis_tickprefix='$', 
        yaxis_title="Efectivo Disponible",
        xaxis_title="Fecha de la Jornada"
    )
    
    return fig

def format_currency(value: float) -> str:
    """Función utilitaria para dar formato consistente a los valores monetarios."""
    return f"${value:,.2f}"