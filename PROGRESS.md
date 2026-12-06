# PROGRESS — all stations (resumable: read this first)
Families (shared code): Creation (K1 garden) · Promise & Wilderness (K3 limestone for Moriah, K2 granite for Sinai+Tabernacle) ·
Jerusalem through time (K3 limestone, same DEM/frame as Moriah) · Eternity (K4 sky).

| # | station | scene | hero 1280x720 (local) | Actions run | frames | s/frame (Actions) | total wall | artifact | known flaws |
|---|---|---|---|---|---|---|---|---|---|
| 1 | eden | built, pilot queued | heroes/eden_1280x720.jpg (93 s @24spp local, RSS 6.7 GB) | | | | | | repetitive grass tufts; a far hill reads beige; procedural terrain (no DEM) |
| 2 | moriah | **rendered** | heroes/moriah_1280x720.jpg (94 s @24spp, local VM) | 47685579768 (960x540, 24 spp) | 180/180 contiguous | 50.9 (30.8–96.8) | 12m43s | all-frames-moriah (435 MB PNG16; MP4 24fps 4.1 MB) | gentle real hilltop = less dramatic; altar stones still pale; smoke column smooth; boundary ratio 1.01 (no job seam) |
| 3 | sinai (+tabernacle) | done (original pipeline) | | run #2 | 180 | 68.9 | 15m49s | all-frames | see README of the original: spiky ridgeline, beige smoke, block tents |
| 4 | sion | **rendered** | heroes/sion_1280x720.jpg (44–57 s @16spp local) | 47687570227 | 180/180 contiguous | 55.3 (36.7–95.6) | 24m07s (incl. queue behind pilots) | all-frames-sion; MP4 2.2 MB | houses uniform boxes; Ark tent not legible; ratio 1.002 |
| 5 | templo | **rendered** | heroes/templo_1280x720.jpg (85.8 s @24spp local) | 47688653682 | 180/180 contiguous | 60.0 (37.3–106.2) | 14m00s | all-frames-templo; MP4 1.9 MB | glory cloud reads as steam; house a plain box; far olives 'lollipops'; little parallax; ratio 0.97 |
| 6 | nehemias | run 1 rendered; **re-render queued** (olive crossed the lens ~f144; corridor widened) | heroes/nehemias_1280x720.jpg (95 s local) | 47688956859 (run 1) | 180/180 contiguous | 66.1 (41.4–132.2) | 30m34s (shared slots) | all-frames-nehemias (run 1) | white houses; ruins read as low houses; ratio 0.985 |
| 7 | cristo | **rendered** | heroes/cristo_1280x720.jpg (41 s local) | 47690358389 | 180/180 contiguous | 34.1 (22.6–51.7) | 34m14s (shared slots) | all-frames-cristo; MP4 0.4 MB | knoll smooth; very dark foreground; no visible lamps; ratio 1.03 |
| 8 | pentecostes | **rendered** | heroes/pentecostes_1280x720.jpg (81 s local) | 47688962721 | 180/180 contiguous | 63.4 (39.4–95.3) | 46m49s (shared slots) | all-frames-pentecostes; MP4 1.3 MB | blocky houses; stylised tongues of fire; wind not drawn; ratio 1.02 |
| 9 | la-venida | pilot ok (325.8/398.5 s/frame @24spp!) → full run at **16 spp** queued | heroes/venida_1280x720.jpg (333 s local: volumes) | pilot 47688973437 | | | | | light column reads as a thin white shaft; ~6× the cost of other stations |
| 10 | nueva-jerusalen | built, pilot queued | heroes/nueva_jerusalen_1280x720.jpg (37 s local) | | | | | | blocky towers; flat wall band; centre clips |

## Verification method
`python -I scripts/verify_station.py <unzipped all-frames dir> <station>` → results/verify_<station>.json (contiguity, s/frame from frames_log, peak RSS, 24 fps MP4, chunk-boundary vs inside-chunk mean abs diff; ratio ≈1 = no seam between jobs).


## Lesson
Pilots at frames 0 and 179 do not catch objects crossing the lens mid-path (Nehemias run 1). Before every full run: `scripts/path_sweep.sh <station>` (10 frames, 320x180, 4 spp, ~2 min locally).
