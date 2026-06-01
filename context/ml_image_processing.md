# 🧠 Pipeline de Machine Learning y Visión por Computadora: OUTFITER

Este documento contiene la propuesta técnica detallada para el pipeline de **Inteligencia Artificial, Computer Vision e Ingeniería de Búsqueda Visual** de la aplicación **OUTFITER**. Ha sido estructurado por un **Ingeniero de Machine Learning y Visión por Computadora Senior** con foco en la precisión de segmentación de prendas, velocidad de inferencia y escalabilidad del motor de similitud vectorial.

---

## 1. Detección de Objetos y Segmentación de Prendas (Fashion Parsing)

Para descomponer un outfit en prendas individuales (chaqueta, camiseta, pantalón, zapatos, accesorios) con alta precisión espacial, proponemos dos enfoques dependiendo del compromiso entre velocidad de inferencia (coste computacional) y precisión de corte.

```mermaid
graph TD
    A[Imagen de Outfit Subida] --> B{Selección de Enfoque}
    B -->|Bajo Coste & Alta Velocidad| C[YOLOv8/v11 - Fashion Detect]
    B -->|Máxima Precisión de Corte| D[Grounded-SAM Pipeline]
    
    C --> C1[Bounding Boxes Rápidos]
    C1 --> C2[Recorte Rectangular del Garment]
    
    D --> D1[Grounding DINO: Zero-Shot Tags]
    D1 --> D2[Segment Anything - SAM: Máscara Pixel-Perfect]
    D2 --> D3[Recorte con Fondo Transparente / Alfa]
    
    C2 & D3 --> E[Prenda Aislada para Feature Extraction]
```

### 🛠️ Modelos Open Source Recomendados (Self-Hosted)

#### Opción A: YOLOv8 / YOLOv11 Pose & Segment (Recomendado para Producción)
*   **Qué es:** Modelos de la familia Ultralytics ajustados (**Fine-Tuned**) con datasets especializados en moda como **DeepFashion2** o **Modanet**.
*   **Por qué utilizarlo:** Es extremadamente rápido (inferencia en <30ms en una GPU básica como una NVIDIA T4). No solo entrega la caja delimitadora (Bounding Box) de la prenda, sino que genera una máscara de segmentación de instancia en tiempo real.
*   **Salida:** Un array de detecciones estructurado: `[ { "class": "jacket", "confidence": 0.94, "bbox": [x, y, w, h], "mask": [...] } ]`.

#### Opción B: Grounded-SAM (Grounding DINO + Segment Anything de Meta)
*   **Qué es:** Una arquitectura compuesta. **Grounding DINO** actúa como un detector Zero-Shot guiado por texto (le pasamos el prompt: "clothes, jacket, jeans, sneakers"). DINO genera las cajas y se las pasa a **SAM (Segment Anything Model)**, el cual genera una máscara a nivel de pixel perfecta del contorno de la tela.
*   **Por qué utilizarlo:** Es ideal para aislar por completo la prenda y remover el fondo de la foto (cuerpo, calle, automóviles), lo que evita que el ruido del fondo contamine el vector de características del producto.
*   **Desventaja:** Inferencia lenta (~500ms - 1s), requiere GPU dedicada costosa.

---

### 🌐 APIs Comerciales del Mercado (Alternativa Out-of-the-Box)

Si el objetivo del negocio es acelerar el **Time-to-Market** sin administrar infraestructura de servidores con GPU, existen APIs SaaS especializadas en e-commerce de moda:

| API Comercial | Ventajas | Desventajas | Caso de Uso |
| :--- | :--- | :--- | :--- |
| **Google Cloud Vision (Product Search)** | Escalabilidad global infalible, detección de categorías generales y bounding boxes robustos. | Poca precisión especializada en moda fina (ej. no distingue bien tipos de calzado o telas). | Búsqueda generalista rápida. |
| **Syte.ai / ViSenze** | Diseñadas exclusivamente para retail de moda. Devuelven tags hiper-detallados (largo de manga, tipo de cuello, patrón de tela) y enlaces de compra. | Coste de API por volumen de llamadas muy elevado. No permite entrenar modelos propios. | MVP rápido comercial. |

---

## 2. Búsqueda por Similitud Visual (Visual Search Engine)

Una vez que la prenda ha sido localizada y recortada de la imagen original del outfit, debemos encontrar productos idénticos o visualmente muy similares en la base de datos de productos.

### 📐 Paso 1: Generación de Embeddings (Feature Extraction)
Transformamos el recorte rectangular de la prenda en un vector numérico (embedding) que representa su semántica visual (colores, patrones, tipo de corte y textura).

```mermaid
graph LR
    Prenda[Recorte de Prenda] --> Extractor[DINOv2 de Meta / CLIP ViT-L/14]
    Extractor --> Vector[Vector de Características: 768 float numbers]
```

*   **Modelo Sugerido: DINOv2 (Meta AI - `vit_l_14`) o CLIP (`ViT-L/14` de OpenAI):**
    *   **CLIP:** Tiene la gran ventaja de ser multimodal. Codifica imágenes y texto en el mismo espacio vectorial, permitiendo búsquedas del tipo "Pantalón deportivo negro" directamente contra la imagen.
    *   **DINOv2:** Es el estado del arte en aprendizaje autosupervisado de imágenes. Excelente para identificar texturas de telas (lino vs. mezclilla), caídas de ropa y siluetas complejas sin sesgo de etiquetas textuales. Genera un vector de 768 o 1536 dimensiones de alta fidelidad.

---

