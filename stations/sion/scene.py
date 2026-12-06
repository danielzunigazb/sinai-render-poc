"""Station 4 — Sion, la ciudad de David (2 Sam 5-6; Ps 122). Family: Jerusalem through time, epoch 1 (c. 1000 BC).
The walled city on the eastern slope south of the hilltop, terraced stone houses, David's citadel at the top, the tent pitched for
the Ark (2 Sam 6:17) with the smoke of offerings; seen from across the Kidron at late-afternoon light. Same DEM/frame as Moriah."""
import os, sys, math, numpy as np, bmesh
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
from core import scene as S
from kits import jerusalem as J, judean_limestone as K3
import assets as AS
CITY=[(-40,-120),(90,-110),(170,-200),(190,-330),(130,-470),(40,-520),(-30,-430),(-60,-260),(-40,-120)]
def inside(x,y,poly=CITY):
    c=False
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]):
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
    return c
def build(sc,A):
    A={**A,'focus':(150.0,-280.0),'radius':650.0}
    cam_keep=lambda x,y: math.hypot(x-430,y-330*-1)<40
    gz,nz,rng,M=J.landscape(sc,A,keepout=lambda x,y: inside(x,y) or cam_keep(x,y) or math.hypot(x-430,y+330)<30,trees=300,shrubs=6000,stones=1800,
                          grass_box=(380,470,-380,-280,9000))
    mats=dict(wall=J.plaster_mat('house_stone',(0.66,0.60,0.50,1)),roof=J.plaster_mat('roof_clay',(0.50,0.42,0.33,1)),dark=AS.principled('opening',(0.02,0.018,0.015,1),0.95))
    m_ash=J.ashlar_mat('city_wall',(0.62,0.57,0.48,1),course=0.8,block=1.6,weather=0.7)
    J.town(sc,gz,lambda r:(r.uniform(-60,190),r.uniform(-520,-110)),420,rng,mats,keep=lambda x,y: inside(x,y) and not (math.hypot(x-20,y+165)<38))
    bm=bmesh.new(); bmt=bmesh.new(); J.wall(bm,gz,CITY,8.0,3.0,tower_every=38,tower=(7,7,5),bmt=bmt); J.link_bm(sc,'city_wall',bm,m_ash); J.link_bm(sc,'towers',bmt,m_ash)
    cb=bmesh.new(); z0=gz(20,-165)                  # David's citadel (large stone structure at the top of the city)
    J.box(cb,(20,-165,z0+4),(30,22,14),0.1); J.box(cb,(8,-160,z0+12),(10,10,6),0.1); J.link_bm(sc,'citadel',cb,m_ash)
    tx,ty=55,-190; zt=gz(tx,ty)                      # the tent for the Ark: coloured curtains on a frame, open court around it
    tb=bmesh.new(); J.box(tb,(tx,ty,zt+2.2),(9,5,4.4),0.3); m_tent=K3.wool_mat() if False else AS.principled('tent_curtain',(0.28,0.07,0.06,1),0.85)
    J.link_bm(sc,'ark_tent',tb,m_tent)
    S.volume_column('offering_smoke',tx+12,ty+3,zt+0.5,40,7,0.8,color=(0.55,0.54,0.53,1),absorb=(0.42,0.41,0.40,1),shear=1.2,emit=((1.0,0.45,0.12,1),60.0,0.05),base=0.02,seed=7)
    # olive grove on the near (east) slope around the camera path + garrigue
    rng2=np.random.default_rng(9); m_bark=AS.principled('ob2',(0.13,0.11,0.09,1),0.9); m_cr=K3.crown_mat('oc2'); m_lf=AS.leaf_mat('ol2',[(0.16,0.18,0.12,1),(0.30,0.32,0.22,1)],0.25)
    ol=[]
    for i in range(3):
        w,l,cr=K3.make_olive(2000+i,rng2.uniform(4.5,6.0)); ol.append([AS.new_obj(f'gw{i}',w,[m_bark]),AS.new_obj(f'gl{i}',l,[m_lf]),AS.new_obj(f'gc{i}',cr,[m_cr])])
    import bpy
    for i in range(140):
        x=rng2.uniform(250,470); y=rng2.uniform(-420,-150)
        if math.hypot(x-418,y+290)<22 or abs(y-(-330+(x-430)*-0.0))<0 : continue
        if 395<x<440 and -345<y<-235: continue
        s=rng2.uniform(0.9,1.3); rz=rng2.uniform(0,6.3)
        for me in ol[i%3]:
            ob=bpy.data.objects.new('g',me); ob.location=(x,y,gz(x,y)-0.15); ob.rotation_euler=(0,0,rz); ob.scale=(s,s,s); sc.collection.objects.link(ob)
    J.finish(sc,A)
    return dict(gz=gz,A=A)
