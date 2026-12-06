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
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
SD=os.path.join(ROOT,'stations',a.station); params=json.load(open(os.path.join(SD,'params.json')))
for kv in filter(None,a.set.split(',')): k,v=kv.split('='); params[k]=float(v)
mod=__import__(f'stations.{a.station}.scene',fromlist=['build'])
t0=time.time(); sc=S.reset(); E=mod.build(sc,params); cam=S.camera(sc); tb=time.time()-t0
S.render_settings(sc,tuple(map(int,a.res.split('x'))),a.spp,E['A']['exp'],a.threshold,depth=False)
sc.render.use_persistent_data=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'
print('BUILD_SECONDS',round(tb,1),flush=True)
P=json.load(open(os.path.join(SD,'camera_path.json')))['poses'] if os.path.exists(os.path.join(SD,'camera_path.json')) else []
def rss(): return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
def shoot(p,fp):
    S.set_pose(sc,cam,p,E['gz']); sc.render.filepath=fp; t=time.time(); bpy.ops.render.render(write_still=True); return round(time.time()-t,1)
if a.hero or a.pose:
    p=P[0] if a.hero and not a.pose else dict(zip(('x','y','h','yaw','pitch','lens'),map(float,a.pose.split(','))))
    dt=shoot(p,a.out); print('RENDER_SECONDS',dt,'PEAK_RSS_MB',rss(),flush=True); sys.exit(0)
idx=[]
for tok in a.frames.split(','):
    if '-' in tok: lo,hi=tok.split('-'); idx+=list(range(int(lo),int(hi)+1))
    elif tok: idx.append(int(tok))
idx=idx or list(range(len(P))); os.makedirs(a.outdir,exist_ok=True); log=open(os.path.join(a.outdir,'frames_log.jsonl'),'a')
for k in idx:
    fp=os.path.join(a.outdir,f'frame_{k:04d}.png')
    if os.path.exists(fp): print('skip',k); continue
    dt=shoot(P[k],fp); log.write(json.dumps({'station':a.station,'frame':k,'seconds':dt,'res':a.res,'spp':a.spp,'peak_rss_MB':rss(),'cam':P[k]})+'\n'); log.flush(); print('FRAME',k,dt,'s',flush=True)