### 💾 Paso 2: Base de Datos Vectorial y Algoritmo de Similitud

Guardamos el catálogo de las tiendas asociadas y las opciones económicas pre-calculando sus embeddings. Al subir un post, comparamos el embedding del recorte contra el catálogo indexado.

#### 🏛️ Configuración en PostgreSQL con `pgvector`
En nuestra base de datos relacional PostgreSQL, habilitamos la búsqueda vectorial y creamos un índice **HNSW (Hierarchical Navigable Small World)** para búsquedas aproximadas de vecino más cercano ultra-rápidas.

```sql
-- 1. Habilitar la extensión
CREATE EXTENSION IF NOT EXISTS vector;

-- 2. Modificar la tabla de productos o variantes para soportar embeddings
ALTER TABLE products ADD COLUMN image_embedding vector(768);

-- 3. Crear el índice HNSW para similitud de coseno
-- HNSW es ideal para millones de vectores con consultas en <5ms
CREATE INDEX products_hnsw_cosine_idx ON products 
USING hnsw (image_embedding vector_cosine_ops) 
WITH (m = 16, ef_construction = 64);
```

#### 🔍 Consulta de Similitud Filtrada por Categoría (Query Optimization)
Para evitar que un pantalón detectado se compare con zapatos del catálogo, aplicamos un pre-filtro relacional estricto basado en la categoría detectada por la IA:

```sql
-- Buscamos chaquetas similares a la chaqueta detectada (ej. ID de embedding ':detected_vector')
SELECT id, name, price, store_url, 
       (1 - (image_embedding <=> :detected_vector)) AS similarity
FROM products
WHERE category = 'jacket' -- Pre-filtrado categórico para acelerar la búsqueda
ORDER BY image_embedding <=> :detected_vector -- Operador <=> calcula la distancia coseno
LIMIT 5;
```

#### 💸 Estrategia de Clasificación de Resultados (Tiers)
Una vez obtenidos los 10 productos con mayor similitud (ej. similitud > 0.82), el backend los clasifica en el payload de respuesta:
*   **Tienda Oficial:** Coincidencia exacta de SKU o producto subido directamente por la marca asociada si es el creador original.
*   **Opciones Económicas:** Los productos del conjunto de similitud ordenados por `price ASC` que estén por debajo del percentil 30 de precios del mercado para esa categoría.
*   **Alternativas Premium o Establecidas:** Filtro por marcas populares con la puntuación de similitud más alta.

---

## 3. Arquitectura del Flujo Asíncrono del Backend

Para lograr una experiencia donde la subida del post ocurra en **menos de 2 segundos** en el dispositivo móvil, el procesamiento pesado de IA debe realizarse de forma completamente asíncrona mediante un **patrón Worker-Queue**.

### ⏱️ Diagrama de Secuencia del Flujo Asíncrono

```mermaid
sequenceDiagram
    autonumber
    actor Creador as Creador App
    participant GW as API Gateway
    participant Feed as Feed Service
    participant Queue as RabbitMQ / Redis Queue
    participant Worker as ML Worker (Python)
    participant FCM as Firebase Push Server

    Creador->>GW: Solicita URL de subida
    GW-->>Creador: Retorna Presigned S3 URL
    Creador->>S3: Sube imagen directa (HTTP PUT)
    Note over Creador, S3: Carga rápida de binario
    
    Creador->>Feed: Confirma publicación (S3 Key)
    Feed->>Feed: Crea post en BD con estado "processing: true"
    Feed->>Queue: Publica evento "post.process" (ID Post, S3 Key)
    Feed-->>Creador: Retorna HTTP 202 Accepted (Post en procesamiento)
    Note over Creador: La app muestra el post en borrador y desbloquea la interfaz
    
    Queue->>Worker: Consume evento "post.process"
    activate Worker
    Worker->>S3: Descarga imagen
    Worker->>Worker: Corre YOLOv8 Segment (Detección de Ropa)
    Worker->>Worker: Genera Embeddings & busca en DB vectorial (pgvector)
    Worker->>DB: Registra prendas detectadas y links de compra
    Worker->>DB: Actualiza post a estado "processing: false"
    deactivate Worker
    
    Worker->>FCM: Envía trigger de notificación
    FCM-->>Creador: Notificación Push "¡Tu outfit está listo y etiquetado!"
```

### 💡 Elementos Clave de la Implementación del Backend

1. **Respuesta HTTP 202 Accepted (Non-blocking):**
   * El servicio de posts nunca espera a la IA para responderle al cliente. En cuanto recibe la confirmación de la subida a S3, guarda un registro preliminar en la base de datos y retorna una respuesta HTTP con código **202 Accepted**. La aplicación móvil libera la pantalla al instante y muestra una barra de carga sutil sobre el post del creador (ej: *"Procesando etiquetas por IA..."*).

2. **Desacoplamiento con Celery (Python) o BullMQ (NodeJS):**
   * Un clúster de workers independientes basados en **Python (usando Celery sobre Redis o RabbitMQ)** consume los eventos de procesamiento. Los workers están aislados de la API de cara al usuario, evitando que una ráfaga masiva de uploads consuma la memoria del servidor HTTP principal.

3. **Estrategia de Auto-escalado de Workers (GPU Autoscaling):**
   * Configurar políticas de auto-escalado horizontal de los workers ML en base a la longitud de la cola de mensajes. Si hay más de 50 imágenes en espera, se instancian dinámicamente más réplicas de contenedores Docker con soporte de GPU (usando KEDA sobre Kubernetes o AWS ECS).
