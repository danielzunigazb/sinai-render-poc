// COREL Cinematic — scroll-synchronised prerendered playback (experimental, isolated prototype).
// Drop-in replacement for escena.js: same contract `iniciar(canvas, getProgreso)` used by Base.astro, so UI, anchors, rail,
// accessibility, reduced-motion and the 'sin-3d' poster fallback of the production site are untouched.
// - p (0..1, COREL's own station mapping) -> global frame g -> nearest source frames (manifest), sub-frame blend.
// - Two-level bounded cache: compressed blobs (byte budget) + decoded ImageBitmaps (byte budget, default 64 MiB), LRU.
// - Predictive prefetch along the scroll velocity, bounded concurrency, network-aware variant + stride choice.
// - prefers-reduced-motion: no smoothing, no blending, only station key frames (static stills), redraw on scroll only.
// - Outside rendered ranges: the station poster (same images as the production static fallback).
// CSP: fetch() same-origin (connect-src 'self'), createImageBitmap (no blob: URLs needed), canvas 2D.
const Q = new URLSearchParams(location.search);
const DEBUG = Q.has('debug');
const DECODED_BUDGET = (Number(Q.get('cacheMiB')) || 64) * 1048576;
const BLOB_BUDGET = (Number(Q.get('blobMiB')) || 24) * 1048576;

