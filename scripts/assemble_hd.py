"""Assemble + verify one station of the HD delivery (BRIEF-render-HD) from downloaded hd-<station>-* artifacts.
  python -I scripts/assemble_hd.py <enc_dir> <station> <out_root>        (enc_dir = artifacts merged: h1080/ v1280/ depth/ depth-v/ *.json*)
Writes <out_root>/corel-assets-hd/NN-station/{manifest.json, h1080/, v1280/, depth/, depth-v/} exactly in the brief's format, rebuilds
<out_root>/corel-assets-hd/index.json from every station folder present, and <out_root>/report/<station>.json (sizes, timings, checks).
Fails (exit 1) unless every variant has f_000..f_239 in .webp AND .avif, all of the exact size, no file > 25 MiB."""
import sys, os, glob, json, shutil, statistics
from PIL import Image
IDX = {'eden': 1, 'moriah': 2, 'sinai': 3, 'sion': 4, 'templo': 5, 'nehemias': 6, 'cristo': 7, 'pentecostes': 8, 'venida': 9, 'nueva_jerusalen': 10}
SIZE = {'h1080': (1920, 1080), 'v1280': (720, 1280)}; DSIZE = {'depth': (480, 270), 'depth-v': (180, 320)}
N = 240; MAXB = 25 * 1048576
src, st, root = sys.argv[1], sys.argv[2], sys.argv[3]
d = f'{IDX[st]:02d}-{st}'; base = os.path.join(root, 'corel-assets-hd'); out = os.path.join(base, d)
err = []; rep = {'station': st, 'dir': d, 'variants': {}}
for v in ('h1080', 'v1280'):
    r = {}
    for ext in ('webp', 'avif'):
        fs = [os.path.join(src, v, f'f_{k:03d}.{ext}') for k in range(N)]
        miss = [k for k, f in enumerate(fs) if not os.path.exists(f)]
        if miss: err.append(f'{v} {ext}: missing {len(miss)} frames, first {miss[:10]}'); continue
        extra = sorted(set(glob.glob(os.path.join(src, v, f'*.{ext}'))) - set(fs))
        if extra: err.append(f'{v} {ext}: unexpected files {extra[:5]}')
        b = [os.path.getsize(f) for f in fs]; bad = [k for k, f in enumerate(fs) if Image.open(f).size != SIZE[v]]
        if bad: err.append(f'{v} {ext}: wrong size at {bad[:10]}')
        if max(b) > MAXB: err.append(f'{v} {ext}: file over 25 MiB')
        r[ext] = dict(MB=round(sum(b) / 1e6, 2), KB_mean=round(sum(b) / N / 1024, 1), KB_max=round(max(b) / 1024, 1), KB_median=round(statistics.median(b) / 1024, 1))
    rep['variants'][v] = r
depth = {}
for dd in ('depth', 'depth-v'):
    fs = [os.path.join(src, dd, f'f_{k:03d}.png') for k in range(N)]
    have = [os.path.exists(f) for f in fs]
    if all(have):
        bad = [k for k, f in enumerate(fs) if (lambda im: im.size != DSIZE[dd] or im.mode != 'L')(Image.open(f))]
        if bad: err.append(f'{dd}: wrong size/mode at {bad[:10]}')
        depth[dd] = round(sum(os.path.getsize(f) for f in fs) / 1e6, 2)
    elif any(have): err.append(f'{dd}: partial ({sum(have)}/{N})')
# timings from per-frame logs
T = {}
for f in glob.glob(os.path.join(src, 'frames_log_*.jsonl')):
    for l in open(f):
        j = json.loads(l); T.setdefault(j.get('variant') or ('h1080' if j['res'] == '1920x1080' else 'v1280'), {})[j['frame']] = j['seconds']
for v, t in T.items():
    s = list(t.values()); rep['variants'].setdefault(v, {})['s_per_frame'] = dict(n=len(s), mean=round(sum(s) / len(s), 1), min=min(s), max=max(s), cpu_h=round(sum(s) / 3600, 2))
rep['depth_MB'] = depth; rep['errors'] = err
os.makedirs(os.path.join(root, 'report'), exist_ok=True); json.dump(rep, open(os.path.join(root, 'report', f'{st}.json'), 'w'), indent=1)
if err:
    print('FAIL', st, *err, sep='\n  '); sys.exit(1)
if os.path.exists(out): shutil.rmtree(out)
for v in ('h1080', 'v1280'):
    os.makedirs(os.path.join(out, v))
    for k in range(N):
        for ext in ('webp', 'avif'): shutil.copy2(os.path.join(src, v, f'f_{k:03d}.{ext}'), os.path.join(out, v, f'f_{k:03d}.{ext}'))
has_depth = 'depth' in depth and 'depth-v' in depth
if has_depth:
    for dd in ('depth', 'depth-v'): shutil.copytree(os.path.join(src, dd), os.path.join(out, dd))
json.dump({'station': st, 'corel_index': IDX[st], 'frames': N, 'hero_frame': 0, 'variants': ['h1080', 'v1280'], 'depth': has_depth},
          open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
stations = []
for m in sorted(glob.glob(os.path.join(base, '[0-9][0-9]-*', 'manifest.json'))):
    j = json.load(open(m)); stations.append({'dir': os.path.basename(os.path.dirname(m)), 'station': j['station'], 'corel_index': j['corel_index']})
json.dump({'version': 'hd-v1', 'stations': stations}, open(os.path.join(base, 'index.json'), 'w'), indent=1)
print('OK', st, json.dumps(rep['variants']), 'depth', depth)
