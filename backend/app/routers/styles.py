from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import models, schemas

router = APIRouter(
    prefix="/styles",
    tags=["Styles / Estilos"]
)

@router.get("/", response_model=List[schemas.StyleOut])
def list_styles(db: Session = Depends(get_db)):
    """
    Retorna la lista completa de estilos de vestir disponibles en el sistema.
    Utilizado para pintar los filtros en el carrusel superior del Feed de la app móvil.
    """
    styles = db.query(models.Style).order_by(models.Style.name.asc()).all()
    return styles

@router.get("/{slug}", response_model=schemas.StyleOut)
def get_style_by_slug(slug: str, db: Session = Depends(get_db)):
    """
    Retorna el detalle de un estilo específico buscando por su slug.
    """
    style = db.query(models.Style).filter(models.Style.slug == slug).first()
    if not style:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Estilo con el slug '{slug}' no fue encontrado."
        )
    return style
