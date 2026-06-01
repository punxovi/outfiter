import uuid
import logging
import boto3
from botocore.exceptions import ClientError
from ..config import settings

logger = logging.getLogger("outfiter.s3_service")

class S3Service:
    def __init__(self):
        self.bucket_name = settings.S3_BUCKET_NAME
        self.is_mocked = (
            settings.AWS_ACCESS_KEY_ID == "mock_access_key" or 
            settings.AWS_SECRET_ACCESS_KEY == "mock_secret_key" or
            not settings.AWS_ACCESS_KEY_ID or 
            not settings.AWS_SECRET_ACCESS_KEY
        )

        if self.is_mocked:
            logger.info("⚠️ Configuración de AWS S3 ausente o en modo de prueba. Utilizando MOCK S3 local.")
            self.client = None
        else:
            try:
                self.client = boto3.client(
                    "s3",
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION
                )
                logger.info("✅ Conexión con AWS S3 establecida con éxito en la región %s.", settings.AWS_REGION)
            except Exception as e:
                logger.error("❌ Error al iniciar el cliente de AWS S3: %s. Cambiando a MOCK S3 local.", str(e))
                self.is_mocked = True
                self.client = None

    def generate_presigned_upload_url(self, filename: str, content_type: str, expires_in: int = 600):
        """
        Genera una URL pre-firmada segura (HTTP PUT) para cargar directamente un archivo.
        Si está en modo local sin AWS, retorna una URL simulada apuntando al backend local.
        """
        # Generar un nombre único de archivo para evitar colisiones en S3
        unique_id = uuid.uuid4()
        extension = filename.split(".")[-1] if "." in filename else "jpg"
        s3_key = f"temp/{unique_id}.{extension}"

        if self.is_mocked:
            # En modo simulado, el upload_url apunta a nuestro propio endpoint del backend
            # Retorna una URL local que punxovi puede utilizar exactamente igual que la de S3 (HTTP PUT)
            # En producción, 'localhost:8000' cambiaría según la configuración del servidor.
            mock_url = f"http://localhost:8000/api/v1/posts/mock-upload/{s3_key}"
            logger.info("[MOCK S3] Generando URL simulada de carga: %s", mock_url)
            return {
                "upload_url": mock_url,
                "s3_key": s3_key,
                "expires_in_seconds": expires_in
            }

        try:
            # Generar URL de carga directa (HTTP PUT)
            # El cliente móvil debe hacer una petición HTTP PUT con el binario y el Content-Type correcto
            url = self.client.generate_presigned_url(
                ClientMethod="put_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": s3_key,
                    "ContentType": content_type
                },
                ExpiresIn=expires_in
            )
            logger.info("🚀 Generada Presigned URL real de S3 para el key: %s", s3_key)
            return {
                "upload_url": url,
                "s3_key": s3_key,
                "expires_in_seconds": expires_in
            }
        except ClientError as e:
            logger.error("❌ Error de AWS S3 al generar la presigned URL: %s", e)
            # Fallback a local simulado en caso de error
            return {
                "upload_url": f"http://localhost:8000/api/v1/posts/mock-upload/{s3_key}",
                "s3_key": s3_key,
                "expires_in_seconds": expires_in
            }

# Instancia única del servicio
s3_service = S3Service()
