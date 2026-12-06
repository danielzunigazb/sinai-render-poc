"""Generic DEM fetch (AWS Open Data 'Terrain Tiles', Terrarium encoding, public domain/open sources) + local ENU sampling.
usage: python core/dem.py <out_prefix> <lat> <lon> <z> <R>    -> <out_prefix>.npy + .json"""
import math, sys, io, json, urllib.request, numpy as np
from scipy.ndimage import map_coordinates
def fetch(prefix,lat,lon,z,R):
    from PIL import Image
    n=2**z; x=(lon+180)/360*n; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n; x0,y0=int(x)-R,int(y)-R; W=2*R+1
    out=np.zeros((256*W,256*W),np.float32)
    for j in range(W):
        for i in range(W):
            u=f"https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x0+i}/{y0+j}.png"
            a=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=60).read())).convert('RGB'),np.float32)
            out[j*256:(j+1)*256,i*256:(i+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    mpp=40075016.686*math.cos(math.radians(lat))/(256*n)
    np.save(prefix+'.npy',out); json.dump({'z':z,'x0':x0,'y0':y0,'tiles':W,'mpp':mpp,'lat':lat,'lon':lon},open(prefix+'.json','w'))
    print(out.shape,float(out.min()),float(out.max()),mpp)
class DEM:
    def __init__(s,prefix): s.d=np.load(prefix+'.npy'); s.m=json.load(open(prefix+'.json'))
    def px(s,lat,lon):
        n=2**s.m['z']; x=(lon+180)/360*n; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
        return (x-s.m['x0'])*256,(y-s.m['y0'])*256
    def sample_enu(s,lat0,lon0,E,N):
        cx,cy=s.px(lat0,lon0); mpp=s.m['mpp']
        return map_coordinates(s.d,[cy-N/mpp,cx+E/mpp],order=3,mode='nearest').astype(np.float32)
if __name__=='__main__': fetch(sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]))
