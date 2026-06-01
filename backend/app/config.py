import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    # Base de Datos
    DATABASE_URL: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/outfiter",
        description="URL de conexión a la base de datos PostgreSQL"
    )

    # Configuración de AWS S3 para Ingesta y Assets Públicos
    AWS_ACCESS_KEY_ID: str = Field(default="mock_access_key", description="ID de Clave de Acceso de AWS")
    AWS_SECRET_ACCESS_KEY: str = Field(default="mock_secret_key", description="Clave Secreta de Acceso de AWS")
    AWS_REGION: str = Field(default="us-east-1", description="Región del Bucket de S3")
    
    # Nombre del Bucket de S3
    S3_BUCKET_NAME: str = Field(default="outfiter-app-bucket", description="Bucket de S3 para posts de outfits")

    # Seguridad / JWT (Preparado para Auth)
    JWT_SECRET_KEY: str = Field(default="super_secret_outfiter_jwt_key_development_only", description="Llave secreta para JWT tokens")
    JWT_ALGORITHM: str = Field(default="HS256", description="Algoritmo de encriptación para JWT")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=1440, description="Tiempo de expiración de token de acceso en minutos (24h)")

    # Entorno
    ENV: str = Field(default="development", description="Entorno de ejecución: development, staging, production")

    # Configurar para leer de archivo .env
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

# Instancia global de settings
settings = Settings()
