# COREL — entrega HD (segunda entrega, BRIEF-render-HD)

Rama `assets-hd` del repo. Contenido:
- `corel-assets-hd/` — exactamente el formato del brief: `index.json` + una carpeta por estación `NN-nombre/` con
  `manifest.json`, `h1080/f_000..f_239.{webp,avif}` (1920x1080), `v1280/f_000..f_239.{webp,avif}` (720x1280, cámara vertical propia),
  `depth/` (480x270) y `depth-v/` (180x320): PNG gris 8 bits, blanco = cerca (1 m), negro = lejos (20 km) o cielo.
- `review/` — fuera de la carpeta de entrega: MP4 de revisión (24 fps), hojas de contacto y verificación por estación.

Las estaciones se publican según se terminan; `index.json` lista solo las ya completas y verificadas.

## Importar en la web
1. Descargar la rama: botón *Code → Download ZIP* estando en la rama `assets-hd`, o
   `git clone --depth 1 --branch assets-hd <url-del-repo>`.
2. `node herramientas/cine-sync.mjs RUTA/corel-assets-hd v2`

## Verificación por estación (review/verify_hd_<estación>.json y report/)
240 frames contiguos por variante y formato, tamaño exacto, ningún archivo > 25 MiB, sin costuras entre bloques de render
(cociente borde/interior ≈ 1), sin parpadeo (frames atípicos por segunda diferencia), peso medio por frame frente al presupuesto del brief.
