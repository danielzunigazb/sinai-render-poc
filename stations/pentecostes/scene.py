"""Station 8 — Pentecostés (Acts 2:1-6 "a sound from heaven as of a rushing mighty wind... cloven tongues like as of fire... the
multitude came together"). Family: Jerusalem through time, epoch 4 (AD 30, same city as station 7), morning of the third hour.
From the roofs of the upper city: the house of the upper room with fire-light pouring from its windows and roof, the wind sweeping
dust across the roofs, the crowd gathering in the street and the square below, Herod's temple beyond in morning light."""
import os, sys, math, numpy as np, bmesh, bpy
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
from core import scene as S
from kits import jerusalem as J, judean_limestone as K3
import assets as AS
sys.path.insert(0,os.path.join(ROOT,'stations')); from sion.scene import CITY, inside
from templo.scene import MOUNT, in_mount
from cristo.scene import city_ad30, in_west, WEST
HOUSE=(-168.0,-96.0); SQUARE=(-135.0,-70.0); CAM=(-205.0,-128.0)
def build(sc,A):
    A={**A,'focus':(-120.0,-60.0),'radius':650.0}
    hole=lambda x,y: math.hypot(x-HOUSE[0],y-HOUSE[1])<11 or math.hypot(x-SQUARE[0],y-SQUARE[1])<20 or math.hypot(x-CAM[0],y-CAM[1])<9 or abs((y-HOUSE[1])-(x-HOUSE[0])*0.35)<3.5 and HOUSE[0]-60<x<HOUSE[0]+40
    keep=lambda x,y: inside(x,y) or in_mount(x,y) or in_west(x,y)
    gz,nz,rng,M=J.landscape(sc,A,keepout=keep,trees=260,shrubs=5000,stones=1600,season='spring')
    city_ad30(sc,gz,rng,A,float(A.get('lamps',0.6)),n_low=360,n_up=700,hole=hole)
    m_pl=J.plaster_mat('upper_house',(0.70,0.64,0.54,1)); m_roof=J.plaster_mat('roof_clay2',(0.50,0.43,0.35,1))
    m_fire=J.emissive_mat('fire_window',(1.0,0.55,0.18,1),float(A.get('fire',60.0)))
    # the house: lower storey + upper room (Acts 1:13), outside stair, parapet; the camera's own roof terrace in the foreground
    hx,hy=HOUSE; z0=min(gz(hx+dx,hy+dy) for dx in (-7,7) for dy in (-6,6)); z1=max(gz(hx+dx,hy+dy) for dx in (-7,7) for dy in (-6,6))
    hb=bmesh.new(); J.box(hb,(hx,hy,(z0-1+z1+5)/2),(14,12,z1+5-z0+1)); J.box(hb,(hx-1,hy,z1+5+2.2),(10,9,4.4))
    for k in range(6): J.box(hb,(hx+7.6,hy-5+k*0.9,z1+0.45+k*0.85),(1.2,0.9,0.9))
    J.link_bm(sc,'upper_house',hb,m_pl); rb=bmesh.new(); J.box(rb,(hx-1,hy,z1+9.55),(10.4,9.4,0.3)); J.box(rb,(hx,hy,z1+5.12),(14.3,12.3,0.25)); J.link_bm(sc,'upper_roof',rb,m_roof)
    wb=bmesh.new()
    for k in range(3):
        J.box(wb,(hx+4.03,hy-3+k*3,z1+7.6),(0.08,1.0,1.5)); J.box(wb,(hx-1-3+k*3,hy-4.53,z1+7.6),(1.0,0.08,1.5))
    J.box(wb,(hx+7.03,hy+2.5,z1+1.6),(0.08,1.4,2.4)); J.link_bm(sc,'fire_windows',wb,m_fire)
    J.point_light(sc,'upper_fire',(hx-1,hy,z1+7.8),float(A.get('fire_light',9000)),(1.0,0.55,0.22),size=3.0)
    # tongues as of fire resting over the house (stylised: twelve small flame lights and a faint fiery glow over the roof)
    for k in range(12):
        a=k/12*2*math.pi; J.point_light(sc,f'tongue{k}',(hx-1+3.2*math.cos(a),hy+2.8*math.sin(a),z1+10.6+0.3*math.sin(3*a)),float(A.get('tongue',600)),(1.0,0.5,0.15),size=0.25)
    fl=bmesh.new()
    from mathutils import Matrix as _M
    for k in range(12):
        a=k/12*2*math.pi; x,y,z=hx-1+3.2*math.cos(a),hy+2.8*math.sin(a),z1+10.0+0.3*math.sin(3*a)
        bmesh.ops.create_cone(fl,cap_ends=True,segments=10,radius1=0.22,radius2=0.0,depth=0.9,matrix=_M.Translation((x,y,z+0.45)))
        bmesh.ops.create_uvsphere(fl,u_segments=8,v_segments=6,radius=0.22,matrix=_M.Translation((x,y,z)))
    J.link_bm(sc,'tongues',fl,J.emissive_mat('tongue_fire',(1.0,0.48,0.12,1),float(A.get('tongue_emit',40.0))))
    S.volume_column('fire_glow',hx-1,hy,z1+9.7,9,6,0.12,color=(1.0,0.7,0.4,1),absorb=(0.1,0.1,0.1,1),shear=0.0,emit=((1.0,0.5,0.16,1),float(A.get('glow',6.0)),0.8),base=0.3,seed=41)
    # (the wind is not drawn as a volume: a rotated volume_column rendered as a hard dark slab — documented in README)
    # camera's foreground roof terrace with parapet
    cx,cy=CAM; zc=max(gz(cx+dx,cy+dy) for dx in (-6,6) for dy in (-6,6)); tb=bmesh.new(); J.box(tb,(cx,cy,zc-3),(12,12,12)); J.box(tb,(cx,cy+5.8,zc+3.5),(12,0.5,1.0))
    J.link_bm(sc,'terrace',tb,m_pl)
    # the multitude: simple robed figures in the square and the street, and on the temple platform
    pals=[(0.45,0.20,0.12,1),(0.62,0.55,0.42,1),(0.20,0.22,0.35,1),(0.70,0.66,0.58,1),(0.35,0.30,0.20,1),(0.50,0.38,0.22,1)]
    fig=[bmesh.new() for _ in pals]
    from mathutils import Matrix
    def person(x,y):
        b=fig[rng.integers(len(pals))]; z=gz(x,y); h=rng.uniform(1.55,1.8)
        bmesh.ops.create_cone(b,cap_ends=True,segments=8,radius1=0.32,radius2=0.18,depth=h*0.82,matrix=Matrix.Translation((x,y,z+h*0.41)))
        bmesh.ops.create_uvsphere(b,u_segments=6,v_segments=4,radius=0.13,matrix=Matrix.Translation((x,y,z+h*0.9)))
    for i in range(int(A.get('crowd',700))):
        if rng.random()<0.6: r=20*math.sqrt(rng.random()); a=rng.uniform(0,6.3); x,y=SQUARE[0]+r*math.cos(a),SQUARE[1]+r*math.sin(a)
        else: t=rng.uniform(-60,40); x=HOUSE[0]+t+rng.normal()*1.0; y=HOUSE[1]+t*0.35+rng.normal()*1.0
        if math.hypot(x-HOUSE[0],y-HOUSE[1])<8: continue
        person(x,y)
    for b,c in zip(fig,pals): J.link_bm(sc,'crowd',b,AS.principled('robe',c,0.9))
    J.finish(sc,A)
    return dict(gz=gz,A=A,anchors=dict(house=list(HOUSE)))
