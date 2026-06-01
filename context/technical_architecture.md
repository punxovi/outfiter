# 🏗️ Propuesta de Arquitectura Técnica: OUTFITER

Este documento detalla el diseño de arquitectura de software, modelo de datos y estrategia de infraestructura optimizada para la aplicación y red social de moda **OUTFITER**. El diseño ha sido elaborado por un **Arquitecto de Software Senior** con foco en escalabilidad, alta disponibilidad, latencia ultra-baja en la entrega de imágenes y procesamiento de Inteligencia Artificial (Computer Vision) desacoplado.

---

## 1. Propuesta de Modelo de Datos

Para **OUTFITER**, proponemos una **arquitectura de datos híbrida centrada en PostgreSQL (Base de Datos Relacional) con extensiones avanzadas**, complementada con un almacén de caché en memoria (**Redis**).

### ⚖️ Justificación Técnica: Relacional vs. NoSQL
Aunque las redes sociales suelen inclinarse por bases de datos NoSQL debido a su flexibilidad de esquemas, **OUTFITER** tiene dos pilares que hacen de una base relacional la mejor elección:

1. **Relaciones Altamente Estructuradas (Grafo Social e Inventarios):** Las interacciones de usuarios siguiendo estilos, usuarios siguiendo a creadores, marcas asociando catálogos de prendas y publicaciones enlazando múltiples productos oficiales, requieren de integridad referencial estricta, restricciones `FOREIGN KEY` y transacciones complejas. Un NoSQL requeriría una desnormalización masiva difícil de mantener consistente.
2. **Búsqueda Visual Vectorial (`pgvector`):** La característica core de identificar prendas similares requiere guardar representaciones matemáticas (vectores embeddings de 512 o 1536 dimensiones) de las prendas detectadas y realizar búsquedas de similitud en tiempo real. PostgreSQL con la extensión `pgvector` permite realizar búsquedas del tipo "K-Nearest Neighbors (KNN)" indexadas por estructuras **HNSW** dentro de la misma base de datos, eliminando la necesidad de añadir una base de datos vectorial dedicada (como Pinecone o Qdrant) en fases tempranas.

---

### 🗄️ Esquema Detallado del Modelo de Datos (PostgreSQL)

```mermaid
erDiagram
    USERS ||--o{ POSTS : "publica"
    USERS ||--o{ USER_STYLE_FOLLOWS : "sigue"
    STYLES ||--o{ USER_STYLE_FOLLOWS : "es_seguido_por"
    POSTS ||--o{ POST_STYLES : "tiene"
    STYLES ||--o{ POST_STYLES : "clasifica"
    POSTS ||--o{ DETECTED_ITEMS : "contiene"
    BRANDS ||--o{ PURCHASE_LINKS : "provee"
    DETECTED_ITEMS ||--o{ PURCHASE_LINKS : "enlaces_asociados"
    USERS ||--o{ POST_LIKES : "da_like"
    POSTS ||--o{ POST_LIKES : "recibe_like"

    USERS {
        uuid id PK
        string username UK
        string email UK
        string password_hash
        string display_name
        string bio
        string profile_image_url
        string role "['general_user', 'content_creator', 'brand_admin']"
        timestamp created_at
        timestamp updated_at
    }

    POSTS {
        uuid id PK
        uuid user_id FK
        string image_url
        string description
        integer view_count
        timestamp created_at
        timestamp updated_at
    }

    STYLES {
        uuid id PK
        string name UK "eg. Streetwear, Old Money"
        string slug UK
        string description
        string icon_url
        timestamp created_at
    }

    POST_STYLES {
        uuid post_id PK, FK
        uuid style_id PK, FK
    }

    USER_STYLE_FOLLOWS {
        uuid user_id PK, FK
        uuid style_id PK, FK
        timestamp created_at
    }

    DETECTED_ITEMS {
        uuid id PK
        uuid post_id FK
        string category "eg. jacket, pants, shoes"
        jsonb bounding_box "{x_min, y_min, x_max, y_max}"
        float confidence
        vector vector_embedding "512-dim (CLIP embeddings)"
        timestamp created_at
    }

    BRANDS {
        uuid id PK
        string name UK
        string logo_url
        string website_url
        timestamp created_at
    }

    PURCHASE_LINKS {
        uuid id PK
        uuid detected_item_id FK
        uuid brand_id FK "NULL si es genérico"
        string store_name "eg. Zara, Amazon"
        string url
        decimal price
        string currency
        string link_type "['official', 'economic', 'alternative']"
        boolean is_affiliate
        string affiliate_code
        timestamp created_at
    }

    POST_LIKES {
        uuid user_id PK, FK
        uuid post_id PK, FK
        timestamp created_at
    }
```

