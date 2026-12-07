"""Scroll-synchronised camera trajectory v2 (look-at driven). Static scene, moving camera => identical geometry every frame.
Position: centripetal Catmull-Rom through key positions; the camera rides at height h above a *smoothed* ground.
Orientation is derived, not hand-set: yaw = bearing to the Tabernacle court + bias(t);  pitch = elevation of the court + 0.5*half-VFOV + extra(t)
(keeps the court in the lower third while the massif and the smoke column fill the frame). Frame 0 reproduces the hero (yaw -10, pitch 14, lens 22).
  python scripts/camera_path.py [N] [out=data/camera_path_sinai.json]   (HD batch: 240 data/camera_path_sinai_240.json)"""
import json, math, sys, numpy as np
COURT=(-104.0,5.0); SUMMIT=(-488.0,1538.0)
_d=np.load('data/terrain_near.npz'); _us,_vs,_H=_d['us'],_d['vs'],_d['H']
def gz(x,y):
    i=np.clip((x-_us[0])/2.5,0,len(_us)-1.001); j=np.clip((y-_vs[0])/2.5,0,len(_vs)-1.001); i0=int(i); j0=int(j); fx=i-i0; fy=j-j0
    return float(_H[j0,i0]*(1-fx)*(1-fy)+_H[j0,i0+1]*fx*(1-fy)+_H[j0+1,i0]*(1-fx)*fy+_H[j0+1,i0+1]*fx*fy)
def gz_s(x,y,r=5.0): return float(np.mean([gz(x+a,y+b) for a in (-r,0,r) for b in (-r,0,r)]))
def bearing(x,y,tx,ty): return math.degrees(math.atan2(tx-x,ty-y))
def vhalf(lens): return math.degrees(math.atan(10.125/lens))
# t, x, y, h(above ground), lens, [yaw bias, pitch extra] (None => solved so frame 0 == hero)
KEYS=[(0.00,-50.0,-175.0,4.0,22.0,None,None),
      (0.30,-62.0,-122.0,5.0,24.0, 4.0, 5.5),
      (0.62,-80.0, -64.0,5.0,26.0, 2.0, 3.0),
      (1.00,-95.0, -30.0,3.5,28.0, 0.0, 7.5)]
def ease(t): return t*t*t*(t*(6*t-15)+10)
def _cr(p0,p1,p2,p3,u): return 0.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3)
def _solve_keys():
    ks=[list(k) for k in KEYS]; k0=ks[0]; z0=gz(k0[1],k0[2])+k0[3]
    e=math.degrees(math.atan2(gz(*COURT)-z0,math.hypot(COURT[0]-k0[1],COURT[1]-k0[2])))
    k0[5]=-10.0-bearing(k0[1],k0[2],*COURT); k0[6]=14.0-(e+0.5*vhalf(k0[4])); return ks
KS=_solve_keys()
def pose(t):
    t=min(1,max(0,t)); t=0.5*t+0.5*ease(t); ks=KS
    i=max(j for j in range(len(ks)-1) if ks[j][0]<=t) if t<1 else len(ks)-2; u=(t-ks[i][0])/(ks[i+1][0]-ks[i][0]); P=lambda k: ks[min(max(k,0),len(ks)-1)]
    f=lambda c:_cr(P(i-1)[c],P(i)[c],P(i+1)[c],P(i+2)[c],u)
    x,y,h,lens,bias,extra=f(1),f(2),f(3),f(4),f(5),f(6)
    zc=gz_s(x,y)+h; e=math.degrees(math.atan2(gz(*COURT)-zc,math.hypot(COURT[0]-x,COURT[1]-y)))
    return dict(x=x,y=y,h=h,zg=zc,lens=lens,yaw=bearing(x,y,*COURT)+bias,pitch=e+0.5*vhalf(lens)+extra)
if __name__=='__main__':
    N=int(sys.argv[1]) if len(sys.argv)>1 else 180
    P=[pose(k/(N-1)) for k in range(N)]
    z=np.array([p['zg'] for p in P]); zs=np.convolve(np.pad(z,(6,6),mode='edge'),np.ones(13)/13,mode='valid')   # smooth the camera's vertical path
    for p,zz in zip(P,zs): p['z']=float(zz); p['h']=float(zz-gz_s(p['x'],p['y']))
    # keep >=1.5 m above the FAR terrain mesh too (coarse 70 m grid, zoff -6 m) — it pokes above the near terrain on a dune near frame
    # 75 of the 240-frame path and cut the bottom of the frame. Lift = local deficit, dilated and smoothed, so the move stays smooth.
    _f=np.load('data/terrain_far.npz'); fu,fv,FH=_f['us'],_f['vs'],_f['H']-6.0
    def gf(x,y):
        i=np.clip((x-fu[0])/(fu[1]-fu[0]),0,len(fu)-1.001); j=np.clip((y-fv[0])/(fv[1]-fv[0]),0,len(fv)-1.001); i0=int(i); j0=int(j); fx=i-i0; fy=j-j0
        return float(FH[j0,i0]*(1-fx)*(1-fy)+FH[j0,i0+1]*fx*(1-fy)+FH[j0+1,i0]*(1-fx)*fy+FH[j0+1,i0+1]*fx*fy)
    deficit=np.array([max(0.0,max(gf(p['x']+a,p['y']+b) for a in (-4,0,4) for b in (-4,0,4,8))+1.5-p['z']) for p in P])
    W=2*round(15*(N-1)/179)+1; dil=np.array([deficit[max(0,k-W//2):k+W//2+1].max() for k in range(N)])
    lift=np.convolve(np.pad(dil,(W//2,W//2),mode='edge'),np.ones(W)/W,mode='valid')
    for p,l in zip(P,lift): p['z']=float(p['z']+l); p['h']=float(p['z']-gz_s(p['x'],p['y']))
    print('far-terrain lift: max %.2f m over %d frames'%(lift.max(),int((lift>0.01).sum())))
    json.dump({'station':'sinai','version':2,'frames':N,'frame_size':[1920,1080],'poses':[dict(frame=k,**p) for k,p in enumerate(P)]},open(sys.argv[2] if len(sys.argv)>2 else 'data/camera_path_sinai.json','w'),indent=1)
    for k in (0,45,90,135,N-1): p=P[k]; print(k,{a:round(b,1) for a,b in p.items() if a in('x','y','z','yaw','pitch','lens')})
    ds=[math.dist((P[i]['x'],P[i]['y'],P[i]['z']),(P[i+1]['x'],P[i+1]['y'],P[i+1]['z'])) for i in range(N-1)]; print('path length %.0f m, step max %.2f m'%(sum(ds),max(ds)))
