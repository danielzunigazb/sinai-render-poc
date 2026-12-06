"""Delivery pass for one station: WebP q75 and AVIF (q50) of every frame, sizes, and decoded-cache math vs a 64 MiB budget.
  python -I scripts/delivery.py <frames_dir> <station> <out_dir> [hero_1280.png]
Frames from Actions are 960x540 (proven budget); the 1280x720 figures are measured on the locally rendered 1280x720 hero and
extrapolated to 180 frames by the per-frame ratio measured on that hero (stated as such in the JSON)."""
import sys, os, glob, json, time
from PIL import Image
d, st, out = sys.argv[1], sys.argv[2], sys.argv[3]; hero = sys.argv[4] if len(sys.argv) > 4 else None
os.makedirs(out, exist_ok=True); R = dict(station=st)
def enc(im, fp, fmt):
    if fmt == 'webp': im.save(fp, format='WEBP', quality=75, method=4)
    else: im.save(fp, format='AVIF', quality=50, speed=6)
    return os.path.getsize(fp)
pngs = sorted(glob.glob(os.path.join(d, 'frame_*.png')))
for fmt in ('webp', 'avif'):
    od = os.path.join(out, f'{st}_{fmt}960'); os.makedirs(od, exist_ok=True); tot = 0; t = time.time()
    for p in pngs:
        im = Image.open(p).convert('RGB'); tot += enc(im, os.path.join(od, os.path.basename(p)[:-4] + '.' + fmt), fmt)
    R[f'{fmt}_960x540'] = dict(frames=len(pngs), MB_total=round(tot / 1e6, 2), KB_avg=round(tot / len(pngs) / 1024, 1), encode_s_per_frame=round((time.time() - t) / len(pngs), 3))
if hero:
    im = Image.open(hero).convert('RGB'); im9 = im.resize((960, 540), Image.LANCZOS)
    for fmt in ('webp', 'avif'):
        a = enc(im, os.path.join(out, f'{st}_hero1280.{fmt}'), fmt); b = enc(im9, os.path.join(out, f'{st}_hero960.{fmt}'), fmt)
        R[f'{fmt}_1280x720_est'] = dict(hero_KB=round(a / 1024, 1), ratio_1280_vs_960=round(a / b, 2), MB_total_180_est=round(R[f'{fmt}_960x540']['MB_total'] * a / b, 2))
MiB = 1048576
R['decoded_cache'] = {f'{w}x{h}': dict(MiB_per_frame=round(w * h * 4 / MiB, 2), frames_in_64MiB=int(64 * MiB // (w * h * 4))) for w, h in ((960, 540), (1280, 720))}
json.dump(R, open(os.path.join(out, f'delivery_{st}.json'), 'w'), indent=1); print(json.dumps(R))
