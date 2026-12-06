"""Encode rendered PNG16 frames of one HD variant to the brief's delivery layout (runs inside each Actions job and locally).
  python -I scripts/encode_hd.py <png_dir> <out_dir> <variant h1080|v1280>
frame_XXXX.png -> <out_dir>/<variant>/f_XXX.webp (WebP q75) + f_XXX.avif (AVIF q50)
depth_XXXX.png -> <out_dir>/depth/f_XXX.png (h1080) or <out_dir>/depth-v/f_XXX.png (v1280)
Checks every frame has the exact variant size; writes <out_dir>/encode_<variant>_<first>-<last>.json (bytes per frame)."""
import sys, os, glob, json, re, time
from PIL import Image
src, out, var = sys.argv[1], sys.argv[2], sys.argv[3]
SIZE = {'h1080': (1920, 1080), 'v1280': (720, 1280)}[var]; DSIZE = {'h1080': (480, 270), 'v1280': (180, 320)}[var]
DDIR = {'h1080': 'depth', 'v1280': 'depth-v'}[var]
os.makedirs(os.path.join(out, var), exist_ok=True)
rec = {}; t0 = time.time()
for p in sorted(glob.glob(os.path.join(src, 'frame_*.png'))):
    k = int(re.search(r'frame_(\d+)\.png$', p).group(1)); im = Image.open(p)
    assert im.size == SIZE, (p, im.size, SIZE)
    im = im.convert('RGB'); r = {}
    for ext, kw in (('webp', dict(format='WEBP', quality=75, method=4)), ('avif', dict(format='AVIF', quality=50, speed=6))):
        fp = os.path.join(out, var, f'f_{k:03d}.{ext}'); im.save(fp, **kw); r[ext] = os.path.getsize(fp)
    d = os.path.join(src, f'depth_{k:04d}.png')
    if os.path.exists(d):
        dm = Image.open(d); assert dm.size == DSIZE and dm.mode == 'L', (d, dm.size, dm.mode)
        os.makedirs(os.path.join(out, DDIR), exist_ok=True); fp = os.path.join(out, DDIR, f'f_{k:03d}.png'); dm.save(fp, optimize=True); r['depth'] = os.path.getsize(fp)
    rec[k] = r
if rec:
    ks = sorted(rec); json.dump({'variant': var, 'frames': rec, 'encode_s': round(time.time() - t0, 1)}, open(os.path.join(out, f'encode_{var}_{ks[0]:03d}-{ks[-1]:03d}.json'), 'w'))
    w = [rec[k]['webp'] for k in ks]; print(f'{var}: {len(ks)} frames, webp mean {sum(w)/len(w)/1024:.1f} KB, {time.time()-t0:.1f} s')
else:
    print('no frames found in', src)
