import uuid
from sqlalchemy import Column, String, Integer, Boolean, Float, Numeric, ForeignKey, Table, DateTime, func
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from .database import Base

# ============================================================================
# 🔗 TABLAS DE RELACIONES MUCHOS A MUCHOS (Tablas de Unión)
# ============================================================================

# Relación: Posts <-> Styles (Un post puede tener múltiples estilos, un estilo clasifica múltiples posts)
post_styles = Table(
    "post_styles",
    Base.metadata,
    Column("post_id", ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
    Column("style_id", ForeignKey("styles.id", ondelete="CASCADE"), primary_key=True)
)

# Relación: Users <-> Styles (Un usuario puede seguir múltiples estilos)
user_style_follows = Table(
    "user_style_follows",
    Base.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("style_id", ForeignKey("styles.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now())
)

# Relación: Users <-> Posts (Tabla de Likes/Interacciones)
post_likes = Table(
    "post_likes",
    Base.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("post_id", ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now())
)

# ============================================================================
# 👥 MODELO: USER
# ============================================================================
class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=False)
    bio = Column(String)
    profile_image_url = Column(String(2083))
    role = Column(String(30), nullable=False, default="general_user")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relaciones ORM
    posts = relationship("Post", back_populates="user", cascade="all, delete-orphan")
    followed_styles = relationship("Style", secondary=user_style_follows, back_populates="followers")
    liked_posts = relationship("Post", secondary=post_likes, back_populates="liked_by")


# ============================================================================
# 🏷️ MODELO: STYLE
# ============================================================================
class Style(Base):
    __tablename__ = "styles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), unique=True, nullable=False)
    slug = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String)
    icon_url = Column(String(2083))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones ORM
    posts = relationship("Post", secondary=post_styles, back_populates="styles")
    followers = relationship("User", secondary=user_style_follows, back_populates="followed_styles")


# ============================================================================
# 📸 MODELO: POST
# ============================================================================
class Post(Base):
    __tablename__ = "posts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    image_url = Column(String(2083), nullable=False)
    description = Column(String)
    view_count = Column(Integer, default=0, nullable=False)
    is_processing = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relaciones ORM
    user = relationship("User", back_populates="posts")
    styles = relationship("Style", secondary=post_styles, back_populates="posts")
    detected_items = relationship("DetectedItem", back_populates="post", cascade="all, delete-orphan")
    liked_by = relationship("User", secondary=post_likes, back_populates="liked_posts")


# ============================================================================
# 🧥 MODELO: DETECTED_ITEM (Prendas indexadas por la IA)
# ============================================================================
class DetectedItem(Base):
    __tablename__ = "detected_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(50), nullable=False, index=True)
    bounding_box = Column(String, nullable=False)  # Almacena coordenadas JSON serializadas
    confidence = Column(Float, nullable=False)
    vector_embedding = Column(Vector(768), nullable=False)  # Atributo vectorial (pgvector)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones ORM
    post = relationship("Post", back_populates="detected_items")
    purchase_links = relationship("PurchaseLink", back_populates="detected_item", cascade="all, delete-orphan")


# ============================================================================
# 🏢 MODELO: BRAND
# ============================================================================
class Brand(Base):
    __tablename__ = "brands"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False)
    logo_url = Column(String(2083))
    website_url = Column(String(2083))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones ORM
    purchase_links = relationship("PurchaseLink", back_populates="brand")


# ============================================================================
# 🛒 MODELO: PURCHASE_LINK (Enlaces de compra)
# ============================================================================
class PurchaseLink(Base):
    __tablename__ = "purchase_links"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    detected_item_id = Column(String(36), ForeignKey("detected_items.id", ondelete="CASCADE"), nullable=False, index=True)
    brand_id = Column(String(36), ForeignKey("brands.id", ondelete="SET NULL"), nullable=True)
    store_name = Column(String(100), nullable=False)
    url = Column(String, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(10), default="USD", nullable=False)
    link_type = Column(String(30), default="alternative", nullable=False, index=True)  # official, economic, alternative
    is_affiliate = Column(Boolean, default=False, nullable=False)
    affiliate_code = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones ORM
    detected_item = relationship("DetectedItem", back_populates="purchase_links")
    brand = relationship("Brand", back_populates="purchase_links")
