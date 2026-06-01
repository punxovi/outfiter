-- ============================================================================
-- 👗 OUTFITER DATABASE SCHEMA
-- Habilitado para PostgreSQL con pgvector y soporte de embeddings de CLIP/DINOv2.
-- ============================================================================

-- 1. Habilitar la extensión de vectores para búsqueda semántica e Inteligencia Artificial
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector";

-- ============================================================================
-- 👥 TABLA: USERS
-- ============================================================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    bio TEXT,
    profile_image_url VARCHAR(2083),
    role VARCHAR(30) NOT NULL DEFAULT 'general_user' CHECK (role IN ('general_user', 'content_creator', 'brand_admin')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);

-- ============================================================================
-- 🏷️ TABLA: STYLES
-- ============================================================================
CREATE TABLE IF NOT EXISTS styles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(50) UNIQUE NOT NULL,
    slug VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    icon_url VARCHAR(2083),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_styles_slug ON styles(slug);

-- ============================================================================
-- 📸 TABLA: POSTS
-- ============================================================================
CREATE TABLE IF NOT EXISTS posts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    image_url VARCHAR(2083) NOT NULL,
    description TEXT,
    view_count INTEGER DEFAULT 0 NOT NULL,
    is_processing BOOLEAN DEFAULT TRUE NOT NULL, -- Habilita el estado asíncrono para el procesamiento de IA
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_posts_user_id ON posts(user_id);
CREATE INDEX IF NOT EXISTS idx_posts_created_at ON posts(created_at DESC);

-- ============================================================================
-- 🔗 TABLA INTERMEDIA: POST_STYLES (Relación n-n)
-- ============================================================================
CREATE TABLE IF NOT EXISTS post_styles (
    post_id UUID NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    style_id UUID NOT NULL REFERENCES styles(id) ON DELETE CASCADE,
    PRIMARY KEY (post_id, style_id)
);

-- ============================================================================
-- 🔗 TABLA INTERMEDIA: USER_STYLE_FOLLOWS (Relación n-n para feed personalizado)
-- ============================================================================
CREATE TABLE IF NOT EXISTS user_style_follows (
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    style_id UUID NOT NULL REFERENCES styles(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, style_id)
);

-- ============================================================================
-- 🧥 TABLA: DETECTED_ITEMS (Prendas detectadas por el pipeline de IA)
-- ============================================================================
CREATE TABLE IF NOT EXISTS detected_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    post_id UUID NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    category VARCHAR(50) NOT NULL, -- ej: 'jacket', 'pants', 'shoes'
    bounding_box JSONB NOT NULL, -- Coordenadas normalizadas: {x_min, y_min, x_max, y_max}
    confidence REAL NOT NULL, -- Porcentaje de certeza del modelo de IA (0.0 a 1.0)
    vector_embedding vector(768) NOT NULL, -- Embeddings de CLIP ViT-L/14 (768 dimensiones)
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_detected_items_post_id ON detected_items(post_id);
CREATE INDEX IF NOT EXISTS idx_detected_items_category ON detected_items(category);

-- Crear el índice HNSW para similitud de coseno en los embeddings vectoriales
-- HNSW es óptimo para búsquedas ultra-rápidas en millones de registros
CREATE INDEX IF NOT EXISTS detected_items_hnsw_cosine_idx ON detected_items 
USING hnsw (vector_embedding vector_cosine_ops) 
WITH (m = 16, ef_construction = 64);

-- ============================================================================
-- 🏢 TABLA: BRANDS
-- ============================================================================
CREATE TABLE IF NOT EXISTS brands (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) UNIQUE NOT NULL,
    logo_url VARCHAR(2083),
    website_url VARCHAR(2083),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 🛒 TABLA: PURCHASE_LINKS (Enlaces de compra por Tiers para las prendas detectadas)
-- ============================================================================
CREATE TABLE IF NOT EXISTS purchase_links (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    detected_item_id UUID NOT NULL REFERENCES detected_items(id) ON DELETE CASCADE,
    brand_id UUID REFERENCES brands(id) ON DELETE SET NULL, -- NULL si es genérico o sin marca oficial
    store_name VARCHAR(100) NOT NULL, -- ej: 'Zara', 'Amazon', 'H&M'
    url TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'USD' NOT NULL,
    link_type VARCHAR(30) NOT NULL DEFAULT 'alternative' CHECK (link_type IN ('official', 'economic', 'alternative')),
    is_affiliate BOOLEAN DEFAULT FALSE NOT NULL,
    affiliate_code VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_purchase_links_detected_item_id ON purchase_links(detected_item_id);
CREATE INDEX IF NOT EXISTS idx_purchase_links_link_type ON purchase_links(link_type);

-- ============================================================================
-- ❤️ TABLA INTERMEDIA: POST_LIKES (Interacción social)
-- ============================================================================
CREATE TABLE IF NOT EXISTS post_likes (
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    post_id UUID NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, post_id)
);

-- ============================================================================
-- ⚙️ PROCEDIMIENTO / TRIGGER PARA ACTUALIZAR EL CAMPO 'updated_at'
-- ============================================================================
CREATE OR REPLACE FUNCTION update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_modtime BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_modified_column();
CREATE TRIGGER update_posts_modtime BEFORE UPDATE ON posts FOR EACH ROW EXECUTE FUNCTION update_modified_column();
