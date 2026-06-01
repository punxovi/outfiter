# 📅 Roadmap de Desarrollo del MVP: OUTFITER (4 Sprints)

Este documento presenta el **Plan de Trabajo y Roadmap Ágil** para la construcción del Mínimo Producto Viable (MVP) de **OUTFITER**. Ha sido estructurado por un **Scrum Master y Gestor de Proyectos Tecnológicos Senior**, diseñado específicamente para la dupla de ingenieros del equipo: **punxovi** (especialista en Frontend/Mobile App) y **plonker** (especialista en Backend/ML/Infraestructura) para ejecutarse en **8 semanas**.

### 🎯 Hipótesis Core a Validar
> *"La automatización de la detección de prendas por IA y la sugerencia inmediata de enlaces de compra (ordenados por precios oficiales y alternativas económicas) reduce la fricción del usuario y fomenta la conversión de compra directa."*

```mermaid
gantt
    title Cronograma de Sprints MVP (8 Semanas)
    dateFormat  YYYY-MM-DD
    section Sprint 1
    Infraestructura y Subida Directa :active, 2026-06-01, 14d
    section Sprint 2
    Feed de Estilos y Navegación       : 14d
    section Sprint 3
    Pipeline de IA y Detección         : 14d
    section Sprint 4
    Búsqueda Visual y Telemetría       : 14d
```

---

## 🏃‍♂️ Sprint 1 (Semanas 1-2): Cimientos y Subida Directa de Imágenes

### 🎯 Objetivo del Sprint (Sprint Goal)
Establecer la infraestructura de base de datos relacional, configurar el almacenamiento seguro en AWS S3 y habilitar el flujo de subida directa de imágenes en segundo plano desde el dispositivo móvil.

### 📋 Lista de Tareas Técnicas Prioritarias

#### 📱 Desarrollador: punxovi (Frontend / Mobile App)
*   **Configuración del Boilerplate:** Inicializar el proyecto móvil (Flutter o React Native) y configurar la arquitectura de estados (ej. BLoC o Provider/Redux) y enrutamiento.
*   **Selector de Medias:** Diseñar e integrar la interfaz de usuario para seleccionar fotografías desde la galería del dispositivo o tomar una nueva foto usando la cámara.
*   **Integración de Carga Directa (S3):** Implementar la lógica para solicitar una URL firmada (Presigned URL) al backend y realizar el upload directo mediante HTTP PUT al bucket de inyección temporal de S3.

#### ⚙️ Desarrollador: plonker (Backend / ML / Infraestructura)
*   **Modelado de la Base de Datos:** Instanciar la base de datos PostgreSQL, habilitar la extensión `pgvector` y crear las tablas de base: `users`, `posts`, `styles`, `post_styles`.
*   **Generador de URLs Firmadas:** Desarrollar el servicio HTTP que valida credenciales de usuario y expide URLs pre-firmadas seguras de AWS S3 para subida directa.
*   **Pipeline Serverless de Procesamiento:** Configurar el trigger de AWS Lambda con la librería `Sharp` en Node.js que detecta la subida de un nuevo archivo en el bucket S3 temporales, lo redimensiona a 3 resoluciones optimizadas (`thumbnail`, `feed_card`, `fullscreen`) y lo guarda en el bucket público de S3 en formato WebP.

### 📦 Entregables Esperados
*   Estructura base de base de datos operativa y configurada en la nube (ej. Supabase o AWS RDS).
*   Flujo de subida funcional: El usuario selecciona una foto de su móvil, esta se sube directamente a S3 en formato optimizado en menos de 2 segundos, y queda guardada con estado preliminar en la base de datos.

---

## 🏃‍♂️ Sprint 2 (Semanas 3-4): Feed de Outfits y Descubrimiento de Estilos

### 🎯 Objetivo del Sprint (Sprint Goal)
Desarrollar el feed de navegación principal estructurado y categorizado por estilos (Streetwear, Y2K, Minimalista, etc.) permitiendo a los usuarios comunes interactuar y guardar outfits en sus colecciones virtuales.

### 📋 Lista de Tareas Técnicas Prioritarias

#### 📱 Desarrollador: punxovi (Frontend / Mobile App)
*   **Interfaz de Feed por Estilos:** Diseñar e implementar el Feed Principal, añadiendo el carrusel de filtros de estilos superior (Minimalista, Y2K, etc.) que permite cambiar la temática dinámicamente.
*   **Scroll Infinito y Caching:** Desarrollar scroll infinito reactivo consumiendo la API del feed. Añadir almacenamiento temporal en el cliente para navegación fluida sin conexión intermedia.
*   **Interacciones y Closet Virtual:** Diseñar y programar los botones de "Like" (corazón) y "Guardar en Closet" (marcador) con animaciones micro-interactivas.

#### ⚙️ Desarrollador: plonker (Backend / ML / Infraestructura)
*   **Poblamiento de Datos Semilla (Seeding):** Poblar la tabla `styles` con las etiquetas principales y crear un script de generación de 50 posts de ejemplo categorizados para pruebas de rendimiento.
*   **Endpoints de Consulta y Likes:** 
    *   Desarrollar el endpoint `GET /posts` que soporta paginación por cursor e integra filtros de estilo (`GET /posts?style=streetwear`).
    *   Desarrollar endpoints transaccionales `POST /posts/:id/like` y `POST /posts/:id/save` que modifiquen de forma segura el grafo social.

### 📦 Entregables Esperados
*   Aplicación móvil con navegación funcional del feed principal.
*   Paso dinámico de estilos en el feed cargando contenido bajo demanda en menos de 200ms.
*   Lógica operativa para que los usuarios puedan guardar sus posts favoritos en su biblioteca personal ("Closet Virtual").

