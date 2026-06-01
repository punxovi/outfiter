from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from .config import settings

# Crear motor de base de datos relacional de SQLAlchemy
# pool_pre_ping=True verifica si la conexión está viva antes de usarla, evitando cuellos de botella
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Fabrica de sesiones para transacciones individuales de base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base declarativa para herencia de modelos ORM
Base = declarative_base()

def get_db():
    """
    Generador de sesión de base de datos (Database Dependency).
    Se inyecta en los endpoints de FastAPI y garantiza que la conexión
    se cierre automáticamente al finalizar la petición HTTP.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
