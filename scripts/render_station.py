"""Generic station renderer (any station in stations/<name>/). Builds the scene ONCE, then renders path poses (camera-only motion).
  python scripts/render_station.py --station moriah --hero --res 1280x720 --spp 24 --out hero.png        (frame 0 of the path)
  python scripts/render_station.py --station moriah --frames 0-8 --outdir out --res 960x540 --spp 24      (Actions shard)
Resumable: existing frame_XXXX.png are skipped. One JSON line per frame in <outdir>/frames_log.jsonl (seconds, res, spp, pose).
Station contract: stations/<name>/scene.py::build(scene, params)->{gz,A}; params.json (scene params); camera_path.json (poses)."""
import sys, os, json, time, math, argparse, resource
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..'); sys.path.insert(0,HERE); sys.path.insert(0,ROOT)
import bpy
from core import scene as S
ap=argparse.ArgumentParser()
ap.add_argument('--station',required=True); ap.add_argument('--frames',default=''); ap.add_argument('--outdir',default='out')
ap.add_argument('--res',default='960x540'); ap.add_argument('--spp',type=int,default=24); ap.add_argument('--threshold',type=float,default=0.02)
ap.add_argument('--hero',action='store_true'); ap.add_argument('--pose',default=''); ap.add_argument('--out',default='hero.png'); ap.add_argument('--set',default='')
ap.add_argument('--device',default='CPU')
ap.add_argument('--variant',default='',help='HD batch: h1080|v1280 (sets resolution, vertical camera, hd.json overrides)')
ap.add_argument('--path',default='camera_path.json',help='camera path file inside the station folder (HD: camera_path_240.json)')
ap.add_argument('--depth',action='store_true',help='also write depth_XXXX.png (8-bit, see scripts/hd.py)')
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
SD=os.path.join(ROOT,'stations',a.station); params=json.load(open(os.path.join(SD,'params.json')))
import hd
HDC=hd.load_cfg(os.path.join(SD,'hd.json')) if a.variant else None
if HDC: params.update(HDC['set'])
if a.variant and a.res=='960x540': a.res='%dx%d'%hd.VARIANTS[a.variant]   # explicit --res = scaled preview
for kv in filter(None,a.set.split(',')): k,v=kv.split('='); params[k]=float(v)
mod=__import__(f'stations.{a.station}.scene',fromlist=['build'])
t0=time.time(); sc=S.reset(); E=mod.build(sc,params); cam=S.camera(sc); tb=time.time()-t0
S.render_settings(sc,tuple(map(int,a.res.split('x'))),a.spp,E['A']['exp'],a.threshold,depth=a.depth)
if 'volume_step_rate' in params: sc.cycles.volume_step_rate=float(params['volume_step_rate'])   # optional per-station overrides
if 'volume_biased' in params: sc.cycles.volume_biased=bool(params['volume_biased'])
if 'volume_guiding' in params: sc.cycles.use_volume_guiding=bool(params['volume_guiding'])
import devices; DEV=devices.select(sc,a.device); sc.cycles.denoiser='OPENIMAGEDENOISE'; print('DEVICE',DEV,flush=True)   # same denoiser on CPU and GPU
sc.render.use_persistent_data=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'
print('BUILD_SECONDS',round(tb,1),flush=True)
P=json.load(open(os.path.join(SD,a.path)))['poses'] if os.path.exists(os.path.join(SD,a.path)) else []
def rss(): return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
def shoot(p,fp):
    S.set_pose(sc,cam,p,E['gz'])
    if a.variant: hd.adjust(cam,p,a.variant,HDC)
    sc.render.filepath=fp; t=time.time(); bpy.ops.render.render(write_still=True); return round(time.time()-t,1)
if a.hero or a.pose:
    p=P[0] if a.hero and not a.pose else dict(zip(('x','y','h','yaw','pitch','lens'),map(float,a.pose.split(','))))
    dt=shoot(p,a.out)
    if a.depth: hd.save_depth(sc,a.out.rsplit('.',1)[0]+'_depth.png',a.variant or 'h1080')
    print('RENDER_SECONDS',dt,'PEAK_RSS_MB',rss(),flush=True); sys.exit(0)
idx=[]
for tok in a.frames.split(','):
    if '-' in tok: lo,hi=tok.split('-'); idx+=list(range(int(lo),int(hi)+1))
    elif tok: idx.append(int(tok))
idx=idx or list(range(len(P))); os.makedirs(a.outdir,exist_ok=True); log=open(os.path.join(a.outdir,'frames_log.jsonl'),'a')
for k in idx:
    fp=os.path.join(a.outdir,f'frame_{k:04d}.png')
    if os.path.exists(fp) and (not a.depth or os.path.exists(os.path.join(a.outdir,f'depth_{k:04d}.png'))): print('skip',k); continue
    dt=shoot(P[k],fp)
    if a.depth: hd.save_depth(sc,os.path.join(a.outdir,f'depth_{k:04d}.png'),a.variant or 'h1080')
    log.write(json.dumps({'station':a.station,'frame':k,'seconds':dt,'variant':a.variant,'lens_used':round(cam.data.lens,3),'shift_y':cam.data.shift_y,'res':a.res,'spp':a.spp,'peak_rss_MB':rss(),'cam':P[k]})+'\n'); log.flush(); print('FRAME',k,dt,'s',flush=True)
