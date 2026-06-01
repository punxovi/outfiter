# 📋 Product Backlog & Agile Specifications: OUTFITER

Este documento contiene la especificación de requerimientos en formato ágil para la aplicación y red social de outfits **OUTFITER**. Ha sido estructurado por un **Product Manager experto en metodologías ágiles**, tomando como base el análisis de necesidades técnicas y de negocio detalladas en [base.md](file:///c:/Users/bich0/OneDrive/Escritorio/apps%20moviles/OUTFITER/context/base.md).

---

## 🗺️ Mapa de Ruta del Producto (Product Roadmap)

El backlog se divide en tres épicas o módulos principales que guían la evolución del producto desde su MVP (mínimo producto viable enfocado en la base y propósito inicial) hasta su escalabilidad comercial de negocio:

```mermaid
graph TD
    A[OUTFITER MVP] --> B[Módulo 1: Usuarios Generales]
    B --> B1[Descubrimiento e Inspiración]
    B --> B2[Detección IA de Ropa]
    B --> B3[Compra Rápida]
    
    NO PROIRITARIO:
    A --> C[Módulo 2: Creadores de Contenido]
    C --> C1[Publicación Ágil con IA]
    C --> C2[Monetización de Afiliados]
    C --> C3[Panel de Analíticas]
    
    NO PROIRITARIO:
    A --> D[Módulo 3: Marcas Asociadas]
    D --> D1[Sincronización de Catálogos]
    D --> D2[UGC en Personas Reales]
    D --> D3[Métricas de Conversión]
```

---

## 1. Módulo 1: Usuarios Generales (Base y Propósito Inicial)
*Foco: Descubrir ropa, clonar estilos, encontrar prendas similares y comprar rápido.*

### 🟢 Historia de Usuario 1.1: Descubrimiento de Outfits por Estilos (Feed Personalizado)
> **Como** usuario general que busca inspiración diaria,  
> **Quiero** filtrar y seguir feeds basados en estilos específicos de vestir (Streetwear, Old Money, Minimalista, etc.) e interactuar con las publicaciones,  
> **Para** recibir contenido relevante alineado con mis preferencias personales en lugar de tener que buscar cuentas individuales.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Filtrar el feed principal por un estilo específico de vestir
  Dado que el usuario se encuentra en la pantalla de inicio ("Feed")
  Y el sistema muestra el carrusel de estilos disponibles (Streetwear, Old Money, Minimalista, etc.)
  Cuando el usuario hace clic sobre la etiqueta de estilo "Streetwear"
  Entonces el sistema debe recargar el feed de manera dinámica
  Y mostrar únicamente las publicaciones que contengan la etiqueta "Streetwear"
  Y el filtro seleccionado debe permanecer destacado visualmente.

Escenario: Seguir un estilo de vestir específico
  Dado que el usuario está explorando la sección de "Descubrir Estilos"
  Cuando el usuario hace clic en el botón "Seguir" en la categoría "Minimalista"
  Entonces el sistema debe guardar esta preferencia en el perfil del usuario
  Y priorizar los outfits con la etiqueta "Minimalista" en su feed principal personalizado ("Para Ti").

Escenario: Interactuar con un post guardándolo en favoritos
  Dado que el usuario visualiza una publicación que le gusta en el feed
  Cuando el usuario hace clic en el icono de "Guardar" (marcador)
  Entonces el sistema debe añadir el outfit a la colección guardada del usuario
  Y mostrar un mensaje de confirmación flotante "Guardado en tu closet virtual".
```

---

### 🟢 Historia de Usuario 1.2: Búsqueda y Filtrado de Outfits por Ocasión Específica
> **Como** usuario general que tiene un evento planificado,  
> **Quiero** buscar y filtrar ideas de outfits según la ocasión (Navidad, Aniversario, Entrevista, etc.),  
> **Para** vestir de manera adecuada y segura según el contexto social.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Búsqueda exitosa de outfits por ocasión
  Dado que el usuario está en la barra de búsqueda global
  Cuando el usuario escribe "Aniversario" y presiona buscar
  O selecciona la etiqueta rápida "Aniversario" en el explorador de categorías
  Entonces el sistema debe presentar una cuadrícula de posts de outfits categorizados bajo la ocasión "Aniversario"
  Y permitir ordenar los resultados por "Más populares" o "Más recientes".

Escenario: Búsqueda sin resultados de outfits por ocasión
  Dado que el usuario busca una ocasión muy inusual que no tiene publicaciones asociadas (ej. "Viaje a Marte")
  Cuando el sistema ejecuta la búsqueda
  Entonces el sistema debe mostrar una pantalla amigable de "Sin resultados"
  Y sugerir alternativas de ocasiones populares similares (ej. "Viajes", "Casual").
```

---

### 🟢 Historia de Usuario 1.3: Visualización de Prendas Detectadas en una Foto (Tags Interactivos)
> **Como** usuario general interesado en un outfit de una publicación,  
> **Quiero** ver etiquetas interactivas sobrepuestas en la imagen que identifiquen prendas individuales (chaqueta, pantalón, calzado),  
> **Para** identificar de forma desglosada los elementos que componen el look.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Tocar la foto para revelar los componentes del outfit
  Dado que el usuario está viendo el detalle de un post
  Cuando el usuario hace un toque simple ("tap") sobre la fotografía
  Entonces el sistema debe mostrar marcadores visuales (puntos interactivos) sobre cada prenda identificada (ej. Chaqueta, Pantalón, Zapatos)
  Y mostrar una pequeña tarjeta flotante en la base de la imagen con el resumen de las prendas detectadas.

Escenario: Tocar una etiqueta específica de prenda
  Dado que los puntos interactivos del outfit están visibles en pantalla
  Cuando el usuario hace clic en el punto interactivo correspondiente a "Chaqueta"
  Entonces el sistema debe resaltar visualmente ese marcador
  Y desplegar un panel inferior ("bottom sheet") con el nombre genérico, marcas y enlaces de compra rápida para esa chaqueta.
```

---

### 🟢 Historia de Usuario 1.4: Clonar Estilo con Prendas Similares (Recomendador de IA)
> **Como** usuario general que desea recrear un outfit pero cuenta con un presupuesto limitado,  
> **Quiero** ver múltiples alternativas de compra para una misma prenda detectada clasificadas por categorías (económicas, tiendas establecidas, premium),  
> **Para** clonar el estilo adaptándolo a mi capacidad económica.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Visualizar alternativas de compra para una prenda seleccionada
  Dado que el usuario ha abierto el detalle de una prenda específica (ej. "Pantalón de Lino")
  Cuando el sistema carga el panel de opciones de compra
  Entonces el sistema debe clasificar y mostrar las opciones en tres pestañas o secciones claras:
    | Categoría     | Criterio de Ordenamiento                       |
    | Económica     | Prendas similares al precio más bajo del mercado|
    | Tienda Oficial| Enlace directo al producto exacto del post     |
    | Alternativas  | Tiendas establecidas de gama media             |
  Y cada opción de producto debe mostrar foto miniatura, precio y nombre de la tienda proveedora.
```

---

### 🟢 Historia de Usuario 1.5: Compra Rápida mediante Redirección Directa
> **Como** usuario general decidido a adquirir una prenda de un outfit,  
> **Quiero** hacer clic en el enlace de la opción seleccionada y ser redirigido directamente a la tienda del proveedor,  
> **Para** completar el proceso de checkout de forma rápida y sin pasos redundantes en la app.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Redirección externa para compra de prenda
  Dado que el usuario tiene abierto el panel de opciones de compra de una prenda
  Cuando el usuario hace clic en la opción "Comprar en Zara ($39.99)"
  Then el sistema debe abrir el navegador del dispositivo móvil directamente en la URL específica del producto en Zara
  Y registrar la métrica de redirección ("click_out") con el ID de usuario, post e ID de producto para analíticas de rendimiento.
```

---

## 2. Módulo 2: Creadores de Contenido (Escalabilidad)
*Foco: Subir posts ágilmente, construir comunidad y generar ingresos por enlaces de afiliación.*

### 🟡 Historia de Usuario 2.1: Publicación Rápida de Outfit con Detección Automática por IA
> **Como** creador de contenido de moda que sube fotos constantemente,  
> **Quiero** cargar una foto de mi outfit y que la IA identifique automáticamente los tipos de prenda, marcas y sugiera los enlaces de compra,  
> **Para** poder publicar mis fotos en segundos sin tener que buscar y enlazar manualmente cada prenda.

```mermaid
sequenceDiagram
    participant Creador
    participant App
    participant Motor_IA
    participant BD_Productos
    
    Creador->>App: Sube foto del outfit
    App->>Motor_IA: Procesa imagen (Computer Vision)
    Note over Motor_IA: Detecta Chaqueta, Pantalón y Calzado
    Motor_IA->>BD_Productos: Busca prendas similares en catálogo
    BD_Productos-->>Motor_IA: Devuelve links y precios
    Motor_IA-->>App: Retorna propuestas etiquetadas
    App->>Creador: Muestra borrador del post con etiquetas sugeridas
    Creador->>App: Confirma y publica
```

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Flujo feliz de carga y detección exitosa de la IA
  Dado que el creador de contenido presiona el botón "Nuevo Post"
  Cuando selecciona una fotografía de su galería y hace clic en "Siguiente"
  Entonces el sistema debe procesar la imagen mediante el servicio de IA en menos de 3 segundos
  Y mostrar en pantalla la foto con marcas predictivas en la chaqueta, pantalón y zapatos detectados
  Y pre-cargar una lista de enlaces sugeridos relacionados con esas prendas.

Escenario: Edición manual de etiquetas erróneas o inexactas de la IA
  Dado que el sistema ha sugerido etiquetas automáticas sobre la foto del creador
  Cuando el creador nota que la IA identificó una chaqueta de cuero como "Chaqueta de Mezclilla"
  Y hace clic sobre el punto de etiqueta para editarlo
  Entonces el sistema debe permitirle buscar manualmente la marca o categoría correcta
  Y actualizar el enlace de compra asociado antes de finalizar la publicación.
```

---

### 🟡 Historia de Usuario 2.2: Configuración de Enlaces de Afiliación Propios
> **Como** creador de contenido que desea rentabilizar su trabajo e influencia,  
> **Quiero** ingresar mis propios enlaces de afiliación (ej. Amazon Associates, rewardStyle) en las etiquetas de mis prendas publicadas,  
> **Para** recibir comisiones directas cuando mis seguidores compren usando mis posts.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Reemplazar enlace estándar por enlace de afiliado personal
  Dado que el creador está en la pantalla de revisión de etiquetas del post
  Cuando hace clic en el botón de edición de un enlace sugerido de compra
  Y selecciona la opción "Usar mi enlace de afiliado"
  Y pega su link personalizado (ej. "https://amzn.to/afiliado123")
  Entonces el sistema debe validar que la estructura del link de afiliado corresponda a una tienda soportada
  Y asociar ese enlace específico para cualquier clic derivado de esa publicación para ese creador.
```

---

### 🟡 Historia de Usuario 2.3: Panel de Control de Analíticas de Rendimiento (Métricas e Ingresos)
> **Como** creador de contenido profesional,  
> **Quiero** visualizar un panel de control con métricas de visitas, clics en prendas e ingresos estimados por mis afiliaciones,  
> **Para** medir la rentabilidad de mis publicaciones y comprender qué estilos funcionan mejor con mi audiencia.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Acceder al panel de analíticas del creador
  Dado que el usuario ha iniciado sesión en su cuenta de tipo "Creador de Contenido"
  Cuando ingresa a la pestaña "Mis Estadísticas" desde su perfil
  Entonces el sistema debe cargar un panel visual estructurado que muestre:
    | Métrica             | Descripción                                          |
    | Clics Totales       | Número de redirecciones a tiendas desde sus posts.   |
    | Tasa de Conversión  | Porcentaje de clics vs vistas de posts.             |
    | Ingresos Estimados  | Dinero acumulado por comisiones de afiliados (USD).  |
  Y permitir filtrar estas estadísticas por rangos de tiempo (Últimos 7 días, Últimos 30 días, Anual).
```

---

## 3. Módulo 3: Marcas Asociadas (Escalabilidad)
*Foco: Conseguir ventas directas y mostrar ropa en personas reales.*

### 🔴 Historia de Usuario 3.1: Catálogo de Productos Indexados para Posicionamiento Automático
> **Como** marca asociada en el ecosistema OUTFITER,  
> **Quiero** sincronizar mi catálogo de inventario activo mediante API o feed XML/JSON con la plataforma,  
> **Para** que la IA de la aplicación sugiera mis productos oficiales y existencias en tiempo real como opciones de compra en las publicaciones de los usuarios.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Sincronización diaria exitosa del catálogo de la marca
  Dado que la marca asociada ha configurado la URL de su feed XML de catálogo en su panel de administración
  Cuando el cronjob diario de sincronización se ejecuta a la medianoche
  Entonces el sistema debe importar los datos actualizados de productos (nombre, SKU, precio, stock, URL, imagen)
  Y mapear automáticamente las prendas en el motor de indexación de IA de la plataforma
  Y registrar en el log el número de productos sincronizados y posibles errores de formato.
```

---

### 🔴 Historia de Usuario 3.2: Galería de "Ropa en Personas Reales" (User Generated Content)
> **Como** marca asociada que busca convencer a nuevos compradores,  
> **Quiero** vincular posts públicos de usuarios reales vistiendo mis productos en la ficha informativa de mi catálogo dentro de la app,  
> **Para** que los potenciales clientes verifiquen el aspecto real y caída de la prenda fuera de las fotos tradicionales de estudio.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Vincular post de usuario a la ficha de producto de la marca
  Dado que un usuario publica un outfit y etiqueta el "Vestido Rojo Plisado" de la marca oficial "H&M"
  Cuando un cliente potencial abre la ficha del "Vestido Rojo Plisado" en el buscador de la marca
  Entonces el sistema debe mostrar una galería titulada "Así lo lucen nuestros usuarios"
  Y presentar carruseles de las fotos de usuarios reales que vistieron dicho vestido
  Y permitir hacer clic en cualquiera de ellas para abrir la publicación original y ver el outfit completo.
```

---

### 🔴 Historia de Usuario 3.3: Panel de Analíticas de Ventas y Conversión de Marca
> **Como** administrador de una marca asociada interesada en medir su retorno de inversión (ROI),  
> **Quiero** acceder a un panel donde se desglose qué posts, creadores y estilos de moda están generando la mayor cantidad de ventas directas a mi tienda,  
> **Para** optimizar mis campañas y presupuestos de patrocinio dentro de la aplicación.

#### Criterios de Aceptación (Gherkin):
```gherkin
Escenario: Consultar reporte de conversión de marca
  Dado que el administrador de la marca ha iniciado sesión en el Portal de Marcas
  Cuando hace clic en "Reportes de Conversión" y selecciona el período "Mes en curso"
  Entonces el sistema debe generar una gráfica interactiva de embudo mostrando:
    1. Vistas de posts etiquetados con productos de la marca
    2. Clics de redirección a la tienda en línea
    3. Conversiones/Ventas totales confirmadas por el pixel de seguimiento
  Y desplegar una lista de los top 5 creadores de contenido que mayor volumen de ventas generaron para la marca en ese mes.
```

---

## 💡 Matriz de Priorización de Historias de Usuario (Método MoSCoW)

Para asegurar un lanzamiento exitoso y controlado, organizamos el backlog de la siguiente manera:

| Prioridad | ID Historia | Título de la Historia | Módulo |
| :--- | :--- | :--- | :--- |
| **Must Have (Obligatorio)** | US1.1 | Descubrimiento de Outfits por Estilos (Feed) | Usuarios Generales |
| **Must Have (Obligatorio)** | US1.3 | Visualización de Prendas Detectadas (Tags) | Base MVP |
| **Must Have (Obligatorio)** | US1.5 | Compra Rápida por Redirección Directa | Base MVP |
| **Should Have (Deseable)** | US1.2 | Búsqueda y Filtrado por Ocasión | Usuarios Generales |
| **Should Have (Deseable)** | US1.4 | Clonar Estilo con prendas similares (IA) | Base MVP |
| **Should Have (Deseable)** | US2.1 | Publicación Rápida con IA | Creadores de Contenido |
| **Could Have (Podría)** | US2.2 | Configuración de Enlaces de Afiliación Propios | Creadores de Contenido |
| **Could Have (Podría)** | US3.1 | Catálogo de Productos Indexados (API) | Marcas Asociadas |
| **Could Have (Podría)** | US3.2 | Galería UGC de "Ropa en Personas Reales" | Marcas Asociadas |
| **Won't Have (Futuro)** | US2.3 | Panel de Analíticas del Creador | Creadores de Contenido |
| **Won't Have (Futuro)** | US3.3 | Panel de Conversión y Ventas de Marca | Marcas Asociadas |

> [!NOTE]
> **Definición de MVP (Mínimo Producto Viable):**  
> El lanzamiento inicial de OUTFITER se enfocará exclusivamente en los **Must Have** y **Should Have** del Módulo 1. Esto permite validar la tecnología central de reconocimiento de imágenes por IA y la aceptación del usuario respecto a la redirección de compra antes de activar las funciones complejas de monetización de afiliados y portales multi-tenant para marcas.

> [!TIP]
> **Métrica Clave a Validar en el MVP (North Star Metric):**  
> **Click-Through Rate (CTR) de Compra:** El porcentaje de usuarios que abren el panel de una prenda detectada y hacen clic en al menos una de las alternativas de compra sugeridas.
