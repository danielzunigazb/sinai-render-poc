"""Station camera path: key poses (x,y,h,yaw,pitch,lens) -> N poses, arc-length parameterised Catmull-Rom, smootherstep ease
(camera rests at both ends = station centres of the global timeline). Frame 0 = hero pose.
  python scripts/station_path.py stations/<name>/keys.json [N=180] [outname=camera_path.json]  -> stations/<name>/<outname>
  HD batch: N=240, outname=camera_path_240.json (delivery-1 180-frame paths stay untouched)"""
import sys, os, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core.timeline import Path, smoother
src=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 180; K=json.load(open(src))
path=Path(K['keys']); ease=K.get('ease',0.5)
poses=[]
for k in range(N):
    t=k/(N-1); u=(1-ease)*t+ease*smoother(t); p=path.at_arc(u); p={c:round(v,4) for c,v in p.items()}; p['frame']=k
    if 'abs_z' in K: p['z']=p.pop('h')
    poses.append(p)
out=os.path.join(os.path.dirname(src),sys.argv[3] if len(sys.argv)>3 else 'camera_path.json'); json.dump({'station':K.get('station'),'frames':N,'length_m':round(path.L,1),'poses':poses},open(out,'w'),indent=0)
print('wrote',out,N,'poses, path length',round(path.L,1),'m')
