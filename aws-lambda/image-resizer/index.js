/**
 * ============================================================================
 * 👗 OUTFITER: AWS LAMBDA IMAGE RESIZER PIPELINE
 * Tec: Node.js 18+ & Sharp & AWS SDK v3
 * ============================================================================
 *
 * Este microservicio serverless se activa automáticamente al detectarse un
 * objeto creado en el bucket de S3 temporal ('temp/').
 *
 * Realiza las siguientes tareas:
 * 1. Descarga la imagen original.
 * 2. Genera 3 variantes optimizadas:
 *    - thumbnail (300px de ancho, WebP, Q=80) -> Para grillas de perfiles y vistas compactas.
 *    - feed_card (800px de ancho, WebP, Q=85) -> Para el scroll principal del feed.
 *    - fullscreen (1600px de ancho, WebP, Q=90) -> Para detalles y zoom táctil.
 * 3. Almacena las variantes en el bucket de distribución público.
 */

const { S3Client, GetObjectCommand, PutObjectCommand } = require("@aws-sdk/client-s3");
const sharp = require("sharp");

// Inicializar cliente de S3. En AWS Lambda, las credenciales e IAM Role se inyectan automáticamente.
const s3 = new S3Client({});

// Definición de las variantes a generar
const RESIZE_CONFIGS = [
  { name: "thumbnail", width: 300, quality: 80 },
  { name: "feed_card", width: 800, quality: 85 },
  { name: "fullscreen", width: 1600, quality: 90 }
];

exports.handler = async (event) => {
  console.log("=== INICIANDO PIPELINE DE PROCESAMIENTO DE IMÁGENES OUTFITER ===");
  
  // Extraer información del evento S3
  const bucket = event.Records[0].s3.bucket.name;
  const srcKey = decodeURIComponent(event.Records[0].s3.object.key.replace(/\+/g, " "));

  console.log(`Bucket de origen: ${bucket}`);
  console.log(`S3 Key de origen: ${srcKey}`);

  // 1. Evitar bucles de ejecución recursivos.
  // Solo procesamos archivos que ingresan en la carpeta temporal 'temp/'
  if (!srcKey.startsWith("temp/")) {
    console.log(`[IGNORADO] El archivo '${srcKey}' no se encuentra en 'temp/'. Omitiendo procesamiento.`);
    return { statusCode: 200, body: "Omitido: Carpeta no temporal." };
  }

  try {
    // 2. Descargar el archivo binario original de S3
    const getResponse = await s3.send(new GetObjectCommand({
      Bucket: bucket,
      Key: srcKey
    }));

    // Convertir el stream de S3 en un Buffer para Sharp
    const chunks = [];
    for await (const chunk of getResponse.Body) {
      chunks.push(chunk);
    }
    const inputBuffer = Buffer.concat(chunks);

    console.log(`Imagen original descargada con éxito. Tamaño del buffer: ${inputBuffer.length} bytes.`);

    // 3. Extraer el UUID o nombre del archivo para armar el path de salida
    // ej: 'temp/abc-123-xyz.jpg' -> filename = 'abc-123-xyz'
    const filenameWithExt = srcKey.split("/").pop();
    const filename = filenameWithExt.substring(0, filenameWithExt.lastIndexOf(".")) || filenameWithExt;

    // El bucket de salida puede ser el mismo o uno dedicado a assets públicos.
    // Para simplificar, usaremos el mismo bucket pero con prefijo 'public/posts/{filename}/'
    const destFolder = `public/posts/${filename}`;

    console.log(`Generando variantes en la carpeta de destino: ${destFolder}/`);

    // Instancia base de Sharp para evitar recargar el buffer
    const pipeline = sharp(inputBuffer);
    const metadata = await pipeline.metadata();
    console.log(`Dimensiones de la imagen original: ${metadata.width}px x ${metadata.height}px (Formato: ${metadata.format})`);

    // 4. Iterar y procesar cada resolución de manera asíncrona concurrente
    const uploadPromises = RESIZE_CONFIGS.map(async (config) => {
      console.log(`[PROCESANDO] Generando variante '${config.name}' (${config.width}px de ancho)...`);

      // Redimensionar si la imagen original es más grande que el tamaño objetivo,
      // manteniendo siempre la relación de aspecto original (sin estirar).
      let resizedBuffer = await pipeline
        .clone()
        .resize({
          width: config.width,
          withoutEnlargement: true // No agranda imágenes pequeñas para evitar pixelación
        })
        .webp({ quality: config.quality }) // Forzar formato WebP con compresión de última generación
        .toBuffer();

      const destKey = `${destFolder}/${config.name}.webp`;

      // Subir variante a S3 con cabeceras de caché agresivas e inmutables
      await s3.send(new PutObjectCommand({
        Bucket: bucket,
        Key: destKey,
        Body: resizedBuffer,
        ContentType: "image/webp",
        CacheControl: "public, max-age=31536000, immutable" // 1 año de caché en navegador y CDN
      }));

      console.log(`[COMPLETADO] Subido exitosamente a S3: ${destKey} (${resizedBuffer.length} bytes)`);
      return { variant: config.name, key: destKey };
    });

    // Esperar a que se completen todas las subidas de variantes
    const results = await Promise.all(uploadPromises);
    console.log("=== VARIANTES GENERADAS CON ÉXITO ===", results);

    // 5. Opcional/Recomendado: Aquí se podría disparar un webhook al backend
    // o publicar un mensaje en SNS para notificar al backend que finalizó el procesamiento.
    // Por motivos de robustez del MVP, el backend FastAPI valida la existencia de los assets
    // o actualiza el estado.
    
    return {
      statusCode: 200,
      body: JSON.stringify({
        message: "Pipeline de imágenes completado con éxito.",
        original: srcKey,
        variants: results
      })
    };

  } catch (error) {
    console.error("[ERROR] Error crítico en el pipeline de procesamiento de imágenes:", error);
    throw error;
  }
};
