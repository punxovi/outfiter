-- ============================================================================
-- 👗 OUTFITER SEED DATA
-- Datos semilla para inicializar el desarrollo y realizar pruebas locales.
-- ============================================================================

-- Borrar datos existentes en orden correcto (para evitar conflictos de FK si se re-ejecuta)
TRUNCATE TABLE post_likes CASCADE;
TRUNCATE TABLE purchase_links CASCADE;
TRUNCATE TABLE detected_items CASCADE;
TRUNCATE TABLE user_style_follows CASCADE;
TRUNCATE TABLE post_styles CASCADE;
TRUNCATE TABLE posts CASCADE;
TRUNCATE TABLE styles CASCADE;
TRUNCATE TABLE brands CASCADE;
TRUNCATE TABLE users CASCADE;

-- ============================================================================
-- 👥 INSERTAR USUARIOS DE PRUEBA
-- ============================================================================
INSERT INTO users (id, username, email, password_hash, display_name, bio, profile_image_url, role) VALUES
-- Creadores de contenido y Admin
('7a35c102-14da-44a6-9ea3-f5421b162d3a', 'sofia_moda', 'sofia@outfiter.app', '$2b$12$Z0G33Y1FqZ9c2F5M.tM65euXz4/Z6oK10.N16G0eT88mF6rV0sCae', 'Sofía Valenzuela', 'Creadora de moda minimalista y cápsulas de ropa. Santiago, Chile.', 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150', 'content_creator'),
('3c3a9d4f-d00e-450f-a42e-dbba894a2c5a', 'marcos_street', 'marcos@outfiter.app', '$2b$12$Z0G33Y1FqZ9c2F5M.tM65euXz4/Z6oK10.N16G0eT88mF6rV0sCae', 'Marcos Delgado', 'Amante del Streetwear, Hypebeast y las zapatillas retro.', 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150', 'content_creator'),
('8d8b12f4-a8ff-4537-b67f-4421d0a51c4a', 'zara_official', 'admin@zara.com', '$2b$12$Z0G33Y1FqZ9c2F5M.tM65euXz4/Z6oK10.N16G0eT88mF6rV0sCae', 'Zara Brand Admin', 'Cuenta corporativa de administración para Zara.', NULL, 'brand_admin'),
-- Usuarios generales
('1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d', 'punxovi', 'punxovi@gmail.com', '$2b$12$Z0G33Y1FqZ9c2F5M.tM65euXz4/Z6oK10.N16G0eT88mF6rV0sCae', 'Mauricio Punxovi', 'Desarrollador Frontend. Amante del estilo minimalista.', 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150', 'general_user'),
('9f8e7d6c-5b4a-3f2e-1d0c-9b8a7f6e5d4c', 'plonker_dev', 'plonker@outfiter.app', '$2b$12$Z0G33Y1FqZ9c2F5M.tM65euXz4/Z6oK10.N16G0eT88mF6rV0sCae', 'Felipe Plonker', 'Ingeniero de ML y Backend. Techie.', 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150', 'general_user');

-- ============================================================================
-- 🏷️ INSERTAR ESTILOS CORE DE MODA
-- ============================================================================
INSERT INTO styles (id, name, slug, description, icon_url) VALUES
('8f731ad2-87a3-485f-8b2b-09ef74e531f8', 'Streetwear', 'streetwear', 'Moda urbana influenciada por la cultura de la calle, skate, hip-hop y moda deportiva.', 'https://cdn.outfiter.app/styles/streetwear.png'),
('5c3f7ad2-92a1-435f-8b1b-19ef74e532a1', 'Old Money', 'old-money', 'Estilo clásico, elegante y atemporal que evoca sofisticación heredada y minimalismo aristocrático.', 'https://cdn.outfiter.app/styles/old_money.png'),
('6b2c1ad3-12da-44a6-9ea3-f5421b162d3a', 'Minimalista', 'minimalista', 'Prendas limpias, colores neutros, cortes precisos y ausencia de estampados excesivos. Menos es más.', 'https://cdn.outfiter.app/styles/minimalista.png'),
('7f9b8c2d-98e3-4f99-ab12-de784e126abc', 'Techwear', 'techwear', 'Ropa utilitaria de alto rendimiento técnico, estética cyberpunk, telas impermeables y correas.', 'https://cdn.outfiter.app/styles/techwear.png'),
('9d8e7c6b-5a4f-4d92-bb82-fe634f192d4b', 'Y2K', 'y2k', 'Retrofuturismo de finales de los 90s y principios de los 2000s: colores brillantes, jeans anchos y tiro bajo.', 'https://cdn.outfiter.app/styles/y2k.png'),
('1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6e', 'Formal', 'formal', 'Sastrería, trajes estructurados, camisas de vestir y elegancia corporativa o de gala.', 'https://cdn.outfiter.app/styles/formal.png'),
('2b3c4d5e-6f7a-8b9c-0d1e-2f3a4b5c6d7e', 'Punk', 'punk', 'Estética rebelde, chaquetas de cuero con tachas, tartán, camisetas rotas y botas militares.', 'https://cdn.outfiter.app/styles/punk.png'),
('3c4d5e6f-7a8b-9c0d-1e2f-3a4b5c6d7e8f', 'Gótico', 'gotico', 'Predominio absoluto del negro, encaje, terciopelo, estética victoriana oscura y botas con plataformas.', 'https://cdn.outfiter.app/styles/gotico.png'),
('4d5e6f7a-8b9c-0d1e-2f3a-4b5c6d7e8f9a', 'Otoño', 'otono', 'Capas de ropa, colores tierra (marrón, ocre, verde oliva) y telas abrigadas.', 'https://cdn.outfiter.app/styles/otono.png'),
('5e6f7a8b-9c0d-1e2f-3a4b-5c6d7e8f9a0b', 'Navidad', 'navidad', 'Outfits festivos, suéteres temáticos, toques rojos, verdes, dorados y abrigos elegantes.', 'https://cdn.outfiter.app/styles/navidad.png');

-- ============================================================================
-- 🏢 INSERTAR MARCAS
-- ============================================================================
INSERT INTO brands (id, name, logo_url, website_url) VALUES
('b3a987d6-3e4a-4e2b-bb6c-54a8b792fd9c', 'Zara', 'https://cdn.outfiter.app/brands/zara.png', 'https://www.zara.com'),
('c4b789e6-4f5b-4f3c-cc7d-65b9c8a3fe0d', 'H&M', 'https://cdn.outfiter.app/brands/hm.png', 'https://www2.hm.com'),
('d5c890f7-5a6c-5f4d-dd8e-76cad9b4ff1e', 'Nike', 'https://cdn.outfiter.app/brands/nike.png', 'https://www.nike.com'),
('e6d901a8-6b7d-6f5e-ee9f-87dbe0c5ff2f', 'Amazon Fashion', 'https://cdn.outfiter.app/brands/amazon.png', 'https://www.amazon.com');

-- ============================================================================
-- 📸 INSERTAR PUBLICACIONES (POSTS)
-- ============================================================================
INSERT INTO posts (id, user_id, image_url, description, view_count, is_processing) VALUES
-- Post 1 (Sofía - Minimalista)
('e4c5b162-bb44-482a-a9fa-80dfa312d8a4', '7a35c102-14da-44a6-9ea3-f5421b162d3a', 'https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=800', 'Disfrutando de la tarde con mi look minimalista favorito de otoño. Tonos tierra y cortes cómodos.', 342, FALSE),
-- Post 2 (Marcos - Streetwear)
('f5d6c273-cc55-493b-bafb-91e0b423e9b5', '3c3a9d4f-d00e-450f-a42e-dbba894a2c5a', 'https://images.unsplash.com/photo-1509631179647-0177331693ae?w=800', 'Hypebeast vibes hoy. Nuevo hoodie oversize de algodón orgánico con zapatillas retro.', 789, FALSE),
-- Post 3 (Sofía - Post temporal en procesamiento por IA)
('a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6f', '7a35c102-14da-44a6-9ea3-f5421b162d3a', 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=800', 'Probándome ropa nueva para un evento especial en Navidad.', 0, TRUE);

-- ============================================================================
-- 🔗 RELACIONAR POSTS CON ESTILOS (post_styles)
-- ============================================================================
INSERT INTO post_styles (post_id, style_id) VALUES
-- Post 1 (Minimalista + Otoño)
('e4c5b162-bb44-482a-a9fa-80dfa312d8a4', '6b2c1ad3-12da-44a6-9ea3-f5421b162d3a'),
('e4c5b162-bb44-482a-a9fa-80dfa312d8a4', '4d5e6f7a-8b9c-0d1e-2f3a-4b5c6d7e8f9a'),
-- Post 2 (Streetwear)
('f5d6c273-cc55-493b-bafb-91e0b423e9b5', '8f731ad2-87a3-485f-8b2b-09ef74e531f8'),
-- Post 3 (Navidad + Formal)
('a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6f', '5e6f7a8b-9c0d-1e2f-3a4b-5c6d7e8f9a0b'),
('a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6f', '1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6e');

-- ============================================================================
-- 🔗 SEGUIDORES DE ESTILOS (user_style_follows)
-- ============================================================================
INSERT INTO user_style_follows (user_id, style_id) VALUES
('1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d', '6b2c1ad3-12da-44a6-9ea3-f5421b162d3a'), -- punxovi sigue Minimalista
('1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d', '8f731ad2-87a3-485f-8b2b-09ef74e531f8'), -- punxovi sigue Streetwear
('9f8e7d6c-5b4a-3f2e-1d0c-9b8a7f6e5d4c', '7f9b8c2d-98e3-4f99-ab12-de784e126abc'); -- plonker sigue Techwear

-- ============================================================================
-- 🧥 DETECCIONES POR IA (detected_items con vectores 768-dim aleatorios válidos)
-- ============================================================================
-- NOTA: Insertamos vectores de 768 dimensiones normalizados para pruebas.
-- PostgreSQL pgvector permite representarlos como arrays de floats.
INSERT INTO detected_items (id, post_id, category, bounding_box, confidence, vector_embedding) VALUES
-- Post 1 - Prenda 1: Chaqueta de lana
('d1111111-1111-1111-1111-111111111111', 'e4c5b162-bb44-482a-a9fa-80dfa312d8a4', 'jacket', '{"x_min": 0.25, "y_min": 0.15, "x_max": 0.75, "y_max": 0.55}', 0.96, 
 (SELECT array_fill(0.036::real, ARRAY[768])::vector)),

-- Post 1 - Prenda 2: Pantalones de lino
('d2222222-2222-2222-2222-222222222222', 'e4c5b162-bb44-482a-a9fa-80dfa312d8a4', 'pants', '{"x_min": 0.30, "y_min": 0.50, "x_max": 0.70, "y_max": 0.85}', 0.92, 
 (SELECT array_fill(0.015::real, ARRAY[768])::vector)),

-- Post 2 - Prenda 1: Hoodie Oversize
('d3333333-3333-3333-3333-333333333333', 'f5d6c273-cc55-493b-bafb-91e0b423e9b5', 'jacket', '{"x_min": 0.20, "y_min": 0.10, "x_max": 0.80, "y_max": 0.60}', 0.98, 
 (SELECT array_fill(0.022::real, ARRAY[768])::vector)),

-- Post 2 - Prenda 2: Zapatillas Retro
('d4444444-4444-4444-4444-444444444444', 'f5d6c273-cc55-493b-bafb-91e0b423e9b5', 'shoes', '{"x_min": 0.35, "y_min": 0.80, "x_max": 0.65, "y_max": 0.95}', 0.89, 
 (SELECT array_fill(0.045::real, ARRAY[768])::vector));

-- ============================================================================
-- 🛒 ENLACES DE COMPRA POR TIERS (purchase_links)
-- ============================================================================
INSERT INTO purchase_links (detected_item_id, brand_id, store_name, url, price, currency, link_type, is_affiliate, affiliate_code) VALUES
-- Post 1 - Chaqueta (detected_item: d1111111-1111-1111-1111-111111111111)
('d1111111-1111-1111-1111-111111111111', 'b3a987d6-3e4a-4e2b-bb6c-54a8b792fd9c', 'Zara', 'https://www.zara.com/cl/es/abrigo-lana-minimal-p01254321.html', 129.90, 'USD', 'official', TRUE, 'sofia_aff_zara'),
('d1111111-1111-1111-1111-111111111111', 'c4b789e6-4f5b-4f3c-cc7d-65b9c8a3fe0d', 'H&M', 'https://www2.hm.com/cl/es/productpage.09876543.html', 59.99, 'USD', 'economic', FALSE, NULL),
('d1111111-1111-1111-1111-111111111111', 'e6d901a8-6b7d-6f5e-ee9f-87dbe0c5ff2f', 'Amazon Fashion', 'https://www.amazon.com/dp/B08XYZ123', 45.00, 'USD', 'alternative', TRUE, 'outfiter_aff_gen'),

-- Post 1 - Pantalón (detected_item: d2222222-2222-2222-2222-222222222222)
('d2222222-2222-2222-2222-222222222222', 'b3a987d6-3e4a-4e2b-bb6c-54a8b792fd9c', 'Zara', 'https://www.zara.com/cl/es/pantalon-lino-straight-p0321456.html', 49.90, 'USD', 'official', TRUE, 'sofia_aff_zara'),
('d2222222-2222-2222-2222-222222222222', 'e6d901a8-6b7d-6f5e-ee9f-87dbe0c5ff2f', 'Amazon', 'https://www.amazon.com/dp/B07TUV987', 29.99, 'USD', 'economic', FALSE, NULL),

-- Post 2 - Hoodie (detected_item: d3333333-3333-3333-3333-333333333333)
('d3333333-3333-3333-3333-333333333333', 'c4b789e6-4f5b-4f3c-cc7d-65b9c8a3fe0d', 'H&M Hype', 'https://www2.hm.com/cl/es/productpage.07654321.html', 39.99, 'USD', 'official', TRUE, 'marcos_aff_hm'),
('d3333333-3333-3333-3333-333333333333', 'e6d901a8-6b7d-6f5e-ee9f-87dbe0c5ff2f', 'Amazon Fashion', 'https://www.amazon.com/dp/B09ABC765', 19.90, 'USD', 'economic', FALSE, NULL),

-- Post 2 - Zapatillas (detected_item: d4444444-4444-4444-4444-444444444444)
('d4444444-4444-4444-4444-444444444444', 'd5c890f7-5a6c-5f4d-dd8e-76cad9b4ff1e', 'Nike Shop', 'https://www.nike.com/cl/w/air-max-90-shoes-7af8b', 149.90, 'USD', 'official', FALSE, NULL),
('d4444444-4444-4444-4444-444444444444', 'e6d901a8-6b7d-6f5e-ee9f-87dbe0c5ff2f', 'Amazon Shoes', 'https://www.amazon.com/dp/B08DEF456', 89.99, 'USD', 'economic', TRUE, 'outfiter_aff_gen');

-- ============================================================================
-- ❤️ INTERACCIONES (post_likes)
-- ============================================================================
INSERT INTO post_likes (user_id, post_id) VALUES
('1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d', 'e4c5b162-bb44-482a-a9fa-80dfa312d8a4'), -- punxovi le dio like al post de Sofia
('9f8e7d6c-5b4a-3f2e-1d0c-9b8a7f6e5d4c', 'e4c5b162-bb44-482a-a9fa-80dfa312d8a4'), -- plonker le dio like al post de Sofia
('1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d', 'f5d6c273-cc55-493b-bafb-91e0b423e9b5'); -- punxovi le dio like al post de Marcos
