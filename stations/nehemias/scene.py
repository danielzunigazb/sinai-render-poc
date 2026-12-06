"""Station 6 — Nehemías: the walls rebuilt (Neh 2:13-17; 3; 4:21 "from the rising of the morning till the stars appeared").
Family: Jerusalem through time, epoch 3 (c. 445 BC). Same DEM/frame and the same wall line as stations 4-5, now broken down:
long reaches of rubble, burned gates, and the sections already rebuilt in fresh-cut stone with timber scaffolding; a thinned city
(Neh 7:4 "the houses were not builded") and the modest second temple on the summit. Early-morning raking light along the east wall."""
import os, sys, math, numpy as np, bmesh, bpy
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
from core import scene as S
from kits import jerusalem as J, judean_limestone as K3
import assets as AS
sys.path.insert(0,os.path.join(ROOT,'stations')); from sion.scene import CITY, inside
from templo.scene import MOUNT, PLAT, in_mount
def build(sc,A):
    A={**A,'focus':(120.0,-250.0),'radius':650.0}
    def corridor(x,y):
        t=max(0.0,min(1.0,((x-240)*(-30)+(y+410)*72)/(30*30+72*72))); return math.hypot(x-(240-30*t),y-(-410+72*t))<9.0
    keep=lambda x,y: inside(x,y) or in_mount(x,y) or corridor(x,y)
    gz,nz,rng,M=J.landscape(sc,A,keepout=keep,trees=180,shrubs=7000,stones=2600,season=A.get('season','autumn'),grass_box=(200,300,-470,-300,9000))
    m_old=J.ashlar_mat('old_wall',(0.55,0.51,0.44,1),course=0.8,block=1.6,weather=0.95)
    m_new=J.ashlar_mat('new_wall',(0.78,0.73,0.62,1),course=0.8,block=1.6,weather=0.15)
    m_fine=J.ashlar_mat('temple2',(0.68,0.63,0.53,1),course=0.9,block=2.0,weather=0.5)
    m_dark=AS.principled('opening',(0.02,0.018,0.015,1),0.95); m_char=AS.principled('charred',(0.025,0.02,0.018,1),0.9)
    m_wood=AS.principled('scaffold',(0.30,0.22,0.14,1),0.85)
    mats=dict(wall=J.plaster_mat('house_stone',(0.54,0.49,0.41,1)),roof=J.plaster_mat('roof_clay',(0.48,0.40,0.32,1)),dark=m_dark)
    ruinm=dict(wall=J.plaster_mat('ruin_stone',(0.52,0.48,0.41,1)),roof=J.plaster_mat('ruin_top',(0.50,0.46,0.40,1)),dark=m_dark)
    # which reaches are rebuilt: smooth noise along the wall + the reaches nearest the camera alternate (Neh 3: each family its section)
    def rebuilt(x,y): return math.sin(x*0.045+1.3)*math.cos(y*0.031-0.4)+0.35*math.sin((x+y)*0.11)>0.35
    def h_old(x,y):
        if rebuilt(x,y): return 0.0
        return max(0.0,0.18+0.30*(0.5+0.5*math.sin(x*0.37+y*0.21))+0.12*math.sin(x*1.3-y*0.9))
    def h_new(x,y): return 1.0 if rebuilt(x,y) else 0.0
    bo=bmesh.new(); bn=bmesh.new(); bto=bmesh.new(); btn=bmesh.new()
    for poly in (CITY,MOUNT):
        J.wall(bo,gz,poly,8.0,3.0,crenel=False,ruin=h_old,bmt=bto); J.wall(bn,gz,poly,8.0,3.0,tower_every=38,tower=(7,7,5),ruin=h_new,bmt=btn)
    J.link_bm(sc,'wall_ruined',bo,m_old); J.link_bm(sc,'wall_rebuilt',bn,m_new); J.link_bm(sc,'towers_rebuilt',btn,m_new)
    # rubble slopes along the ruined reaches (outside face), scaffolding and stone piles at the edges of the rebuilt work
    blocks=[AS.new_obj(f'rb{i}',AS.make_boulder(1500+i,2),[m_old]) for i in range(5)]; cut=[AS.new_obj(f'cb{i}',AS.make_boulder(1600+i,1),[m_new]) for i in range(3)]
    c=bpy.data.collections.new('rubble'); sc.collection.children.link(c)
    def inst(me,x,y,z,s,rz,sx=1,sy=1,sz=1):
        ob=bpy.data.objects.new('r',me); ob.location=(x,y,z); ob.rotation_euler=(rng.normal()*0.3,rng.normal()*0.3,rz); ob.scale=(s*sx,s*sy,s*sz); c.objects.link(ob)
    sc_bm=bmesh.new()
    for poly in (CITY,MOUNT):
        for (x0,y0),(x1,y1) in zip(poly,poly[1:]):
            L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); nx,ny=math.sin(a),-math.cos(a)
            for i in range(int(L/1.2)):
                t=(i+0.5)/int(L/1.2); x=x0+(x1-x0)*t; y=y0+(y1-y0)*t; prev=rebuilt(x-(x1-x0)/L*3,y-(y1-y0)/L*3)
                if not rebuilt(x,y):
                    for k in range(3):
                        d=rng.uniform(-1.5,5.5+10*rng.random()**3)*(1 if rng.random()<0.8 else -1); xx,yy=x+nx*d,y+ny*d
                        s=rng.uniform(0.35,0.9); inst(blocks[rng.integers(5)],xx,yy,gz(xx,yy)-0.2*s,s,rng.uniform(0,6.3),1.3,1.0,0.7)
                elif prev!=rebuilt(x,y) or rng.random()<0.025:     # work front: scaffold + pile of fresh-cut blocks
                    g0=gz(x,y)
                    for k in range(4):
                        ox=(k%2-0.5)*3.0; oz=(k//2)
                        J.box(sc_bm,(x+math.cos(a)*ox+nx*2.2,y+math.sin(a)*ox+ny*2.2,g0+4.5),(0.18,0.18,9.0),a)
                    for lv in (3.0,6.0,8.6): J.box(sc_bm,(x+nx*2.2,y+ny*2.2,g0+lv),(3.4,0.14,0.14),a); J.box(sc_bm,(x+nx*2.6,y+ny*2.6,g0+lv+0.08),(3.4,1.0,0.06),a)
                    for k in range(8):
                        d=rng.uniform(3,7); xx,yy=x+nx*d+rng.normal()*1.5,y+ny*d+rng.normal()*1.5; inst(cut[k%3],xx,yy,gz(xx,yy)+0.2,rng.uniform(0.35,0.5),a,1.6,1.0,0.8)
    J.link_bm(sc,'scaffolding',sc_bm,m_wood)
    # burned gate (Neh 2:13 "the gates thereof were consumed with fire"): charred timbers in the gap of the east wall
    gx,gy=181,-265; g0=gz(gx,gy); ch=bmesh.new()
    for k in range(9): J.box(ch,(gx+rng.normal()*2,gy+rng.normal()*3,g0+0.3+rng.random()*0.4),(rng.uniform(2.5,4.5),0.35,0.3),rng.uniform(0,3.14))
    J.link_bm(sc,'burnt_gate',ch,m_char)
    # thinned city: intact houses + roofless ruins
    J.town(sc,gz,lambda r:(r.uniform(-60,190),r.uniform(-520,-110)),170,rng,mats,keep=lambda x,y: inside(x,y) and math.hypot(x-gx,y-gy)>15)
    J.town(sc,gz,lambda r:(r.uniform(-60,190),r.uniform(-520,-110)),220,rng,ruinm,keep=lambda x,y: inside(x,y) and math.hypot(x-gx,y-gy)>15,hmin=0.6,hmax=1.8)
    # the second temple (Ezra 3-6): smaller, plain, on the old platform
    px,py,pw,pd=PLAT; zs=[gz(px+dx,py+dy) for dx in np.linspace(-pw/2,pw/2,7) for dy in np.linspace(-pd/2,pd/2,7)]; zp=max(zs)+1.0
    tb=bmesh.new(); J.box(tb,(px,py,zp-14),(pw,pd,28)); hx=px-18; J.box(tb,(hx,py,zp+7),(30,10,14)); J.box(tb,(hx+17.5,py,zp+9),(5,12,18)); J.box(tb,(px+28,py,zp+2),(8,8,4))
    J.link_bm(sc,'temple2',tb,m_fine)
    if A.get('smoke',1)>0:
        S.volume_column('altar_smoke',px+28,py,zp+4,45,7,0.8,color=(0.56,0.55,0.54,1),absorb=(0.40,0.39,0.38,1),shear=1.0,emit=((1.0,0.45,0.12,1),50.0,0.05),base=0.02,seed=21)
        S.volume_column('kiln_smoke',235,-430,gz(235,-430)+0.5,30,5,0.6,color=(0.6,0.6,0.6,1),absorb=(0.35,0.35,0.36,1),shear=1.8,emit=((1.0,0.5,0.15,1),30.0,0.04),base=0.03,seed=23)
    J.finish(sc,A)
    return dict(gz=gz,A=A,anchors=dict(gate=[gx,gy]))
