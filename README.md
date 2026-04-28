# 📈 Simulador de Portafolio de Inversión (OOP & Market Backtesting)

Este proyecto es un simulador financiero interactivo construido en Python. Implementa una arquitectura estricta Orientada a Objetos (OOP) para gestionar un portafolio de inversiones, calcular rentabilidades y ejecutar operaciones contra datos reales del mercado (vía Yahoo Finance) evitando sesgos de validación (*Data Leakage*).

## 🏗️ Arquitectura del Sistema

El sistema separa la lógica de negocio de la interfaz gráfica, asegurando un entorno altamente testeable:

* **Modelos Base (`models/`):** Clases polimórficas (`Asset`, `Stock`, `CDT`) que encapsulan la lógica matemática de los activos. El orquestador `Portfolio` maneja el estado global.
* **Servicios (`services/`):** * `MarketDataService`: Conexión resiliente a Yahoo Finance con manejo de caídas y *lookback* de días hábiles.
    * `StorageService`: Persistencia local en formato JSON con compatibilidad evolutiva (*Schema Evolution*).
* **Interfaz (`ui/`):** Dashboard interactivo construido con Streamlit para la visualización de series de tiempo y composición con Plotly.
```mermaid
    classDiagram
        %% ---- Modelos de Dominio (Polimorfismo) ----
        class Asset {
            <<abstract>>
            +String symbol
            +float quantity
            +float purchase_price
            +date purchase_date
            +current_value(observation_date)* float
        }

        class Stock {
            +float dividends_received
            +current_value(observation_date, market_price) float
        }

        class CDT {
            +float rate_ea
            +int term_days
            +float accrued_interest
            +current_value(observation_date) float
        }

        Asset <|-- Stock
        Asset <|-- CDT

        %% ---- Entidades Transaccionales ----
        class Transaction {
            +String tx_type
            +String asset_symbol
            +float price
            +float quantity
            +float commission
            +datetime timestamp
        }

        class Broker {
            +float commission_rate
            +calculate_commission(transaction_value) float
            +validate_capital(available_cash, total_cost) bool
            +validate_price_in_range(attempted_price, low, high) bool
        }

        %% ---- Orquestador Central ----
        class Portfolio {
            +float cash_balance
            +Dict~String, Asset~ assets
            +List~Transaction~ transactions
            +Broker broker
            -_get_timestamp(tx_date) datetime
            +to_dict() dict
            +from_dict(data, broker)$ Portfolio
            +buy_stock(ticker, quantity, attempted_price, tx_date) bool
            +sell_stock(ticker, quantity, attempted_price, market_low, market_high, tx_date) bool
            +open_cdt(principal, rate_ea, term_days, start_date) bool
        }

        Portfolio o-- Asset : contiene inventario
        Portfolio o-- Transaction : registra historial
        Portfolio o-- Broker : delega reglas

        %% ---- Capa de Servicios Externos ----
        class MarketDataService {
            <<Service>>
            +get_todays_market_data(ticker)$ Dict
            +get_market_data_for_date(ticker, target_date)$ Dict
            +get_bulk_market_data(tickers, target_date)$ Dict
        }

        class StorageService {
            <<Service>>
            +String FILE_PATH
            +save_state(state_dict)$ bool
            +load_state()$ Dict
        }
        
        %% ---- Relaciones de Dependencia ----
        Portfolio ..> MarketDataService : extrae datos (OHLC)
        Portfolio ..> StorageService : serialización
```
## 🚀 Guía de Ejecución Rápida (Docker)

El proyecto está contenerizado para garantizar su reproducibilidad sin conflictos de dependencias locales.

1. **Construir y levantar el contenedor:**
   ```bash
   docker-compose up --build -d
   ```
2. **Acceder al Dashboard:**
   Abre tu navegador y dirígete a: `http://localhost:8501`

3. **Detener la aplicación:**
   ```bash
   docker-compose down
   ```

## 🧪 Pruebas Unitarias y Casos Borde (Edge Cases)

El sistema incluye una suite de pruebas construida con `pytest` y `unittest.mock` para validar la matemática interna aislada de internet. Las pruebas validan fondos insuficientes, violaciones al rango de precios (OHLC), ventas en corto y días cerrados.

Para ejecutar los tests dentro del entorno de Docker:
```bash
docker-compose exec simulador_portafolio python -m pytest tests/ -v -s
```

## 🧹 Limpiar el Estado
Si deseas reiniciar la simulación y volver a los $10,000,000 iniciales, simplemente elimina el archivo de persistencia local antes de reiniciar el contenedor:
```bash
rm data/portfolio_state.json
```
