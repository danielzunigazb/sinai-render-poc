"""HD batch: remove vertical camera judder on stepped (terraced) ground.
set_pose() places the camera at gz(x,y)+h, so a camera flying over terraces copies every step (up to 0.23 m in one frame).
This writes an absolute, smoothed height 'z' into the station's camera path (set_pose uses 'z' when present):
  z_raw = gz + h  ->  Gaussian smoothing (sigma frames, edge-padded; both end poses, incl. frame 0 = hero, pinned exactly)
  -> smooth local lift wherever the camera would drop below min(local ground max + CLEAR*h, original z): never closer to the ground than
   90 % of the designed height, and never lifted above the original path.
x, y, yaw, pitch, lens are untouched.
  python scripts/smooth_path_z.py <station> [sigma=10] [path=camera_path_240.json]"""
import sys, os, json, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import core.scene as S
st = sys.argv[1]; sig = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0; name = sys.argv[3] if len(sys.argv) > 3 else 'camera_path_240.json'
CLEAR = 0.9
SD = os.path.join(ROOT, 'stations', st); fp = os.path.join(SD, name); J = json.load(open(fp)); P = J['poses']
assert 'h' in P[0], 'path already absolute'
mod = __import__(f'stations.{st}.scene', fromlist=['build']); sc = S.reset(); E = mod.build(sc, json.load(open(os.path.join(SD, 'params.json'))))
g = np.array([E['gz'](p['x'], p['y']) for p in P]); h = np.array([p['h'] for p in P]); z0 = g + h
# local ground maximum around the camera (+-2 m), so the lift also guards against terrace edges next to the camera
gm = np.array([max(E['gz'](p['x'] + a, p['y'] + b) for a in (-2, 0, 2) for b in (-2, 0, 2)) for p in P])
R = int(3 * sig); k = np.exp(-0.5 * (np.arange(-R, R + 1) / sig) ** 2); k /= k.sum()
sm = lambda s: np.convolve(np.pad(s, (R, R), mode='edge'), k, mode='valid')
z = sm(z0)
deficit = np.maximum(0, np.minimum(gm + CLEAR * h, z0) - z)   # never above the original height (keeps the hero pose)
if deficit.max() > 0:
    W = R; dil = np.array([deficit[max(0, i - W):i + W + 1].max() for i in range(len(P))]); z = z + sm(dil)
# pin both ends exactly (frame 0 = hero, last = station rest pose) with smootherstep corrections over 3*sigma frames
n = len(P); t = np.clip(np.arange(n) / R, 0, 1); w0 = 1 - t ** 3 * (t * (6 * t - 15) + 10); w1 = w0[::-1]
z = z + (z0[0] - z[0]) * w0 + (z0[-1] - z[-1]) * w1
d2 = np.abs(np.diff(z, 2)); d2o = np.abs(np.diff(z0, 2))
for p, zz in zip(P, z): p['z'] = round(float(zz), 4)
J['z_smoothing'] = {'sigma_frames': sig, 'clear_frac': CLEAR, 'note': 'absolute z = smoothed gz+h (scripts/smooth_path_z.py)'}
json.dump(J, open(fp, 'w'), indent=0)
print(f'{st}: max|d2z| {d2o.max():.4f} -> {d2.max():.4f}; max |dz| {np.abs(z - z0).max():.3f} m; frame0 dz {z[0] - z0[0]:+.4f} m; last dz {z[-1] - z0[-1]:+.4f} m; '
      f'min clearance (z-gm)/h {((z - gm) / h).min():.2f}; frames changed >1 cm: {int((np.abs(z - z0) > 0.01).sum())} '
      f'({int(np.argmax(np.abs(z - z0) > 0.01))}..{len(P) - 1 - int(np.argmax(np.abs(z - z0)[::-1] > 0.01))})')