> [!NOTE]
> **Flexibilidad con JSONB:** El campo `bounding_box` en `DETECTED_ITEMS` utiliza el tipo `jsonb` de PostgreSQL. Esto permite almacenar estructuras de coordenadas complejas (polígonos de segmentación o cajas de delimitación) sin alterar el esquema físico de la tabla.

---

## 2. Diagrama Conceptual de la Arquitectura

Para soportar el procesamiento intensivo de IA de forma asíncrona (evitando que la aplicación móvil se congele durante la carga) y garantizar una alta escalabilidad, se propone una **Arquitectura de Microservicios Pragmáticos basada en Eventos**.

```mermaid
graph TD
    %% Clientes e Interfaz
    Client[App Móvil: Flutter/React Native] -->|1. Request Upload| API_Gateway[AWS API Gateway / Nginx]
    
    %% Gateway y Seguridad
    API_Gateway -->|2. HTTP API| Auth_Service[Servicio de Autenticación & Usuarios]
    API_Gateway -->|3. HTTP API| Feed_Service[Servicio de Posts & Feeds]
    API_Gateway -->|Direct Upload| S3_Ingest[S3 Bucket: Ingestas Temporales]

    %% Capa de Cache
    Feed_Service -->|Lectura Rápida Feed| Redis_Cache[(Redis Cluster: Feeds Activos)]
    
    %% Broker y Procesamiento Async
    Feed_Service -->|4. Publica PostCreated| Message_Broker[Message Broker: RabbitMQ / SNS-SQS]
    
    %% Backend de IA
    Message_Broker -->|5. Consume Evento| AI_Worker[AI Processing Worker: Python-PyTorch]
    AI_Worker -->|6. Descarga Imagen| S3_Ingest
    AI_Worker -->|7. Ejecuta CV / Detección| AI_Model_Server[Triton / FastAPI: YOLOv8 + CLIP]
    
    %% Base de Datos
    AI_Worker -->|8. Guarda Tags & Embeddings| Main_DB[(PostgreSQL + pgvector)]
    Feed_Service -->|Transacciones| Main_DB
    
    %% Notificaciones
    AI_Worker -->|9. Notifica Procesamiento Listo| Notification_Service[Firebase Cloud Messaging - FCM]
    Notification_Service -->|10. Push Notification| Client
```

### 🔁 Flujo del Procesamiento Asíncrono de Imágenes por IA
1. **Petición de subida:** El cliente solicita subir una foto. El `Feed_Service` le entrega una **URL firmada (Presigned URL)** de AWS S3.
2. **Carga directa:** El dispositivo sube la imagen directamente al bucket `S3_Ingest`, liberando ancho de banda en el servidor backend.
3. **Registro del Post:** El cliente confirma la carga al backend. El `Feed_Service` guarda el post en `Main_DB` con estado `processing: true` y publica un evento `PostCreated` en el broker.
4. **Detección por IA (Python Worker):** El `AI_Worker` (servicio en Python optimizado para Machine Learning) consume el evento:
   * Pasa la imagen por **YOLOv8** (Object Detection) para recortar e identificar las prendas (`jacket`, `pants`, `shoes`).
   * Convierte los recortes en vectores usando **CLIP** (Feature Extractor).
   * Realiza una búsqueda de similitud de cosenos en la base de datos de productos asociados usando `pgvector` para asociar los `PURCHASE_LINKS`.
   * Guarda los resultados en la base de datos y actualiza el post a `processing: false`.
