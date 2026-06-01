# 👗 OUTFITER

OUTFITER es una red social y aplicación móvil revolucionaria diseñada para conectar el mundo de la inspiración de moda con el comercio electrónico directo. A través del uso de Inteligencia Artificial (Computer Vision) y procesamiento asíncrono, OUTFITER identifica automáticamente prendas en las fotos subidas por los usuarios, enlazándolas con opciones de compra oficiales y alternativas.

---

## 📂 Contexto del Proyecto

Toda la documentación técnica, arquitectónica e historias de usuario se encuentran organizadas en la carpeta [context/](./context/):

*   **[base.md](./context/base.md):** Descripción del problema, propuesta de valor, problemas reales que resuelve y el público objetivo inicial de OUTFITER.
*   **[technical_architecture.md](./context/technical_architecture.md):** Diseño detallado del modelo de datos en PostgreSQL (con `pgvector` para similitud de prendas), arquitectura orientada a eventos (microservicios asíncronos), y la estrategia optimizada de procesamiento y entrega de imágenes.
*   **[ml_image_processing.md](./context/ml_image_processing.md):** Detalles sobre la canalización de procesamiento de imágenes con Machine Learning (detección con YOLOv8 y extracción de embeddings con CLIP).
*   **[user_stories_backlog.md](./context/user_stories_backlog.md):** Historias de usuario ágiles del proyecto detalladas por roles y prioridades (Core, Creators, Brands, Admin).
*   **[mvp_sprint_roadmap.md](./context/mvp_sprint_roadmap.md):** Hoja de ruta para el desarrollo del Producto Mínimo Viable (MVP) organizada en sprints.

---

## 🏗️ Arquitectura de un Vistazo

OUTFITER utiliza una **arquitectura híbrida basada en eventos** para garantizar que la experiencia de usuario sea fluida mientras la Inteligencia Artificial procesa las fotos en segundo plano:

```mermaid
graph TD
    Client[App Móvil: Flutter/React Native] -->|1. Request Upload| API_Gateway[AWS API Gateway / Nginx]
    API_Gateway -->|Direct Upload| S3_Ingest[S3 Bucket: Ingestas Temporales]
    API_Gateway -->|3. HTTP API| Feed_Service[Servicio de Posts & Feeds]
    Feed_Service -->|4. Publica PostCreated| Message_Broker[Message Broker]
    Message_Broker -->|5. Consume Evento| AI_Worker[AI Processing Worker: Python-PyTorch]
    AI_Worker -->|6. Descarga Imagen| S3_Ingest
    AI_Worker -->|7. Ejecuta CV / Detección| AI_Model_Server[YOLOv8 + CLIP]
    AI_Worker -->|8. Guarda Tags & Embeddings| Main_DB[(PostgreSQL + pgvector)]
    AI_Worker -->|9. Notifica Procesamiento Listo| FCM[Firebase Cloud Messaging]
    FCM -->|10. Push Notification| Client
```

---

## ⚙️ Tecnologías Propuestas

*   **Frontend:** Flutter o React Native (Mobile App).
*   **Backend Core:** FastAPI (Python) o Node.js / Go para microservicios.
*   **Base de Datos:** PostgreSQL con la extensión `pgvector` y `Redis` para caché de feeds.
*   **AI/ML:** Python (PyTorch), YOLOv8 (detección de objetos), y CLIP (embeddings vectoriales).
*   **Mensajería:** RabbitMQ o AWS SNS/SQS.
*   **Almacenamiento y CDN:** AWS S3 + AWS Lambda (Sharp Engine) + Cloudflare/CloudFront.
