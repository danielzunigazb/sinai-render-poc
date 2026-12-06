# COREL cinemático — Fase II: informe final go/no-go (6-dic-2026)

## Veredicto
**GO condicional** para pasar a integración en una rama/entorno de pruebas · **NO-GO** para reemplazar el renderizador en tiempo real en producción todavía.
* GO — el pipeline está probado de punta a punta a coste $0: las 10 estaciones renderizadas en CPU (GitHub Actions, repo público),
  180 frames cada una, verificadas (contiguas, sin costura entre los 20 jobs: cociente borde/interior 0,97–1,03), empaquetadas en WebP/AVIF
  con pósters y manifests (rama `assets`). El reproductor por scroll cumple en escritorio: 59–60 fps, caché decodificada ≤ 64 MiB (63,3 medido).
* NO-GO (bloqueantes antes de producción):
  1. **Calidad visual desigual**: varias estaciones se leen como maqueta (casas-caja en Sion/Pentecostés/Nehemías, torres en bloque en Nueva
     Jerusalén, nube de gloria = vapor, Sinaí con crestas puntiagudas). Necesitan una pasada de arte, no de infraestructura.
  2. **Móvil y redes lentas sin validar**: en móvil emulado sin GPU 14 fps (no concluyente: hace falta teléfono real); en 4G lenta (1,6 Mbps)
     el reproductor no llega a tiempo (307 frames faltantes / 385 dibujados) → falta una variante ligera (stride 2 / 640 px) y precarga.
  3. **Continuidad entre estaciones**: cada estación es un clip independiente; sólo la unión Moriah→Sinaí está hecha (oclusor de humo, sin corte),
     y su cielo no está igualado (Sinaí ~22 % más oscuro, velo de ~18 frames).

## Estaciones
| # | estación | escena | hero 1280x720 | s/frame (Actions, 960x540) | CPU total | wall total | artefacto / assets | defectos conocidos |
|---|---|---|---|---|---|---|---|---|
| 1 | eden | renderizada 180/180 contiguos, ratio 1.008 | heroes/eden_1280x720.jpg | 76.3 (49.9–116.8) @24 spp | 3.8 h | 52m40s | all-frames-eden; assets `01-eden` (WebP 8.8 MB / AVIF 5.9 MB) | mechones de pasto repetitivos; una colina lejana beige |
| 2 | moriah | renderizada 180/180 contiguos, ratio 1.01 | heroes/moriah_1280x720.jpg | 50.9 (30.8–96.8) @24 spp | 2.5 h | 12m43s | all-frames-moriah; assets `02-moriah` (WebP 6.4 MB / AVIF 4.4 MB) | piedras del altar claras; humo liso |
| 3 | sinai | renderizada 180/180 contiguos, ratio 1.019 | (sin hero 1280: póster = frame 0 a 960) | 68.9 (41.4–129.5) @24 spp | 3.4 h | 15m49s | all-frames-sinai; assets `03-sinai` (WebP 6.8 MB / AVIF 4.8 MB) | crestas puntiagudas, humo beige, tiendas de bloque (pipeline original) |
| 4 | sion | renderizada 180/180 contiguos, ratio 1.002 | heroes/sion_1280x720.jpg | 55.3 (36.7–95.6) @24 spp | 2.8 h | 24m07s | all-frames-sion; assets `04-sion` (WebP 6.9 MB / AVIF 4.8 MB) | casas uniformes; la tienda del Arca no se lee |
| 5 | templo | renderizada 180/180 contiguos, ratio 0.969 | heroes/templo_1280x720.jpg | 60.0 (37.3–106.2) @24 spp | 3.0 h | 14m00s | all-frames-templo; assets `05-templo` (WebP 7.6 MB / AVIF 5.1 MB) | nube de gloria parece vapor; casa = caja; poco paralaje |
| 6 | nehemias | renderizada 180/180 contiguos, ratio 0.982 | heroes/nehemias_1280x720.jpg | 61.5 (37.4–116.0) @24 spp | 3.1 h | 34m15s | all-frames-nehemias; assets `06-nehemias` (WebP 3.0 MB / AVIF 2.5 MB) | casas muy blancas; ruinas parecen casas bajas |
| 7 | cristo | renderizada 180/180 contiguos, ratio 1.031 | heroes/cristo_1280x720.jpg | 34.1 (22.6–51.7) @24 spp | 1.7 h | 34m14s | all-frames-cristo; assets `07-cristo` (WebP 1.3 MB / AVIF 1.2 MB) | primer plano muy oscuro; colina lisa; sin lámparas |
| 8 | pentecostes | renderizada 180/180 contiguos, ratio 1.019 | heroes/pentecostes_1280x720.jpg | 63.4 (39.4–95.3) @24 spp | 3.2 h | 46m49s | all-frames-pentecostes; assets `08-pentecostes` (WebP 4.7 MB / AVIF 3.5 MB) | casas en bloque; lenguas de fuego estilizadas; viento no dibujado |
| 9 | venida | renderizada 180/180 contiguos, ratio 1.015 | heroes/venida_1280x720.jpg | 188.5 (128.1–284.2) @16 spp | 9.4 h | 62m19s | all-frames-venida; assets `09-venida` (WebP 3.3 MB / AVIF 2.3 MB) | la columna de luz se lee como un haz blanco delgado; 16 spp |
| 10 | nueva_jerusalen | renderizada 180/180 contiguos, ratio 1.028 | heroes/nueva_jerusalen_1280x720.jpg | 36.0 (21.4–48.4) @24 spp | 1.8 h | 52m39s | all-frames-nueva_jerusalen; assets `10-nueva_jerusalen` (WebP 5.1 MB / AVIF 3.8 MB) | torres en bloque; muro plano; el centro satura |

