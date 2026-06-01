import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import engine, Base
from .routers import posts, styles
from .config import settings

# 1. Crear las tablas de la base de datos automáticamente al arrancar el servidor
# Esto asegura que si estás levantando el entorno por primera vez, las tablas core 
# se creen de inmediato en PostgreSQL sin requerir configuraciones adicionales.
try:
    print("[DB] Creando esquemas de tablas relacionales en la base de datos si no existen...")
    Base.metadata.create_all(bind=engine)
    print("[DB] Tablas inicializadas exitosamente.")
except Exception as e:
    print(f"[DB] ⚠️ No se pudo realizar la auto-creación de tablas: {str(e)}.")
    print("[DB] Si estás usando docker-compose, esto es normal mientras la BD termina de iniciar.")

# 2. Inicializar aplicación FastAPI
app = FastAPI(
    title="👗 OUTFITER Core API",
    description="Servicio Backend Core de la red social de moda OUTFITER. Sprint 1 (Cimientos e Ingesta de Imágenes).",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/api/v1/openapi.json"
)

# 3. Configurar CORS (Cross-Origin Resource Sharing)
# Permite que la aplicación Flutter/React Native consuma la API desde emuladores móviles,
# dispositivos físicos de prueba y navegadores web sin bloqueos de seguridad de red.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite cualquier origen para desarrollo. En prod se restringe a dominios oficiales.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Servir archivos estáticos locales
# Esto permite que la carpeta 'static' exponga los archivos subidos mediante el S3 Mock local
# para que el emulador móvil de Flutter pueda renderizar las imágenes cargadas.
os.makedirs("static/uploads/temp", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# 5. Registrar Routers de la API bajo el prefijo de versionamiento v1
app.include_router(posts.router, prefix="/api/v1")
app.include_router(styles.router, prefix="/api/v1")

@app.get("/")
def read_root():
    """
    Ruta raíz de verificación de salud (Health Check).
    """
    return {
        "status": "healthy",
        "service": "OUTFITER Core API",
        "version": "1.0.0",
        "environment": settings.ENV,
        "s3_mode": "MOCK (Local)" if settings.AWS_ACCESS_KEY_ID == "mock_access_key" else "AWS S3 (Real)"
    }
