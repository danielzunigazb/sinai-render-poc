"""Package one verified station for web integration.
  python -I scripts/package_station.py <frames_dir> <station> <corel_index> <hero_image> <out_root> [verify.json]
Writes <out_root>/<NN>-<station>/ : webp960/f_000..179.webp (q75), avif960/*.avif (q50), poster_1280.{webp,avif,jpg} (station still and
static fallback), preview_24fps.mp4, manifest.json. Frame 0 is the station's rest pose (hero composition)."""
import sys, os, glob, json, shutil, hashlib
from PIL import Image
d, st, idx, hero, root = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
ver = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else {}
out = os.path.join(root, f'{idx:02d}-{st}'); os.makedirs(out, exist_ok=True)
pngs = sorted(glob.glob(os.path.join(d, 'frame_*.png'))); assert len(pngs) == 180, len(pngs)
V = {}
for vid, ext, kw in (('webp960', 'webp', dict(format='WEBP', quality=75, method=4)), ('avif960', 'avif', dict(format='AVIF', quality=50, speed=6))):
    od = os.path.join(out, vid); os.makedirs(od, exist_ok=True); sizes = []
    for k, p in enumerate(pngs):
        fp = os.path.join(od, f'f_{k:03d}.{ext}'); Image.open(p).convert('RGB').save(fp, **kw); sizes.append(os.path.getsize(fp))
    V[vid] = dict(dir=vid, ext=ext, w=960, h=540, pattern=f'{vid}/f_{{000}}.{ext}', bytes_total=sum(sizes), KB_avg=round(sum(sizes) / 180 / 1024, 1), KB_max=round(max(sizes) / 1024, 1))
im = Image.open(hero).convert('RGB'); src_w = im.width
if im.width != 1280: im = im.resize((1280, 720), Image.LANCZOS)
P = {}
for ext, kw in (('webp', dict(format='WEBP', quality=80, method=5)), ('avif', dict(format='AVIF', quality=55, speed=5)), ('jpg', dict(format='JPEG', quality=82, optimize=True, progressive=True))):
    fp = os.path.join(out, f'poster_1280.{ext}'); im.save(fp, **kw); P[ext] = dict(file=f'poster_1280.{ext}', KB=round(os.path.getsize(fp) / 1024, 1))
mp4 = os.path.join(d, f'{st}_24fps.mp4')
if os.path.exists(mp4): shutil.copy(mp4, os.path.join(out, 'preview_24fps.mp4'))
MiB = 1048576
man = dict(station=st, corel_index=idx, corel_progress_center=round((idx - 1) / 9, 4), frames=180, hero_frame=0, fps_nominal=24,
           semantics='frame 0 = station rest pose (hero composition); frames 1..179 = slow camera move away from the rest pose (arc-length, eased); scroll-scrubbed, bidirectional',
           variants=V, posters=P, poster_source_width=src_w, preview='preview_24fps.mp4' if os.path.exists(mp4) else None,
           decoded_cache=dict(MiB_per_frame_960=round(960 * 540 * 4 / MiB, 2), frames_in_64MiB_960=int(64 * MiB // (960 * 540 * 4))),
           render=dict(res='960x540', spp=ver.get('spp', 24), s_per_frame_mean=ver.get('s_per_frame_mean'), boundary_ratio=ver.get('boundary_ratio')),
           checksum_sha1_first_last=[hashlib.sha1(open(os.path.join(out, 'webp960', f), 'rb').read()).hexdigest()[:12] for f in ('f_000.webp', 'f_179.webp')])
json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(dict(station=st, webp_MB=round(V['webp960']['bytes_total'] / 1e6, 2), avif_MB=round(V['avif960']['bytes_total'] / 1e6, 2), poster_webp_KB=P['webp']['KB'])))
