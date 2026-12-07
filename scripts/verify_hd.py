"""Temporal checks of one HD station (decoded WebP, downscaled to 1/4): consecutive-frame difference, chunk-boundary ratio,
second-difference flicker outliers, review MP4s (24 fps, outside the delivery folder), contact sheet.
  python -I scripts/verify_hd.py <enc_dir> <station> <out_dir> [chunk_h=24] [chunk_v=24]"""
import sys, os, json, subprocess, numpy as np
from PIL import Image
src, st, out = sys.argv[1], sys.argv[2], sys.argv[3]; CH = {'h1080': int(sys.argv[4]) if len(sys.argv) > 4 else 24, 'v1280': int(sys.argv[5]) if len(sys.argv) > 5 else 24}
os.makedirs(out, exist_ok=True); rep = {'station': st}
for v in ('h1080', 'v1280'):
    fs = [os.path.join(src, v, f'f_{k:03d}.webp') for k in range(240)]
    A = []
    for f in fs:
        im = Image.open(f).convert('RGB'); A.append(np.asarray(im.resize((im.width // 4, im.height // 4), Image.BOX), np.float32) / 255)
    A = np.stack(A); d = np.abs(np.diff(A, axis=0)).mean(axis=(1, 2, 3))          # d[k] = |f[k+1]-f[k]|
    c = CH[v]; bnd = [k - 1 for k in range(c, 240, c)]; inner = [k for k in range(239) if k not in bnd]
    sd = np.abs(A[2:] + A[:-2] - 2 * A[1:-1]).mean(axis=(1, 2, 3))                   # flicker: frame k+1 vs mean of neighbours
    z = (sd - np.median(sd)) / (1.4826 * np.median(np.abs(sd - np.median(sd))) + 1e-9)
    rep[v] = dict(diff_mean=round(float(d.mean()), 5), diff_max=round(float(d.max()), 5), diff_max_at=int(d.argmax()),
                  boundary_ratio=round(float(d[bnd].mean() / d[inner].mean()), 3), flicker_outliers=[int(k + 1) for k in np.where(z > 6)[0]],
                  first_last_luma=[round(float(A[0].mean()), 3), round(float(A[-1].mean()), 3)])
    mp4 = os.path.join(out, f'{st}_{v}_review_24fps.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '24', '-i', os.path.join(src, v, 'f_%03d.webp'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-maxrate', '18M', '-bufsize', '36M', mp4], check=True)
    rep[v]['review_mp4'] = os.path.basename(mp4)
    ks = [0, 40, 80, 120, 160, 200, 239]; th = [Image.open(fs[k]).convert('RGB') for k in ks]
    tw, tt = (320, 180) if v == 'h1080' else (144, 256); sheet = Image.new('RGB', (len(ks) * (tw + 4), tt), 'white')
    for i, im in enumerate(th): sheet.paste(im.resize((tw, tt), Image.LANCZOS), (i * (tw + 4), 0))
    sheet.save(os.path.join(out, f'{st}_{v}_contact.jpg'), quality=85)
json.dump(rep, open(os.path.join(out, f'verify_hd_{st}.json'), 'w'), indent=1); print(json.dumps(rep))
