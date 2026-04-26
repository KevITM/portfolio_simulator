# ==========================================
# ETAPA 1: Builder (Entorno de compilación)
# ==========================================
FROM python:3.11-slim as builder

# Configuramos variables de entorno para no generar archivos basura
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Instalamos herramientas de compilación del SO por si alguna librería las necesita
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential gcc && \
    rm -rf /var/lib/apt/lists/*

# Creamos un entorno virtual. Esto nos permite aislar las librerías instaladas
# para luego copiarlas limpiamente sin arrastrar basura del sistema operativo.
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
# Instalamos sin usar caché para ahorrar espacio en disco
RUN pip install --no-cache-dir -r requirements.txt

# ==========================================
# ETAPA 2: Producción (Imagen final)
# ==========================================
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Magia de optimización: Solo copiamos el entorno virtual ya compilado de la Etapa 1.
# Dejamos atrás los compiladores de C++ (build-essential, gcc) que pesan cientos de MBs.
COPY --from=builder /opt/venv /opt/venv

# Copiamos el código fuente de nuestra aplicación
COPY . .

EXPOSE 8501

# Ejecutamos pasando por nuestro archivo principal centralizado
CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0"]