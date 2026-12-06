"""Light photographic finishing (vignette, warm/cool split-tone, soft highlight bloom, fine grain). Deterministic. usage: post_grade.py in.png out.png"""
import sys, numpy as np, bpy
from scipy.ndimage import gaussian_filter
src,dst=sys.argv[1],sys.argv[2]
im=bpy.data.images.load(src); 
w,h=im.size; a=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1,:,:3].copy()   # flip to top-down; display-referred
a=np.clip(a,0,1)
a=np.where(a<=0.0031308,a*12.92,1.055*np.power(a,1/2.4)-0.055).astype(np.float32)   # Blender gives linear floats -> sRGB-encode so the grade works in display space
lum=(a*[0.2126,0.7152,0.0722]).sum(-1,keepdims=True)
# split tone: warm highlights, cool-teal shadows (subtle)
a=a+((lum**2)*np.array([0.030,0.012,-0.020]))+((1-lum)**2*np.array([-0.012,0.002,0.020]))*0.6
# soft bloom on highlights
hi=np.clip(a-0.72,0,1); bloom=np.stack([gaussian_filter(hi[...,c],18) for c in range(3)],-1)*0.9+np.stack([gaussian_filter(hi[...,c],5) for c in range(3)],-1)*0.4
a=a+bloom
# contrast curve (gentle S) + vignette
a=np.clip(a,0,1); a=a+0.12*(a-0.5)*(1-np.abs(2*a-1))*2*0.5
yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2)/(w/2),(yy-h*0.52)/(h/2)); a*=(1-0.22*np.clip(r-0.45,0,1.2)**1.6)[...,None]
# film grain (luma-dependent, fixed seed)
rng=np.random.default_rng(11); g=gaussian_filter(rng.normal(size=(h,w)).astype(np.float32),0.7); g/=g.std(); a+= (g*0.010*(1-0.5*lum[...,0]))[...,None]
a=np.clip(a,0,1)
from PIL import Image
Image.fromarray((np.clip(a,0,1)*255+0.5).astype(np.uint8)).save(dst,optimize=True)
print('graded ->',dst)
