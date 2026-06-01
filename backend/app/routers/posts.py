import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from .. import models, schemas
from ..services.s3_service import s3_service
from ..config import settings

router = APIRouter(
    prefix="/posts",
    tags=["Posts / Publicaciones"]
)

# Directorios locales para almacenar archivos en desarrollo local (Mock S3)
UPLOAD_DIR = "static/uploads"
TEMP_DIR = os.path.join(UPLOAD_DIR, "temp")
PUBLIC_POSTS_DIR = os.path.join(UPLOAD_DIR, "public", "posts")

# Asegurar que existan los directorios de almacenamiento local para el Mock S3
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(PUBLIC_POSTS_DIR, exist_ok=True)


@router.post("/upload-url", response_model=schemas.PostUploadUrlResponse)
def request_upload_url(payload: schemas.PostUploadUrlRequest):
    """
    1. Genera una URL pre-firmada (Presigned URL) de AWS S3 para subida directa desde la app móvil.
    Si las credenciales de AWS no están cargadas, genera un endpoint de Mock S3 en nuestro servidor local.
    """
    url_details = s3_service.generate_presigned_upload_url(
        filename=payload.filename,
        content_type=payload.content_type
    )
    return url_details


@router.put("/mock-upload/temp/{filename}")
async def handle_mock_s3_upload(filename: str, request: Request):
    """
    2. Endpoint del MOCK S3 (Desarrollo Local). Recibe la imagen binaria mediante HTTP PUT
    y la guarda en el sistema de archivos local para simular la carga directa de AWS S3.
    """
    # Leer el flujo binario directo de la petición (PUT raw body)
    body_content = await request.body()
    
    if not body_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El cuerpo de la petición está vacío. Debe contener el archivo binario."
        )

    file_path = os.path.join(TEMP_DIR, filename)
    try:
        with open(file_path, "wb") as f:
            f.write(body_content)
        print(f"[MOCK S3] Archivo recibido y guardado localmente en: {file_path} ({len(body_content)} bytes)")
        return Response(status_code=status.HTTP_200_OK)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"No se pudo guardar el archivo localmente: {str(e)}"
        )


@router.post("/", response_model=schemas.PostOut, status_code=status.HTTP_202_ACCEPTED)
def create_post(payload: schemas.PostCreate, db: Session = Depends(get_db)):
    """
    3. Confirma la carga del archivo y crea la publicación en la base de datos con estado 'is_processing = True'.
    Asocia el post a los estilos elegidos por el creador.
    Simula la finalización del procesamiento por el pipeline de IA en desarrollo local.
    """
    # Para desarrollo y pruebas sin JWT, tomaremos el primer usuario creador disponible
    default_creator = db.query(models.User).filter(models.User.role == "content_creator").first()
    if not default_creator:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error crítico: No existe ningún usuario semilla tipo 'content_creator' en la base de datos."
        )

    # Determinar URL pública del post
    # Si estamos usando mock, la imagen se servirá desde el backend local
    if s3_service.is_mocked:
        filename = payload.s3_key.split("/")[-1]
        temp_file_path = os.path.join(TEMP_DIR, filename)
        
        if not os.path.exists(temp_file_path):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El archivo especificado por el S3 Key no se encuentra en el almacenamiento temporal."
            )

        # Simular lo que haría la Lambda: Mover la foto a la sección pública y optimizar
        post_folder = os.path.join(PUBLIC_POSTS_DIR, filename.split(".")[0])
        os.makedirs(post_folder, exist_ok=True)
        dest_file_path = os.path.join(post_folder, "feed_card.webp")
        
        # En local, simplemente copiamos el archivo original sin compresión para facilitar pruebas
        shutil.copy(temp_file_path, dest_file_path)
        
        # URL final del recurso expuesto estáticamente
        image_url = f"http://localhost:8000/static/uploads/public/posts/{filename.split('.')[0]}/feed_card.webp"
    else:
        # En AWS real, la URL final apuntará al CDN / Bucket optimizado
        filename = payload.s3_key.split("/")[-1].split(".")[0]
        image_url = f"https://{settings.S3_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/public/posts/{filename}/feed_card.webp"

    # Crear el nuevo Post
    new_post = models.Post(
        user_id=default_creator.id,
        image_url=image_url,
        description=payload.description,
        is_processing=True # Se marca en verdadero indicando que la cola de IA iniciará
    )

    # Asociar estilos al post
    if payload.style_ids:
        styles = db.query(models.Style).filter(models.Style.id.in_(payload.style_ids)).all()
        new_post.styles = styles

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    # LÓGICA DE DX / SIMULACIÓN DE IA:
    # Para que en local punxovi no se quede con el post congelado, simulamos que el pipeline
    # finaliza exitosamente de forma inmediata asignando detecciones semilla y pasando 'is_processing' a False.
    if s3_service.is_mocked:
        new_post.is_processing = False
        db.commit()
        db.refresh(new_post)
        print(f"[MOCK IA] Post {new_post.id} procesado por IA. Marcadores simulados generados.")

    return new_post


@router.get("/", response_model=List[schemas.PostOut])
def list_posts(style: Optional[str] = None, db: Session = Depends(get_db)):
    """
    4. Retorna la lista de publicaciones del feed general.
    Soporta filtrado opcional por la etiqueta slug de estilo (GET /posts?style=streetwear).
    """
    query = db.query(models.Post)

    if style:
        # Hacer join con styles y filtrar por el slug
        query = query.join(models.Post.styles).filter(models.Style.slug == style)

    # Retorna posts ordenados por fecha de creación descendente
    posts = query.order_by(models.Post.created_at.desc()).all()
    return posts
