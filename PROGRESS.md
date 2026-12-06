# PROGRESS — all stations (resumable: read this first)
Families (shared code): Creation (K1 garden) · Promise & Wilderness (K3 limestone for Moriah, K2 granite for Sinai+Tabernacle) ·
Jerusalem through time (K3 limestone, same DEM/frame as Moriah) · Eternity (K4 sky).

| # | station | scene | hero 1280x720 (local) | Actions run | frames | s/frame (Actions) | total wall | artifact | known flaws |
|---|---|---|---|---|---|---|---|---|---|
| 1 | eden | todo | | | | | | | |
| 2 | moriah | **rendered** | heroes/moriah_1280x720.jpg (94 s @24spp, local VM) | 47685579768 (960x540, 24 spp) | 180/180 contiguous | 50.9 (30.8–96.8) | 12m43s | all-frames-moriah (435 MB PNG16; MP4 24fps 4.1 MB) | gentle real hilltop = less dramatic; altar stones still pale; smoke column smooth; boundary ratio 1.01 (no job seam) |
| 3 | sinai (+tabernacle) | done (original pipeline) | | run #2 | 180 | 68.9 | 15m49s | all-frames | see README of the original: spiky ridgeline, beige smoke, block tents |
| 4 | sion | built, pilot dispatched | heroes/sion_1280x720.jpg (44–57 s @16spp local) | | | | | | | |
| 5 | templo | built | heroes/templo_1280x720.jpg (85.8 s @24spp local) | | | | | | | |
| 6 | nehemias | built (preview) | | | | | | | |
| 7 | cristo | built (preview) | | | | | | | |
| 8 | pentecostes | built (preview) | | | | | | | |
| 9 | la-venida | todo | | | | | | | |
| 10 | nueva-jerusalen | todo | | | | | | | |

## Verification method
`python -I scripts/verify_station.py <unzipped all-frames dir> <station>` → results/verify_<station>.json (contiguity, s/frame from frames_log, peak RSS, 24 fps MP4, chunk-boundary vs inside-chunk mean abs diff; ratio ≈1 = no seam between jobs).
