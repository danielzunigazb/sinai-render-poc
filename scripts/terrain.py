"""DEM -> local ENU heightfield. Origin = (LAT0,LON0). x=east, y=north, z=up (metres)."""
import numpy as np, json, math
from scipy.ndimage import map_coordinates
M_PER_DEG_LAT=110574.0
def load(z=13):
    d=np.load(f'data/dem_z{z}.npy'); m=json.load(open(f'data/dem_z{z}.json')); return d,m
def latlon_to_px(lat,lon,m):
    n=2**m['z']; x=(lon+180)/360*n; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
    return (x-m['x0'])*256,(y-m['y0'])*256
def sample_grid(lat0,lon0,xmin,xmax,ymin,ymax,step,z=13):
    d,m=load(z); mpp=m['mpp']; cx,cy=latlon_to_px(lat0,lon0,m)
    xs=np.arange(xmin,xmax+step/2,step); ys=np.arange(ymin,ymax+step/2,step)
    X,Y=np.meshgrid(xs,ys)
    px=cx+X/mpp; py=cy-Y/mpp
    H=map_coordinates(d,[py,px],order=3,mode='nearest').astype(np.float32)
    return xs,ys,H
if __name__=='__main__':
    # profile from plain toward Ras Sufsafeh
    for lat in np.arange(28.50,28.60,0.005):
        xs,ys,H=sample_grid(lat,33.965,0,1,0,1,1); print(round(lat,3),round(float(H[0,0])))
