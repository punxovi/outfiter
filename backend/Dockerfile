# ============================================================================
# Stage 1: Compilar e instalar dependencias (Builder Stage)
# ============================================================================
FROM python:3.11-slim AS builder

WORKDIR /app

# Instalar dependencias del sistema requeridas para compilar ciertas librerías de Python (ej. psycopg2, bcrypt)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivo de requerimientos e instalar dependencias compilándolas en formato wheel
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt


# ============================================================================
# Stage 2: Capa de ejecución ligera (Runner Stage)
# ============================================================================
FROM python:3.11-slim AS runner

WORKDIR /app

# Instalar libpq para conectarse a PostgreSQL
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Copiar las librerías instaladas desde el builder stage
COPY --from=builder /root/.local /root/.local
COPY --from=builder /app /app

# Asegurar que los binarios locales instalados por pip estén en el PATH
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

# Copiar el código fuente de la aplicación
COPY .env .env.example ./
COPY app ./app

# Exponer el puerto por defecto de FastAPI
EXPOSE 8000

# Arrancar el servidor Uvicorn apuntando a main:app
# Se expone en 0.0.0.0 para poder ser consumido externamente del contenedor.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
