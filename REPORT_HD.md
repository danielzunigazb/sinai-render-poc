# COREL — entrega HD (BRIEF-render-HD): informe final (7-dic-2026)

## Resultado
**Las 10 estaciones están renderizadas, verificadas y publicadas** en la rama `assets-hd` de este repo (último commit `cbcd93b`).
Coste $0: CPU de GitHub Actions en el repo público y la GPU gratuita de Kaggle (sólo Pentecostés).

* `corel-assets-hd/index.json` = `{"version":"hd-v1","stations":[{dir,station,corel_index}]}` con las 10 estaciones (01-eden … 10-nueva_jerusalen).
* Cada estación tiene:
  * `manifest.json` = `{"station","corel_index","frames":240,"hero_frame":0,"variants":["h1080","v1280"],"depth":true}`.
  * `h1080/` (1920x1080) y `v1280/` (720x1280): `f_000..f_239` en WebP q75 y AVIF q50 (480 archivos por variante).
  * `depth/` (480x270) y `depth-v/` (180x320): PNG gris de 8 bits, blanco = cerca.
* Dentro de `corel-assets-hd` no hay .git, mp4, PNG de trabajo ni archivos de Blender.
* Ningún archivo de la rama supera 25 MiB. Edén se volvió a codificar: su MP4 de revisión medía 26,2 MiB y ahora mide 23,0 MiB.
* Material de revisión **fuera** de la carpeta, en `review/`:
  * MP4 a 24 fps por estación y variante.
  * Hojas de contactos.
  * `verify_hd_<estación>.json`.
* Tamaño total: `corel-assets-hd` 605 MB, `review/` 176 MB.

## Estaciones
| # | estación | dispositivo · spp | WebP h1080 KB/frame (máx.) | WebP v1280 | AVIF h1080 / v1280 | horas de render (h+v) | MB en disco (con depth) | cociente borde/interior h/v | assets-hd |
|---|---|---|---|---|---|---|---|---|---|
| 1 | eden | CPU · 24 | **170,8** (192,4) | 70,9 | 114,2 / 48,4 | 24,7 | 108,3 | 1,007 / 1,033 | 4bc6435 |
| 2 | moriah | CPU · 24 | 137,4 (157,9) | 64,4 | 91,8 / 45,3 | 19,8 | 87,9 | 1,032 / 1,039 | b37f02b |
| 3 | sinai | CPU · 24 | 138,3 (171,9) | 58,2 | 93,9 / 39,6 | 25,7 | 85,6 | 1,063 / 1,125 | 3b552d7 |
| 4 | sion | CPU · 24 | 113,7 (119,7) | 42,4 | 83,2 / 32,9 | 20,7 | 70,4 | 1,034 / 0,987 | f0f0707 |
| 5 | templo | CPU · 24 | 118,4 (122,8) | 50,3 | 87,2 / 36,3 | 23,6 | 73,8 | 1,045 / 1,027 | 1eae344 |
| 6 | nehemias | CPU · 24 | 43,7 (51,1) | 15,0 | 36,9 / 13,1 | 22,5 | 28,8 | 1,003 / 1,000 | 52fe2ff |
| 7 | cristo | CPU · 24 | 27,3 (31,1) | 9,4 | 25,0 / 9,5 | 14,1 | 19,7 | 1,021 / 1,026 | cbcf8f4 |
| 8 | pentecostes | GPU Kaggle T4 x2 · 24 | 66,4 (71,1) | 25,5 | 54,1 / 22,4 | 1,5 (GPU) | 44,4 | 1,015 / 1,011 | a20f39e |
| 9 | venida | CPU · 16 | 43,6 (45,1) | 27,0 | 30,7 / 20,8 | 66,8 | 38,3 | 1,014 / 1,022 | cbcd93b |
| 10 | nueva_jerusalen | CPU · 24 | 76,3 (89,4) | 21,9 | 58,0 / 16,9 | 11,6 | 46,5 | 1,040 / 1,043 | 0daf4e0 |

Horas de render de lo entregado: **229,6 h de CPU** en Actions y **1,5 h de GPU** en Kaggle.
No incluyen los renders descartados (los primeros de Sion y Templo, los frames 19–164 de Sinaí y el run de Nehemías cancelado); sus horas no se sumaron.
Fuentes de las cifras: `results/hd/report_*.json` y `results/hd/verify_hd_*.json`.

## Verificación (en todas las estaciones)
* **Completitud:** 240/240 frames en las dos variantes y en los dos formatos, más el depth.
* **Parpadeo:** ningún frame con salto anómalo de luminancia (segunda diferencia con z > 6) en ninguna variante. El script de publicación se niega a publicar si alguna estación no cumple.
* **Costuras:**
  * Entre los jobs de render, el cociente diferencia en el borde / diferencia en el interior queda entre 0,99 y 1,13.
  * Donde una estación junta frames de varios runs (Sinaí, Venida), la diferencia entre frames sigue igual a ambos lados de la unión.
