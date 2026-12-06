# COREL cinemático — assets listos para integrar (60 %: 6 de 10 estaciones)

**Dónde están los frames:** rama `assets` de este repo (huérfana, sin historia de `main`): `git clone -b assets --single-branch <repo>` (~72 MB, 2193 archivos).
En `main` sólo quedan los manifests y los pósters (`delivery/NN-estacion/`).

Estaciones incluidas (180 frames cada una, verificadas: contiguas, sin costura entre jobs):
`02-moriah`, `03-sinai`, `04-sion`, `05-templo`, `07-cristo`, `08-pentecostes`. Pendientes: `01-eden`, `06-nehemias`, `09-venida`, `10-nueva_jerusalen` (mismo formato, llegan en una segunda entrega).

## Contenido de cada carpeta `NN-estacion/`
| archivo | uso |
|---|---|
| `webp960/f_000.webp … f_179.webp` | secuencia principal (960x540, WebP q75) — formato por defecto |
| `avif960/f_000.avif … f_179.avif` | misma secuencia en AVIF q50 (~30 % menos bytes; decodificación más lenta) |
| `poster_1280.webp / .avif / .jpg` | imagen fija de la estación = frame 0 (hero) a 1280x720: LCP, `prefers-reduced-motion` y fallback sin JS |
| `preview_24fps.mp4` | sólo revisión (no para el reproductor por scroll) |
| `manifest.json` | tamaños, patrón de nombres, índice COREL, centro de progreso, datos de render |
`index.json` (raíz): lista de estaciones, pesos y totales.

## Semántica
* `frame 0` = pose de reposo de la estación (la composición del póster). `1…179` = movimiento lento de cámara alejándose del reposo
  (parametrizado por longitud de arco, con ease). Bidireccional: el scroll hacia atrás recorre los mismos frames al revés.
* Cada estación es un clip **independiente**: no hay continuidad de cámara entre estaciones (la única secuencia continua probada es
  Moriah→Sinaí, entregada aparte en `results/transition/`). Entre estaciones usar el póster / el corte de sección existente.
* Mapeo sugerido dentro de la sección de la estación n: `t = clamp((p - centro_n) / ancho_n, 0, 1)` → `frame = round(t * 179)`,
  con `centro_n = (n-1)/9` (`corel_progress_center` en el manifest) y suavizado `K += (p-K)(1-e^{-7dt})` (mismo que producción).

## Presupuestos medidos (para dimensionar)
* Peso por estación: WebP 1,3–7,6 MB, AVIF 1,2–5,1 MB (180 frames). Total de estas 6: WebP 33,67 MB, AVIF 23,9 MB.
* Caché decodificada: 960x540x4 = 1,98 MiB/frame → **32 frames caben en 64 MiB**. El reproductor de referencia se mantuvo en 63,3 MiB.
* Ancho de banda: recorrer una estación entera en ~5 s pide ~1,3 MB (~2 Mbps). En 4G lenta (1,6 Mbps) no alcanza: usar AVIF,
  precargar desde la sección anterior o saltar frames (stride 2) en conexiones lentas.
* `reference_player_cine.js`: reproductor de prueba (canvas 2D, caché LRU de bitmaps con presupuesto, prefetch por velocidad,
  reduced-motion → póster). Midió 59–60 fps en escritorio. **Es un prototipo aislado**: leerlo como referencia, no copiar a producción
  sin revisión; espera el manifest global del prototipo, no estos manifests por estación. En móvil emulado sin GPU dio 14 fps → probar en
  teléfonos reales antes de decidir.

## Defectos conocidos (para no sorprenderse)
moriah: piedras del altar claras, humo liso · sinai: crestas puntiagudas, humo beige, tiendas de bloque (pipeline original) ·
sion: casas uniformes, la tienda del Arca no se lee · templo: la nube de gloria parece vapor, casa = caja, poco paralaje ·
cristo: primer plano muy oscuro, sin lámparas visibles · pentecostes: casas en bloque, lenguas de fuego estilizadas.
