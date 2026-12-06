# Continuous Moriah → Sinai sequence (COREL global frames g72–144, shared timeline)
Rendered locally (Phase II bundle, `phase2/`): Moriah shot g72–108, Sinai shot g109–144, 960x540, 12 spp, one shared timeline
(`frames_per_span`=72, arc-length reparameterised: camera speed 5.46 → 5.48 m/frame across the join). The world switch is hidden
by a depth-aware smoke occluder (fully opaque g104–112) — no cut, no crossfade. 73 master frames, 69 unique after de-duplication.
* Measured cost: Moriah 29.5 s/frame, Sinai ~105 s/frame (12 spp, local 4 vCPU VM).
* Delivery (960x540): WebP q72 20.5 KB/frame, AVIF q50 16.2 KB, JPEG q80 43.7 KB, H.264 all-intra 16.0 KB, GOP-12 10.4 KB (`encode_960.json`;
  low because ~20 frames are smoke).
* Known flaw (measured): sky not matched — Sinai sky mean RGB (0.38,0.50,0.62) vs Moriah (0.49,0.61,0.73), ~22 % darker; hidden by the
  occluder but the fix is to match exposure/aerosol in the Sinai environment. Whiteout lasts ~18 frames (long). Sinai here is the phase-1
  environment (still the spiky ridge).
