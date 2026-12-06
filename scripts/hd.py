"""HD batch helpers (BRIEF-render-HD: h1080 = 1920x1080, v1280 = 720x1280 vertical, 240 frames, optional 8-bit depth).
The vertical variant is ANOTHER CAMERA, not a crop: same position and path, Blender sensor fitted to the long (vertical) side,
focal length scaled by lens_mul (wider horizontal view than a crop) and a vertical lens shift (shift_y < 0 lifts the subject
into the upper third without tilting verticals; the phone's text panel covers the lower 45 %). Per-station values: stations/<name>/hd.json
  {"set": {param: value, ...}  (scene param overrides for the HD batch),
   "vertical": {"lens_mul": 0.62, "shift_y": -0.16, "yaw": 0.0, "pitch": 0.0}}
Depth: Cycles Z pass (respects alpha cut-outs via pass_alpha_threshold; volumes write no depth), log-mapped with a FIXED range for all
stations and frames: white = 1 m (near), black = 20 km or sky (far); box-downscaled to 480x270 (h1080) / 180x320 (v1280)."""
import json, os, math
import numpy as np
VARIANTS = {'h1080': (1920, 1080), 'v1280': (720, 1280)}
DEPTH = {'h1080': (480, 270), 'v1280': (180, 320)}
NEAR, FAR = 1.0, 20000.0
DEFAULT_V = {'lens_mul': 0.62, 'shift_y': -0.16, 'yaw': 0.0, 'pitch': 0.0}

def load_cfg(path):
    c = json.load(open(path)) if path and os.path.exists(path) else {}
    v = dict(DEFAULT_V); v.update(c.get('vertical', {})); c['vertical'] = v; c.setdefault('set', {}); return c

def adjust(cam, pose, variant, cfg):
    """Call AFTER the pipeline placed the camera for `pose` (position/rotation/lens of the 16:9 path)."""
    cd = cam.data; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36
    if variant != 'v1280':
        cd.shift_x = cd.shift_y = 0.0; return
    v = cfg['vertical']
    cd.lens = pose['lens'] * v['lens_mul']; cd.shift_x = 0.0; cd.shift_y = v['shift_y']
    cam.rotation_euler = (math.radians(90 + pose['pitch'] + v['pitch']), math.radians(pose.get('roll', 0.0)), math.radians(-(pose['yaw'] + v['yaw'])))

def fill_volume_holes(Z):
    """Pixels whose camera samples all ended inside a volume (smoke, cloud) get no surface depth and read as 'far' speckles
    over the terrain. Far regions connected to the top edge are sky; enclosed far islands are filled from the nearest surface pixel."""
    from scipy import ndimage
    Z = np.asarray(Z, np.float64); far = ~np.isfinite(Z) | (Z >= FAR) | (Z <= 0)
    lab, n = ndimage.label(far, structure=np.ones((3, 3), bool)); top = np.unique(lab[0][lab[0] > 0])
    sky = np.isin(lab, top)   # sky = far regions connected to the top edge; enclosed far islands are volume holes
    holes = far & ~sky
    if holes.any() and (~far).any():
        idx = ndimage.distance_transform_edt(far, return_distances=False, return_indices=True)
        Z = Z.copy(); Z[holes] = Z[idx[0][holes], idx[1][holes]]
    return Z

def depth_to_u8(Z):
    Z = fill_volume_holes(Z); sky = ~np.isfinite(Z) | (Z >= FAR) | (Z <= 0)
    v = 1.0 - np.log(np.clip(Z, NEAR, FAR) / NEAR) / math.log(FAR / NEAR); v[sky] = 0.0
    return np.clip(np.round(v * 255), 0, 255).astype(np.uint8)

def save_depth(sc, png_path, variant):
    """Extract the Z pass of the last render ('Render Result'), map and downscale; restores PNG16 output settings."""
    import bpy, OpenEXR
    from PIL import Image
    img = bpy.data.images['Render Result']; s = sc.render.image_settings; tmp = png_path + '.tmp.exr'
    s.media_type = 'MULTI_LAYER_IMAGE'; s.file_format = 'OPEN_EXR_MULTILAYER'; s.color_depth = '32'; img.save_render(tmp, scene=sc)
    s.media_type = 'IMAGE'; s.file_format = 'PNG'; s.color_depth = '16'; s.color_mode = 'RGB'
    RX, RY = sc.render.resolution_x, sc.render.resolution_y
    with OpenEXR.File(tmp) as f:
        Z = [np.asarray(c.pixels, np.float32) for p in f.parts for k, c in p.channels.items() if k.endswith('Depth.Z') or k.endswith('Depth.V')]
    os.remove(tmp)
    if not Z: raise RuntimeError('no Depth channel in EXR (use_pass_z off?)')
    Z = Z[0].reshape(RY, RX)
    u8 = depth_to_u8(Z)
    Image.fromarray(u8, 'L').resize(DEPTH[variant], Image.BOX).save(png_path, optimize=True)
