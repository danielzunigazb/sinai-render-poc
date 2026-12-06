"""Station 9 — La venida (Acts 1:11 "this same Jesus... shall so come in like manner"; Zech 14:4 "his feet shall stand in that day
upon the mount of Olives"; Rev 1:7 "behold, he cometh with clouds"). Family: Eternity (K4 sky kit) over the Jerusalem DEM.
High above the city at dawn: a broken sea of cloud lit gold from below the horizon, an opening in the clouds over the Mount of
Olives and a column of light descending through it onto the mount; the city and the hills seen through the gaps."""
import os, sys, math, numpy as np, bmesh, bpy
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
from core import scene as S
from kits import jerusalem as J, sky as K4
sys.path.insert(0,os.path.join(ROOT,'stations')); from sion.scene import CITY, inside
from cristo.scene import city_ad30
OLIVET=(720.0,-40.0)
def build(sc,A):
    A={**A,'focus':(0.0,0.0),'radius':500.0}
    gz,nz,rng,M=J.landscape(sc,A,keepout=lambda x,y: True,trees=0,shrubs=0,stones=0)
    city_ad30(sc,gz,rng,A,float(A.get('lamps',3.0)),n_low=300,n_up=400)
    zc=float(A.get('deck_z',520)); th=float(A.get('deck_th',260))
    K4.cloud_deck('cloud_deck',300,0,zc,th,float(A.get('deck_size',9000)),float(A.get('deck_density',0.035)),float(A.get('coverage',0.50)),seed=7.0,hole=(OLIVET[0],OLIVET[1],420.0))
    K4.light_column('descending_light',OLIVET[0],OLIVET[1],gz(*OLIVET)-5,zc+th+900,120,float(A.get('light',2.5)),density=0.08)
    # (a broad halo volume doubled the render cost: dropped)
    J.point_light(sc,'olivet_glow',(OLIVET[0],OLIVET[1],gz(*OLIVET)+40),float(A.get('glow',4.0e6)),(1.0,0.90,0.72),size=30.0)
    J.finish(sc,A)
    return dict(gz=gz,A=A,anchors=dict(olivet=list(OLIVET)))