---

## 🏃‍♂️ Sprint 3 (Semanas 5-6): Pipeline de IA y Detección de Prendas

### 🎯 Objetivo del Sprint (Sprint Goal)
Integrar el procesamiento asíncrono de Inteligencia Artificial en el backend para aislar prendas (chaqueta, pantalones, zapatos) de forma automática al publicar fotos y mostrarlas en la interfaz del cliente.

### 📋 Lista de Tareas Técnicas Prioritarias

#### 📱 Desarrollador: punxovi (Frontend / Mobile App)
*   **Capa de Marcadores Interactivos (Tags):** Crear la vista de superposición que dibuja puntos marcadores dinámicos sobre la foto basándose en coordenadas JSON normalizadas (`x`, `y`) enviadas por el backend.
*   **Panel Desplegable de Prenda (Bottom Sheet):** Diseñar el panel inferior deslizante que aparece al hacer tap en un marcador interactivo, mostrando de forma ordenada el resumen del componente detectado.
*   **Vista de Carga Asíncrona:** Implementar el estado visual de "procesamiento" para publicaciones recién subidas, bloqueando temporalmente el botón de interacción hasta que la cola de IA finalice.

#### ⚙️ Desarrollador: plonker (Backend / ML / Infraestructura)
*   **Worker en Python y Broker:** Levantar un servidor secundario de ejecución en Python y configurarlo para escuchar tareas asíncronas a través de una cola de mensajería (ej. RabbitMQ o Redis/Celery).
*   **Detección de Ropa (YOLO):** Implementar la inferencia con el modelo pre-entrenado YOLOv8 en moda. El worker toma la imagen de S3, extrae las coordenadas de las cajas delimitadoras de las prendas y las clasifica.
*   **Estructura de Detecciones:** Almacenar en la base de datos en la tabla `detected_items` la categoría de ropa, el porcentaje de confianza y la máscara espacial.

### 📦 Entregables Esperados
*   Servidor Worker (Python) procesando imágenes en segundo plano.
*   App móvil capaz de desplegar marcadores dinámicos e interactivos en los lugares exactos donde la IA detectó las prendas al hacer tap en la foto.

---

## 🏃‍♂️ Sprint 4 (Semanas 7-8): Búsqueda Vectorial, Compra y Telemetría

### 🎯 Objetivo del Sprint (Sprint Goal)
Completar la lógica de búsqueda por similitud visual de productos usando embeddings vectoriales, conectar el flujo de redirección directa y habilitar el registro de telemetría de conversión para validar la hipótesis de negocio.

### 📋 Lista de Tareas Técnicas Prioritarias

#### 📱 Desarrollador: punxovi (Frontend / Mobile App)
*   **Enlaces de Compra en UI:** Pintar en el bottom sheet de cada prenda las opciones de compra clasificadas en Tiers (Tienda Oficial, Alternativa Económica, Alternativas).
*   **Redirección y WebView Seguro:** Configurar la apertura de los enlaces de compra externa en un navegador seguro embebido dentro de la app (In-App Browser).
*   **Métricas de Click-Through Rate (CTR):** Disparar llamadas de analítica silenciosas al backend (`POST /telemetry/click`) cada vez que un usuario haga clic en un enlace para medir el éxito del MVP.

#### ⚙️ Desarrollador: plonker (Backend / ML / Infraestructura)
*   **Seeding del Catálogo & Embeddings:** Generar embeddings vectoriales con **CLIP** o **DINOv2** para un catálogo semilla de 1000 productos reales (de marcas conocidas y de gama económica) y almacenarlos en la tabla `products` en PostgreSQL.
*   **Búsqueda Vectorial con `pgvector`:** Desarrollar la lógica de emparejamiento usando consulta de similitud de cosenos en `pgvector`, filtrada por el tag de categoría asignado en el Sprint 3.
*   **Endpoint de Telemetría:** Crear la API de registro de clics de compra con geolocalización básica e ID de usuario para auditoría de métricas de conversión.

### 📦 Entregables Esperados
*   Pipeline de IA completo en producción: Foto -> IA extrae prendas -> Vectorial asocia links de compra en segundos.
*   Redirección exitosa a tiendas externas Zara/Amazon con links de prueba.
*   Base de datos recolectando datos de telemetría listos para calcular la métrica North Star del MVP: **Click-Through Rate (CTR) de Compra**.
*   **MVP Finalizado y empaquetado para distribución Beta cerrada.**

---

## ⚖️ Asignación de Roles y Capacidad (Velocity)

Contando con la dupla de desarrolladores **punxovi** y **plonker**, la asignación de responsabilidades se divide para evitar cuellos de botella y maximizar el paralelismo:

```mermaid
gantt
    title Matriz de Responsabilidades (punxovi vs plonker)
    dateFormat  YYYY-MM-DD
    section punxovi (Mobile & Frontend)
    UI Base & S3 Upload             :active, 2026-06-01, 14d
    Feed & Interacciones Estilos     : 14d
    Overlay de Tags & Bottom Sheet    : 14d
    Links de Compra & Telemetría App : 14d
    
    section plonker (Backend, ML & Infra)
    BD & Presigned URLs            :active, 2026-06-01, 14d
    APIs del Feed & Likes            : 14d
    Worker ML & YOLOv8 Inferencia    : 14d
    Catálogo Semilla, pgvector & Logs: 14d
```

> [!IMPORTANT]
> **Definición de Terminado (Definition of Done - DoD):**  
> Una tarea se considera "Terminada" únicamente si cuenta con:
> 1. Código revisado por el otro miembro del equipo.
> 2. Pasa las pruebas de integración básicas locales.
> 3. Está desplegado en la rama de staging/testing y verificado en un dispositivo físico.
