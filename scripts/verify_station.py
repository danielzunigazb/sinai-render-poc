"""Verify a downloaded all-frames-<station> artifact and record its measurements.
  python -I scripts/verify_station.py <unzipped_dir> <station> [chunk=9] [out.json]
Checks 180 contiguous frames, per-frame render seconds and peak RSS (frames_log_*.jsonl), builds a 24 fps H.264 MP4, and measures the
mean absolute difference between consecutive frames at chunk boundaries (frames rendered by different jobs) vs inside chunks: a
boundary ratio near 1.0 means no visible seam between jobs (same scene, same seed, deterministic build)."""
import sys, os, glob, json, re, subprocess, numpy as np
from PIL import Image
d, st = sys.argv[1], sys.argv[2]; chunk = int(sys.argv[3]) if len(sys.argv) > 3 else 9
out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(d, f'verify_{st}.json')
fr = sorted(int(re.findall(r'(\d+)', os.path.basename(p))[0]) for p in glob.glob(os.path.join(d, 'frame_*.png')))
missing = sorted(set(range(180)) - set(fr))
logs = [json.loads(l) for p in glob.glob(os.path.join(d, 'frames_log*.jsonl')) for l in open(p) if l.strip()]
secs = [l['seconds'] for l in logs]; rss = [l.get('peak_rss_MB', 0) for l in logs]
def load(k): return np.asarray(Image.open(os.path.join(d, f'frame_{k:04d}.png')).convert('RGB').resize((480, 270)), dtype=np.float32)
diffs = {}; prev = None
for k in range(180):
    if k in missing: prev = None; continue
    a = load(k)
    if prev is not None: diffs[k] = float(np.abs(a - prev).mean())
    prev = a
bnd = [v for k, v in diffs.items() if k % chunk == 0]; inn = [v for k, v in diffs.items() if k % chunk != 0]
mp4 = os.path.join(d, f'{st}_24fps.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(d, 'frame_%04d.png'), '-c:v', 'libx264', '-crf', '20',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4], check=True)
R = dict(station=st, frames=len(fr), contiguous=not missing, missing=missing, logged_frames=len(logs),
         s_per_frame_mean=round(float(np.mean(secs)), 1) if secs else None, s_per_frame_min=min(secs) if secs else None, s_per_frame_max=max(secs) if secs else None,
         cpu_s_total=round(float(np.sum(secs)), 0) if secs else None, peak_rss_MB=max(rss) if rss else None,
         diff_boundary_mean=round(float(np.mean(bnd)), 3), diff_inside_mean=round(float(np.mean(inn)), 3),
         boundary_ratio=round(float(np.mean(bnd) / np.mean(inn)), 3), diff_max=round(max(diffs.values()), 3), mp4=os.path.basename(mp4), mp4_bytes=os.path.getsize(mp4))
json.dump(R, open(out, 'w'), indent=1); print(json.dumps(R))
