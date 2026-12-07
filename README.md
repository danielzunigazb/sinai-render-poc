# sinai-render-poc
Offline render proof of concept: procedural Sinai scene (Blender `bpy` + Cycles, CPU) along a camera path.
Run: Actions → render-path → Run workflow. Terrain derived from public AWS Terrain Tiles (see LICENSES.md).

## All stations (COREL cinematic, Phase II)
Each station is `stations/<name>/` = `scene.py` (`build(scene, params)`), `params.json`, `keys.json` (key poses) → `camera_path.json`
(180 poses, frame 0 = hero) on the shared code in `scripts/` (`core/`, `kits/`). Render one station on GitHub Actions (CPU, public repo, $0):
```
gh api -X POST repos/<owner>/sinai-render-poc/actions/workflows/render.yml/dispatches -f ref=main -f 'inputs[station]=templo' -f 'inputs[frames]=' -f 'inputs[res]=960x540' -f 'inputs[spp]=24'
```
20 jobs × 9 frames; artifacts `frames-<station>-<n>` → `all-frames-<station>`. Locally: `python scripts/render_station.py --station <name> --hero --res 1280x720 --spp 24 --out hero.png`.
Verify a downloaded artifact: `python -I scripts/verify_station.py <dir> <station>`; delivery sizes: `python -I scripts/delivery.py <dir> <station> <out> [hero.png]`.
Status and measurements: `PROGRESS.md` (resume from there).

### Families and kits
| family | kit | stations |
|---|---|---|
| Creation | `kits/garden.py` (K1: procedural valley + river, meadow, water) | 1 eden |
| Promise & wilderness | `kits/judean_limestone.py` (K3), original Sinai pipeline (K2) | 2 moriah, 3 sinai (+tabernacle) |
| Jerusalem through time | `kits/jerusalem.py` on the Moriah DEM (same frame; epochs share wall lines and city code) | 4 sion, 5 templo, 6 nehemias, 7 cristo, 8 pentecostes |
| Eternity | `kits/sky.py` (K4: volumetric cloud deck, light column) | 9 venida, 10 nueva_jerusalen |

### Decisions (taken autonomously, documented here)
* Render budget kept at the proven 960x540 / 24 spp / 20×9 on Actions; 1280x720 used only for the local hero frames (2.4× cost on Actions).
* Fixes of the Sinai weaknesses in the new stations: no spiky ridges (DEM or low-pass fractal only), grey/white smoke with
  absorption instead of beige, real stone materials (ashlar, plaster) instead of cardboard, no black-block tents.
* Station 7 is at first light (sun 2.5° below the horizon) instead of full night: night at 24 spp on CPU is noise-limited and the
  empty crosses read as silhouettes against the dawn (John 20:1 "when it was yet dark").
* Pentecost's "rushing wind" is not drawn: a rotated `volume_column` slab rendered as a hard dark box; dropped.
* Coplanar faces render black in Cycles (shadow terminator): porticoes of Herod's platform are inset 0.4 m.
* La Venida: a broad halo volume doubled the render time; dropped (only core light column + cloud deck).
* Eden terrain is procedural and deterministic (no DEM download), rounded forms only.
* New Jerusalem: no terrain; sun behind the camera (golden light on the city); emissive materials stand in for "the glory lightens it".

### HD batch decisions (BRIEF-render-HD)
* Vertical v1280 = separate camera per station (`stations/<name>/hd.json`: lens multiplier, yaw, vertical lens shift so the subject sits in the upper third); previews checked along each path.
* Cristo exposure 0.0 -> 1.2 (foreground mean luma 0.10 -> 0.20, dawn kept); Nehemías -3.3 -> -2.9.
* Depth (optional in the brief) delivered for all frames: Cycles Z, log-mapped 1 m (white) .. 20 km/sky (black); volumes (clouds, smoke) have no surface and carry the depth behind them.
* WebP q75 method 6 (-5 % at equal quality). Edén exceeds the brief's 150 KB/frame review threshold: reviewed at 100 %, it is real grass detail with no noise (static scene, camera-only motion).
* Pentecostés and La venida rendered on the free Kaggle GPU notebook (T4 x2, one Blender per GPU, OIDN as on CPU; GPU vs CPU mean difference 1.65/255) to unload the Actions queue; each station is rendered entirely on one device type. Only one Kaggle GPU session runs at a time (a second push cancels the first).
* Sinaí: the first HD render had a black wedge in h1080 frames 72-77 (camera 0.05-0.4 m from the far-terrain mesh). `scripts/camera_path.py` now adds a smooth local lift (max 2.38 m, frames 19-164, x/y/angles/lens unchanged) keeping the camera >= 1.5 m above it; raycasts confirm no surface within 3 m in either frustum; frames 19-164 re-rendered.
* Vertical judder: `set_pose` puts the camera at ground+h, so over terraced ground (Sion, Templo, Nehemías) the camera copied each step (up to 0.23 m/frame; Templo frames 97-103 jumped 1.4 px/frame). `scripts/smooth_path_z.py` writes an absolute Gaussian-smoothed z (sigma 10 frames) with frame 0 and the last frame pinned and no lift above the original path; these three stations are re-rendered in full. The per-frame flicker check did not flag Sion, so the camera-height jerk (max|d²z|) of every station's path was measured directly: all others ≤ 0.02 m and smooth.
* `push_assets_hd.sh` refuses to publish if any station folder lacks a clean verification (after an unverified Sinaí copy rode along with two publishes; withdrawn in assets-hd 9c309dd).
* La venida: the Kaggle kernel stayed queued for hours with no GPU, so the station was rendered on Actions CPU at 16 spp (run 47789998834). Three h1080 jobs hit the 340-min job limit after encoding their first frames; the missing frames (118-119, 188-191, 235-239) were re-rendered on the same CPU/16 spp in 5 small runs and merged (seam differences equal on both sides). The queued Kaggle kernel was left alone (the CLI can only delete it); its output, if any, is ignored.
* Review MP4s are capped at 18 Mb/s (`verify_hd.py`) so none exceeds 25 MiB (Edén h1080 was 26.2 MiB, re-encoded to 23.0 MiB).
* Final HD report: `REPORT_HD.md`.
* Volume speed-up rejected: `volume_step_rate` has no effect in Blender 5 (unbiased volumes); `volume_biased=True` is 3.5x faster but washes out the clouds (mean difference 26/255).