CPU total de render (10 estaciones, sin repeticiones): 34.7 h

Todas a 960x540 en Actions (20 jobs × 9 frames); heroes locales a 1280x720 / 24 spp (VM de 4 vCPU). "wall total" incluye la espera en cola
cuando varias estaciones compartían los 20 runners.

## Presupuestos medidos
**Render ($0, CPU):** 34,7 h-CPU para las 10 estaciones (1 800 frames, 960x540; La venida a 16 spp). Con 20 runners eso es ≥ 1,7 h de reloj
si se encadena sin huecos; medido por estación: 12–62 min. Coste extra de esta sesión: Nehemías repetido (3,3 h-CPU), pilotos (~1 h-CPU).
La venida sola es el 27 % del total (volúmenes: 188 s/frame a 16 spp; 326–399 s a 24 spp). A 1280x720 el coste es ~2,4× → ~83 h-CPU (~4,2 h a 20 runners), sigue en $0.
**Almacenamiento:** másters PNG 16 bit ≈ 4,5 GB (artefactos de Actions, **retención 90 días**: archivar si se quieren conservar).
Entrega: WebP q75 53,9 MB, AVIF q50 38,4 MB para las 10 estaciones; pósters 1280x720 WebP 0,57 MB en total.
**Ancho de banda por visita:** sólo pósters 0,57 MB; recorrer todas las estaciones WebP 53,9 MB (AVIF 38,4); por estación 1,3–8,8 MB.
Recorrer una estación en ~5 s pide ~2 Mbps. **Caché:** 1,98 MiB por frame decodificado → 32 frames en 64 MiB (a 1280x720: 18).
**Reproductor (prototipo aislado, servidor local):** escritorio LCP 104 ms, 59,3 fps, p95 16,8 ms; el renderizador en tiempo real midió 7,4 fps en
la misma VM sin GPU (SwiftShader: no representativo de un dispositivo con GPU). Defecto encontrado y corregido: decodificaciones duplicadas
inflaban la caché a 237 MiB.

## Decisiones tomadas sin consultar (documentadas en README)
960x540/24 spp en Actions (1280 sólo heroes) · La venida a 16 spp por coste · Cristo al alba (noche a 24 spp en CPU = ruido) ·
el viento de Pentecostés no se dibuja · porticos de Herodes separados 0,4 m (caras coplanares salen negras) · Edén con terreno procedural ·
assets en rama huérfana `assets` (esta sesión no puede crear Releases) · revisión de recorrido de 10 frames antes de cada render completo
(los pilotos 0/179 no detectaron un olivo cruzando la lente en Nehemías).

## Reproducir
```
git clone https://github.com/<owner>/sinai-render-poc && cd sinai-render-poc
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt     # bpy (Blender 5.x), numpy, scipy, pillow
python scripts/render_station.py --station templo --hero --res 1280x720 --spp 24 --out hero.png   # hero local
scripts/path_sweep.sh templo                                                                       # revisión rápida del recorrido
gh api -X POST repos/<owner>/sinai-render-poc/actions/workflows/render.yml/dispatches -f ref=main \
  -f 'inputs[station]=templo' -f 'inputs[frames]=' -f 'inputs[res]=960x540' -f 'inputs[spp]=24'   # 180 frames en Actions
scripts/fetch_verify.sh templo <run_id>          # descarga + verificación (results/verify_*.json) + MP4
python -I scripts/package_station.py <dir> templo 5 hero.png <out>   # WebP/AVIF + pósters + manifest
```
Estado reanudable: `PROGRESS.md`. Guía de integración: `delivery/README.md`. Transición Moriah→Sinaí: `results/transition/`.

## Siguientes pasos recomendados
1. Prueba en teléfonos reales (Android medio, iPhone) con el reproductor de referencia.  2. Variante ligera para redes lentas (stride 2 o 640 px) y precarga desde la sección anterior.
3. Pasada de arte en Sion, Templo, Pentecostés, Nueva Jerusalén y Sinaí (estación K2 nueva, sin crestas).  4. Transiciones ocultas entre todas las estaciones contiguas (como Moriah→Sinaí, con cielo igualado).