export async function iniciar(canvas, getP) {
  const t0 = performance.now();
  const man = await (await fetch('/cine/manifest.json')).json();
  const ctx = canvas.getContext('2d', { alpha: false, desynchronized: true });
  const mqRM = matchMedia('(prefers-reduced-motion: reduce)');
  let reduced = mqRM.matches;
  const conn = navigator.connection;
  // ---- variant selection (resolution + stride); re-evaluated from measured throughput
  const variants = man.variants;              // [{id, w, h, ext, dir, stride, bytes_avg}]
  let vi = pickVariant();
  function pickVariant() {
    const small = Math.min(innerWidth, innerHeight) < 700, slow = conn && /(^|-)3g$/.test(conn.effectiveType || '');
    const dpr = Math.min(devicePixelRatio || 1, 2), need = Math.max(innerWidth, innerHeight) * dpr;
    let best = 0;
    variants.forEach((v, i) => { if (v.w <= Math.max(need, variants[0].w) && (!slow || v.slow_ok)) best = v.w > variants[best].w ? i : best; });
    if (small && Q.get('variant') == null) best = variants.findIndex(v => v.mobile) >= 0 ? variants.findIndex(v => v.mobile) : best;
    if (Q.get('variant')) best = variants.findIndex(v => v.id === Q.get('variant'));
    return Math.max(0, best);
  }
  const V = () => variants[vi];
  // frames available: sorted list of source frame indices g (aliases already resolved to unique files in the manifest)
  const files = man.frames;                   // {g: file-stem}
  const gs = Object.keys(files).map(Number).sort((a, b) => a - b);
  const N = man.N, F = man.frames_per_span;
  const posters = man.posters;                // station n -> url
  const stationG = man.stations.map(s => s.g);
  // ---- caches
  const blobs = new Map(), bmps = new Map(), inflight = new Map();
  let blobBytes = 0, bmpBytes = 0, decodeMs = [], fetchBytes = 0, fetchMs = 0;
  const key = g => V().id + ':' + g;
  const url = g => `/cine/${V().dir}/${files[g]}.${V().ext}`;
  function touch(m, k) { const v = m.get(k); m.delete(k); m.set(k, v); return v; }
  function evict(m, budget, getBytes, protect) {
    let total = getBytes();
    for (const [k, v] of m) {
      if (total <= budget) break;
      if (protect.has(k)) continue;
      if (v.bmp) v.bmp.close?.();
      m.delete(k); total -= v.bytes;
    }
    return total;
  }
  async function getBlob(g) {
    const k = key(g);
    if (blobs.has(k)) return touch(blobs, k).blob;
    if (inflight.has(k)) return inflight.get(k);
    const pr = (async () => {
      const ts = performance.now(); const r = await fetch(url(g)); const b = await r.blob();
      fetchMs += performance.now() - ts; fetchBytes += b.size;
      blobs.set(k, { blob: b, bytes: b.size }); blobBytes += b.size; inflight.delete(k); return b;
    })();
    inflight.set(k, pr); return pr;
  }
  const decoding = new Map();                 // one decode per key at a time (fix: duplicate decodes double-counted bytes and leaked bitmaps)
  function getBitmap(g) {
    const k = key(g);
    if (bmps.has(k)) return Promise.resolve(touch(bmps, k).bmp);
    if (decoding.has(k)) return decoding.get(k);
    const pr = (async () => {
      try {
        const b = await getBlob(g);
        const ts = performance.now(); const bmp = await createImageBitmap(b); decodeMs.push(performance.now() - ts); if (decodeMs.length > 120) decodeMs.shift();
        if (bmps.has(k)) { bmp.close?.(); return bmps.get(k).bmp; }
        const bytes = bmp.width * bmp.height * 4; bmps.set(k, { bmp, bytes }); bmpBytes += bytes;
        bmpBytes = evict(bmps, DECODED_BUDGET, () => bmpBytes, want);   // enforce the budget at insertion, not only per scheduled frame
        return bmp;
      } finally { decoding.delete(k); }
    })();
    decoding.set(k, pr); return pr;
  }
  // nearest available frames around a fractional global frame
  function bracket(x) {
    if (!gs.length || x < gs[0] - 0.5 || x > gs[gs.length - 1] + 0.5) return null;
    let lo = 0, hi = gs.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (gs[m] <= x) lo = m; else hi = m; }
    const a = gs[lo], b = gs[hi]; const f = b > a ? Math.min(1, Math.max(0, (x - a) / (b - a))) : 0;
    return { a, b, f, ia: lo, ib: hi };
  }
  // ---- state
  let K = getP(), vel = 0, lastP = K, last = performance.now(), want = new Set();
  const stride = () => (reduced ? 1 : V().stride || 1);
  function schedule(x) {
    // predictive window: decoded around x biased along velocity; compressed further ahead
    const br = bracket(x); want = new Set();
    if (!br) return;
    const dir = vel >= 0 ? 1 : -1, ahead = Math.round(Math.min(24, 4 + Math.abs(vel) * N * 0.25));
    const decodeIdx = [], blobIdx = [];
    for (let i = -3; i <= ahead; i++) decodeIdx.push(br.ia + dir * i * stride());
    for (let i = -8; i <= ahead * 3; i++) blobIdx.push(br.ia + dir * i * stride());
    for (const i of decodeIdx) if (gs[i] != null) want.add(key(gs[i]));
    const protect = new Set(want);
    blobBytes = evict(blobs, BLOB_BUDGET, () => blobBytes, new Set(blobIdx.filter(i => gs[i] != null).map(i => key(gs[i]))));
    bmpBytes = evict(bmps, DECODED_BUDGET, () => bmpBytes, protect);
    let n = 0;
    for (const i of decodeIdx) { const g = gs[i]; if (g == null) continue; if (!bmps.has(key(g)) && !decoding.has(key(g)) && n++ < 3) getBitmap(g).then(() => (needsDraw = true)).catch(() => {}); }
    let m = 0;
    for (const i of blobIdx) { const g = gs[i]; if (g == null) continue; if (!blobs.has(key(g)) && !inflight.has(key(g)) && inflight.size < 4 && m++ < 4) getBlob(g).catch(() => {}); }
  }
  // ---- drawing (object-fit: cover with a focal point; portrait phones shift up like the production camera's view offset)
  let needsDraw = true, W = 0, H = 0;
  function resize() {
    const dpr = Math.min(devicePixelRatio || 1, 2); W = Math.round(innerWidth * dpr); H = Math.round(innerHeight * dpr);
    canvas.width = W; canvas.height = H; ctx.imageSmoothingQuality = 'high'; needsDraw = true;
  }
  function cover(img, alpha) {
    const iw = img.width, ih = img.height, s = Math.max(W / iw, H / ih), dw = iw * s, dh = ih * s;
    const fx = man.focus?.[0] ?? 0.5, fy = (man.focus?.[1] ?? 0.5) + (innerWidth < 760 && innerHeight > innerWidth ? -0.06 : 0);
    const x = Math.min(0, Math.max(W - dw, W / 2 - dw * fx)), y = Math.min(0, Math.max(H - dh, H / 2 - dh * fy));
    ctx.globalAlpha = alpha; ctx.drawImage(img, x, y, dw, dh); ctx.globalAlpha = 1;
  }
  const posterImgs = new Map();
  function poster(n) {
    if (!posterImgs.has(n)) { const im = new Image(); im.decoding = 'async'; im.src = posters[n - 1]; im.onload = () => (needsDraw = true); posterImgs.set(n, im); }
    return posterImgs.get(n);
  }
  let shown = -1, misses = 0, drawn = 0;
  function draw(x) {
    let br = bracket(x);
    if (reduced && br) { const g = stationG.reduce((a, b) => (Math.abs(b - x) < Math.abs(a - x) ? b : a)); br = bracket(g); if (br) { br.f = 0; } }
    if (!br) { // static fallback: nearest station poster
      const n = Math.min(10, Math.max(1, Math.round(x / F) + 1)); const im = poster(n);
      if (im.complete && im.naturalWidth) { cover(im, 1); shown = -n; } return;
    }
    const A = bmps.get(key(br.a))?.bmp, B = bmps.get(key(br.b))?.bmp;
    if (A) { touch(bmps, key(br.a)); cover(A, 1); if (B && br.f > 0.02 && !reduced && man.blend) { touch(bmps, key(br.b)); cover(B, br.f); } shown = br.a; drawn++; }
    else if (B) { cover(B, 1); shown = br.b; drawn++; }
    else misses++;                         // keep previous canvas content (no flash) until the frame arrives
  }
  // ---- loop (identical smoothing law to production: K += (p-K)(1-e^{-7 dt}))
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    const p = getP(); const k0 = K; K = reduced ? p : K + (p - K) * (1 - Math.exp(-dt * 7));
    vel = dt > 0 ? 0.8 * vel + 0.2 * ((K - k0) / dt) : vel;
    const x = K * (N - 1);
    if (Math.abs(K - lastP) > 1e-6 || needsDraw) { schedule(x); draw(x); lastP = K; needsDraw = false; }
    if (DEBUG) window.__cine = { p, K, x, shown, cacheMiB: +(bmpBytes / 1048576).toFixed(1), blobMiB: +(blobBytes / 1048576).toFixed(1), decoded: bmps.size, blobs: blobs.size,
      decodeMsAvg: decodeMs.length ? +(decodeMs.reduce((a, b) => a + b, 0) / decodeMs.length).toFixed(2) : 0, misses, drawn, variant: V().id, fetchMBps: fetchMs ? +(fetchBytes / 1048576 / (fetchMs / 1000)).toFixed(2) : 0, initMs: initMs };
    if (!reduced) requestAnimationFrame(frame);
  }
  resize(); addEventListener('resize', () => { const v = pickVariant(); if (v !== vi) { vi = v; } resize(); });
  const onScroll = () => { if (reduced) { const x = getP() * (N - 1); schedule(x); draw(x); } };
  addEventListener('scroll', onScroll, { passive: true });
  mqRM.addEventListener('change', e => { reduced = e.matches; needsDraw = true; if (!reduced) requestAnimationFrame(frame); else onScroll(); });
  document.addEventListener('visibilitychange', () => { last = performance.now(); });
  // first paint: the frame (or poster) under the current scroll position, before resolving
  const x0 = getP() * (N - 1); const br0 = bracket(x0);
  if (br0) { try { await getBitmap(br0.a); } catch {} }
  const initMs = Math.round(performance.now() - t0);
  draw(reduced && br0 ? x0 : x0);
  if (!reduced) requestAnimationFrame(frame); else onScroll();
}
