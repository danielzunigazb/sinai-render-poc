# PROGRESS — all stations (resumable: read this first)
Families (shared code): Creation (K1 garden) · Promise & Wilderness (K3 limestone for Moriah, K2 granite for Sinai+Tabernacle) ·
Jerusalem through time (K3 limestone, same DEM/frame as Moriah) · Eternity (K4 sky).

| # | station | scene | hero 1280x720 (local) | Actions run | frames | s/frame (Actions) | total wall | artifact | known flaws |
|---|---|---|---|---|---|---|---|---|---|
| 1 | eden | **rendered** | heroes/eden_1280x720.jpg (93 s local, RSS 6.7 GB) | 47693094017 | 180/180 contiguous | 76.3 (49.9–116.8) | 52m40s (shared slots) | all-frames-eden; assets 01-eden | repetitive grass tufts; a far hill reads beige; procedural terrain; ratio 1.01 |
| 2 | moriah | **rendered** | heroes/moriah_1280x720.jpg (94 s @24spp, local VM) | 47685579768 (960x540, 24 spp) | 180/180 contiguous | 50.9 (30.8–96.8) | 12m43s | all-frames-moriah (435 MB PNG16; MP4 24fps 4.1 MB) | gentle real hilltop = less dramatic; altar stones still pale; smoke column smooth; boundary ratio 1.01 (no job seam) |
| 3 | sinai (+tabernacle) | **rendered** (original pipeline) | — (poster = frame 0 at 960) | 47681573170 (run #2; collect step failed, 20 job artifacts ok) | 180/180 contiguous | 68.9 (41.4–129.5) | 15m49s | frames-0..19 of run #2; assets 03-sinai | spiky ridgeline, beige smoke, block tents; ratio 1.019 |
| 4 | sion | **rendered** | heroes/sion_1280x720.jpg (44–57 s @16spp local) | 47687570227 | 180/180 contiguous | 55.3 (36.7–95.6) | 24m07s (incl. queue behind pilots) | all-frames-sion; MP4 2.2 MB | houses uniform boxes; Ark tent not legible; ratio 1.002 |
| 5 | templo | **rendered** | heroes/templo_1280x720.jpg (85.8 s @24spp local) | 47688653682 | 180/180 contiguous | 60.0 (37.3–106.2) | 14m00s | all-frames-templo; MP4 1.9 MB | glory cloud reads as steam; house a plain box; far olives 'lollipops'; little parallax; ratio 0.97 |
| 6 | nehemias | **rendered** (run 2, clean path; run 1 discarded: olive crossed the lens) | heroes/nehemias_1280x720.jpg (95 s local) | 47692375205 | 180/180 contiguous | 61.5 (37.4–116.0) | 34m15s (shared slots) | all-frames-nehemias; assets branch 06-nehemias | white houses; ruins read as low houses; ratio 0.98 |
| 7 | cristo | **rendered** | heroes/cristo_1280x720.jpg (41 s local) | 47690358389 | 180/180 contiguous | 34.1 (22.6–51.7) | 34m14s (shared slots) | all-frames-cristo; MP4 0.4 MB | knoll smooth; very dark foreground; no visible lamps; ratio 1.03 |
| 8 | pentecostes | **rendered** | heroes/pentecostes_1280x720.jpg (81 s local) | 47688962721 | 180/180 contiguous | 63.4 (39.4–95.3) | 46m49s (shared slots) | all-frames-pentecostes; MP4 1.3 MB | blocky houses; stylised tongues of fire; wind not drawn; ratio 1.02 |
| 9 | la-venida | **rendered** at 16 spp (pilot at 24 spp cost 326–399 s/frame) | heroes/venida_1280x720.jpg (333 s local) | 47693913926 | 180/180 contiguous | 188.5 (128.1–284.2) @16 spp | 62m19s | all-frames-venida; assets 09-venida | light column reads as a thin white shaft; ratio 1.015 |
| 10 | nueva-jerusalen | **rendered** | heroes/nueva_jerusalen_1280x720.jpg (37 s local) | 47693099424 | 180/180 contiguous | 36.0 (21.4–48.4) | 52m39s (shared slots) | all-frames-nueva_jerusalen; assets 10-nueva_jerusalen | blocky towers; flat wall band; centre clips; ratio 1.03 |

## Verification method
`python -I scripts/verify_station.py <unzipped all-frames dir> <station>` → results/verify_<station>.json (contiguity, s/frame from frames_log, peak RSS, 24 fps MP4, chunk-boundary vs inside-chunk mean abs diff; ratio ≈1 = no seam between jobs).


## Lesson
Pilots at frames 0 and 179 do not catch objects crossing the lens mid-path (Nehemias run 1). Before every full run: `scripts/path_sweep.sh <station>` (10 frames, 320x180, 4 spp, ~2 min locally).

## HD batch (second delivery, BRIEF-render-HD) — started 2026-12-06
**Status 2026-12-07: COMPLETE — all 10 stations verified and published on `assets-hd` (cbcd93b+); report in `REPORT_HD.md`.**
Spec: h1080 1920x1080 + v1280 720x1280 (vertical = separate camera, `stations/<name>/hd.json`), 240 frames (`camera_path_240.json`,
frame 0 identical to delivery 1), 8-bit depth (480x270 / 180x320), WebP q75 + AVIF q50 encoded in each job. Workflow `render-hd.yml`.
Resume: `scripts/fetch_hd.sh <station> <run ids...>` merges every run's artifacts, then `assemble_hd.py` reports missing frames ->
re-dispatch only those with `frames=`. Exposure changes for HD: cristo exp 0.0 -> 1.2 (foreground 0.10 -> 0.20 mean luma), nehemias -3.3 -> -2.9.

| station | pilot run | h1080 s/frame | v1280 s/frame | full run(s) | status |
|---|---|---|---|---|---|
| sinai | — | 255.3 (164.9–449.0) | 130.9 (75.0–251.0) | Actions run 47716528999 + frames 19-164 re-rendered with the corrected path (runs 47747645993..47747677835) | **published** assets-hd 3b552d7 (webp h1080 138.3 KB/frame, v1280 58.2; ratio 1.063/1.125) |
| eden | 47715285985 | 267.7 (187–365) | 102.1 (74–152) | 47716515909 | **published** assets-hd 4bc6435 (webp h1080 170.8 KB/frame, v1280 70.9; ratio 1.007/1.033) |
| venida | — | 761.2 (579.1–1078.9) | 266.0 (181.6–351.8) | Actions 47789998834 (16 spp, CPU; 3 h1080 jobs hit the 340-min limit after encoding their first frames) + fill runs 47876101455, 47890886528, 47890900391, 47890914698, 47890928471 (frames 118-119, 188-191, 235-239, same CPU/16 spp) | **published** assets-hd cbcd93b (webp h1080 43.6 KB/frame, v1280 27.0; ratio 1.014/1.022) |
| moriah | — | 199.1 (120.4–267.5) | 98.5 (60.0–157.0) | 47716522886 | **published** assets-hd b37f02b (webp h1080 137.4 KB/frame, v1280 64.4; ratio 1.032/1.039) |
| sion | — | 212.9 (152.3–304.5) | 97.3 (63.6–136.0) | first: 47716535715 (withdrawn: vertical judder); re-render: 47764234068 (smoothed z) | **published** assets-hd f0f0707 (webp h1080 113.7 KB/frame, v1280 42.4; ratio 1.034/0.987) |
| templo | — | 251.8 (149.3–321.9) | 101.8 (68.2–150.6) | first: 47716542098 (rejected: vertical judder); re-render: 47764221038 (smoothed z) | **published** assets-hd 1eae344 (webp h1080 118.4 KB/frame, v1280 50.3; ratio 1.045/1.027) |
| nehemias | — | 238.9 (154.6–353.0) | 98.6 (67.3–157.7) | first: 47716548690 (cancelled before the z fix); full: 47764244733 (smoothed z) | **published** assets-hd 52fe2ff (webp h1080 43.7 KB/frame, v1280 15.0; ratio 1.003/1.0) |
| cristo | — | 127.0 (85.2–173.5) | 84.9 (51.7–103.6) | Actions run 47716557074 (20/20 jobs, CPU, 24 spp) | **published** assets-hd cbcf8f4 (webp h1080 27.3 KB/frame, v1280 9.4; ratio 1.021/1.026) |
| pentecostes | — | 16.7 (12.1–291.1) | 6.0 (3.9–24.7) | Kaggle T4x2 kernel corel-hd-pentecostes (GPU, 24 spp, 1.19 h) | **published** assets-hd a20f39e (webp h1080 66.4 KB/frame, v1280 25.5; ratio 1.015/1.011) |
| nueva_jerusalen | — | 126.0 (90.3–188.1) | 48.3 (27.7–63.3) | Actions run 47716573665 (20/20 jobs, CPU, 24 spp) | **published** assets-hd 0daf4e0 (webp h1080 76.3 KB/frame, v1280 21.9; ratio 1.04/1.043) |
