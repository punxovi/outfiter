from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime
from decimal import Decimal

# ============================================================================
# 👥 ESQUEMAS: USUARIO (USERS)
# ============================================================================
class UserBase(BaseModel):
    username: str = Field(..., max_length=50, examples=["sofia_moda"])
    email: EmailStr = Field(..., examples=["sofia@outfiter.app"])
    display_name: str = Field(..., max_length=100, examples=["Sofía Valenzuela"])
    bio: Optional[str] = Field(None, examples=["Creadora de moda minimalista."])
    profile_image_url: Optional[str] = Field(None, examples=["https://images.unsplash.com/photo-1494790108377-be9c29b29330"])
    role: str = Field("general_user", examples=["general_user", "content_creator"])

class UserOut(UserBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# 🏷️ ESQUEMAS: ESTILOS (STYLES)
# ============================================================================
class StyleBase(BaseModel):
    name: str = Field(..., examples=["Streetwear"])
    slug: str = Field(..., examples=["streetwear"])
    description: Optional[str] = Field(None, examples=["Moda urbana influenciada..."])
    icon_url: Optional[str] = Field(None, examples=["https://cdn.outfiter.app/styles/streetwear.png"])

class StyleOut(StyleBase):
    id: str

    class Config:
        from_attributes = True


# ============================================================================
# 📸 ESQUEMAS: PUBLICACIONES (POSTS)
# ============================================================================
class PostUploadUrlRequest(BaseModel):
    filename: str = Field(..., min_length=3, examples=["outfit_winter.jpg"])
    content_type: str = Field(..., pattern="^image/(jpeg|png|webp|heic)$", examples=["image/jpeg"])

class PostUploadUrlResponse(BaseModel):
    upload_url: str = Field(..., examples=["https://outfiter-bucket.s3.amazonaws.com/temp/123-xyz.jpg?AWSAccessKeyId=..."])
    s3_key: str = Field(..., examples=["temp/123-xyz.jpg"])
    expires_in_seconds: int = Field(600)

class PostCreate(BaseModel):
    s3_key: str = Field(..., examples=["temp/123-xyz.jpg"])
    description: Optional[str] = Field(None, examples=["Mi outfit para hoy domingo"])
    style_ids: List[str] = Field(default=[], description="Lista de UUIDs de estilos a asociar al post")

class PostOut(BaseModel):
    id: str
    user_id: str
    image_url: str
    description: Optional[str]
    view_count: int
    is_processing: bool
    created_at: datetime
    updated_at: datetime
    styles: List[StyleOut] = []
    user: Optional[UserOut] = None

    class Config:
        from_attributes = True


# ============================================================================
# 🧥 ESQUEMAS: DETECCIONES DE PRENDAS Y ENLACES DE COMPRA (FUTURO PIPELINE)
# ============================================================================
class PurchaseLinkOut(BaseModel):
    id: str
    store_name: str
    url: str
    price: Decimal
    currency: str
    link_type: str
    is_affiliate: bool
    affiliate_code: Optional[str]

    class Config:
        from_attributes = True

class DetectedItemOut(BaseModel):
    id: str
    category: str
    bounding_box: str  # JSON String
    confidence: float
    purchase_links: List[PurchaseLinkOut] = []

    class Config:
        from_attributes = True