* **Saltos verticales de cámara:** se midió directamente la sacudida en altura de la cámara (máx. |d²z|) de cada recorrido. Todas quedan ≤ 0,02 m y suaves después de la corrección.
* **Revisión visual:** hoja de contactos de cada estación, con el sujeto del vertical en el tercio superior, por encima del panel de texto que tapa el 45 % inferior.

## Avisos
* **Edén supera el umbral de revisión de 150 KB/frame** (WebP h1080: 170,8 de media, 192,4 de máximo). Revisado al 100 %: es detalle real de hierba, no ruido. Se entrega así.
* **Picos sobre 150 KB:** algunos frames sueltos de Moriah (máx. 157,9) y Sinaí (máx. 171,9, arena en primer plano) también lo pasan, con medias por debajo.
* **Venida va a 16 spp** (las demás a 24), por coste: en CPU son 761 s por frame en h1080. Con el denoiser no se ve ruido.
* **Pentecostés se renderizó en GPU** y el resto en CPU, sin mezclar dispositivos dentro de una estación. La diferencia media GPU/CPU medida es 1,65/255.
* **Ningún archivo supera 25 MiB.**

## Decisiones
Detalle en el README, sección «HD batch decisions».
* Cámara vertical separada por estación (`stations/<st>/hd.json`), no un recorte.
* Cristo, primer plano más claro (exposición 0,0 → 1,2).
* Depth entregado en todas.
* WebP método 6.
* Kaggle T4 x2 para descargar la cola de Actions, con una sola sesión de GPU a la vez.
* Sinaí, elevación local de la cámara sobre el terreno lejano.
* Altura de cámara suavizada en Sion, Templo y Nehemías.
* Guarda de verificación en la publicación.
* MP4 de revisión con tope de bitrate (18 Mb/s) para no pasar de 25 MiB.

## Errores y cómo se corrigieron
1. **Sinaí, cuña negra en los frames 72–77 de h1080.** La cámara pasaba a 0,05–0,4 m de la malla del terreno lejano. El recorrido se corrigió con una elevación suave (máx. 2,38 m) y los frames 19–164 se volvieron a renderizar.
2. **Saltos verticales sobre terreno en terrazas** (Sion, Templo, Nehemías). La cámara copiaba cada escalón del suelo; Templo saltaba 1,4 px por frame.
   * Se escribe una altura absoluta suavizada (`scripts/smooth_path_z.py`) y se renderizaron las tres estaciones completas de nuevo.
   * Sion ya estaba publicada y se reemplazó.
   * La primera versión del script subía el frame 0 (el hero) 1,3 m. Se corrigió: los extremos quedan fijos y nunca se sube por encima del recorrido original.
3. **Error mío: una copia de Sinaí sin verificar (y con defectos) se coló en dos publicaciones**, porque la publicación copia toda la carpeta de staging.
   * Se retiró (assets-hd `9c309dd`).
   * `push_assets_hd.sh` ahora se niega a publicar si alguna estación no tiene verificación limpia.
4. **Venida, cola de Kaggle.** El kernel `corel-hd-venida` quedó en cola sin GPU durante horas. Se lanzó un respaldo en Actions a 16 spp y se usó ese.
   * El kernel sigue en cola en la cuenta de Kaggle. El CLI no tiene «cancelar», sólo «borrar», que no se ejecutó.
   * Si llega a correr usa cuota gratuita y su salida se ignora. Se puede parar desde la web de Kaggle.
5. **Venida, límite de tiempo de los jobs de Actions** (340 min).
   * Los jobs h1080 96–119, 168–191 y 216–239 se cortaron, después de codificar los frames que ya tenían.
   * Los frames faltantes (118–119, 188–191, 235–239) se volvieron a renderizar en CPU a 16 spp (5 runs) y se juntaron.
   * Las uniones son continuas: diferencia 0,0058 / 0,0050 / 0,0043 a ambos lados.
6. **Vigilante de runs:** se cerró antes de tiempo por una línea añadida a mano en su lista. Se corrigió para que compruebe estación por estación.
7. **MP4 de revisión de Edén de 26,2 MiB** (> 25 MiB). Se volvió a codificar con tope de bitrate y el script se actualizó.

## Pendiente / fuera de alcance
* No se tocó ni se desplegó nada en el sitio de producción.
* La calidad artística de las escenas (casas-caja, nube de gloria, etc.) sigue como en el informe de la Fase II (`REPORT.md`). Esta entrega cambia resolución, encuadre vertical, depth y estabilidad, no el arte.