5. **Notificación:** Lanza una notificación Push al usuario mediante Firebase (`FCM`) avisándole que su post está indexado y listo en su feed.

---

## 3. Estrategia de Almacenamiento y Servido de Imágenes Optimizado

Dado que OUTFITER es una red social puramente visual, la eficiencia en el almacenamiento y la velocidad de entrega de las fotos es el factor más crítico para evitar la deserción de usuarios (Churn Rate) debido a cargas lentas.

### 🖼️ Pipeline de Optimización de Imágenes (Image Ingestion Pipeline)

```mermaid
graph LR
    Original[Foto Original del Creador] -->|Upload| S3_Ingest[S3 Bucket: Ingest]
    S3_Ingest -->|Trigger| Lambda_Resizer[AWS Lambda: Sharp Engine]
    Lambda_Resizer -->|Procesa & Genera Variantes| S3_Public[S3 Bucket: Optimizado]
    
    subgraph Variantes Generadas
        V1[thumbnail.webp: 300px width]
        V2[feed_card.webp: 800px width]
        V3[fullscreen.webp: 1600px width]
    end
    
    S3_Public --> V1
    S3_Public --> V2
    S3_Public --> V3
    
    V1 & V2 & V3 --> CDN[Cloudflare CDN / CloudFront]
    CDN -->|Entrega Global Georeferenciada| User_App[Aplicaciones de Usuarios]
```

### ⚙️ Pilares de la Estrategia de Entrega y Almacenamiento

1. **Compresión y Formato de Última Generación (WebP / AVIF):**
   * Todas las imágenes cargadas son convertidas de manera obligatoria a **WebP** y **AVIF**.
   * *Justificación:* WebP reduce el tamaño del archivo entre un **30% y 50%** en comparación con JPEG manteniendo una calidad visual idéntica. AVIF reduce aún más (hasta un 20% adicional sobre WebP), ideal para usuarios en conexiones móviles con cobertura limitada (4G/3G).

2. **Carga Directa con URLs Firmadas (Presigned URLs):**
   * La aplicación móvil nunca envía la imagen binaria al servidor de la API principal. Sube directamente a un almacén de objetos (ej. AWS S3) a través de una URL segura generada con expiración corta (10 minutos). Esto reduce dramáticamente la carga de CPU y el consumo de memoria del backend.

3. **Arquitectura Multi-Resolución (Variantes Estáticas):**
   * Un microservicio Serverless (como **AWS Lambda** con la librería de alto rendimiento `Sharp` en Node.js) se activa inmediatamente al detectar un archivo nuevo en S3. Genera 3 tamaños predefinidos de la imagen:
     * **`thumbnail` (300px de ancho):** Utilizado en cuadrículas de perfiles y búsquedas rápidas.
     * **`feed_card` (800px de ancho):** Utilizado en el scroll principal del feed de estilos.
     * **`fullscreen` (1600px de ancho):** Utilizado en la visualización detallada con zoom.
   * *Beneficio:* La aplicación móvil solo solicita el tamaño exacto que necesita la pantalla del dispositivo, evitando descargar megabytes innecesarios de datos.

4. **Entrega a través de CDN Georeferenciada (Content Delivery Network):**
   * Se coloca una capa de CDN (**Cloudflare** o **Amazon CloudFront**) frente al bucket público de S3.
   * **Caché Inmutable:** Las imágenes optimizadas se sirven con las cabeceras HTTP:
     `Cache-Control: public, max-age=31536000, immutable`
     Esto le indica al navegador/aplicación del usuario que el archivo nunca va a cambiar y que debe almacenarlo en su caché local indefinidamente, eliminando peticiones repetidas a la red.
   * **Anycast Routing:** El CDN despacha la imagen desde el servidor perimetral (Edge Location) geográficamente más cercano al usuario físico, reduciendo el tiempo de carga del primer byte (TTFB) a menos de 50 milisegundos a nivel mundial.
