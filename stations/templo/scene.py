"""Station 5 — El Templo de Salomón (1 Kgs 6-8; 2 Chr 5:13-14 "the house was filled with a cloud"). Family: Jerusalem through time,
epoch 2 (c. 960 BC). Same DEM/frame as Moriah: the house stands on the summit where Abraham built the altar (2 Chr 3:1).
Seen from the Mount of Olives at morning: the platform and courts, the house facing east with its porch and the bronze pillars,
the bronze altar smoking, the cloud of glory rising from the house; the City of David (station 4) continues south, walls extended."""
import os, sys, math, numpy as np, bmesh, bpy
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
from core import scene as S
from kits import jerusalem as J, judean_limestone as K3
import assets as AS
sys.path.insert(0,os.path.join(ROOT,'stations')); from sion.scene import CITY, inside
MOUNT=[(90,-110),(100,-40),(85,95),(-55,100),(-80,20),(-40,-120)]          # Solomon's northern extension around the temple mount
PLAT=(5.0,5.0,120.0,84.0)                                                    # platform centre x,y and size
def in_mount(x,y): return inside(x,y,MOUNT+[MOUNT[0]])
def gold_mat(name='gold'):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(0.83,0.60,0.26,1); b.inputs['Metallic'].default_value=1.0; b.inputs['Roughness'].default_value=0.32; return m
def bronze_mat(name='bronze'):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(0.45,0.28,0.14,1); b.inputs['Metallic'].default_value=1.0; b.inputs['Roughness'].default_value=0.45; return m
def build(sc,A):
    A={**A,'focus':(150.0,-60.0),'radius':700.0}
    cam=lambda x,y: 470<x<700 and -120<y<40
    keep=lambda x,y: inside(x,y) or in_mount(x,y) or (cam(x,y) and abs(y+40)<14)
    gz,nz,rng,M=J.landscape(sc,A,keepout=keep,trees=320,shrubs=6000,stones=1800,season=A.get('season','autumn'),grass_box=(500,640,-75,-5,7000))
    m_wall=J.ashlar_mat('city_wall',(0.62,0.57,0.48,1),course=0.8,block=1.6,weather=0.7)
    m_fine=J.ashlar_mat('temple_ashlar',(0.80,0.75,0.64,1),course=0.9,block=2.4,weather=0.25)
    m_pave=J.ashlar_mat('court_pave',(0.55,0.51,0.44,1),course=1.2,block=1.2,weather=0.4,mortar=True)
    m_gold=gold_mat(); m_brz=bronze_mat(); m_dark=AS.principled('opening',(0.02,0.018,0.015,1),0.95)
    mats=dict(wall=J.plaster_mat('house_stone',(0.66,0.60,0.50,1)),roof=J.plaster_mat('roof_clay',(0.50,0.42,0.33,1)),dark=m_dark)
    # ---- city (station 4, grown denser) + walls around the city and the temple mount
    J.town(sc,gz,lambda r:(r.uniform(-60,190),r.uniform(-520,-110)),460,rng,mats,keep=lambda x,y: inside(x,y) and not (math.hypot(x-20,y+165)<38))
    bm=bmesh.new(); bmt=bmesh.new()
    J.wall(bm,gz,CITY,8.0,3.0,tower_every=38,tower=(7,7,5),bmt=bmt); J.wall(bm,gz,MOUNT,6.0,3.0,tower_every=45,tower=(7,7,4),bmt=bmt)
    J.link_bm(sc,'city_wall',bm,m_wall); J.link_bm(sc,'towers',bmt,m_wall)
    # ---- platform: retaining walls down to the rock, paved top
    px,py,pw,pd=PLAT; zs=[gz(px+dx,py+dy) for dx in np.linspace(-pw/2,pw/2,7) for dy in np.linspace(-pd/2,pd/2,7)]; zp=max(zs)+1.0
    pb=bmesh.new(); J.box(pb,(px,py,zp-14),(pw,pd,28)); J.link_bm(sc,'platform',pb,m_fine)
    pv=bmesh.new(); J.box(pv,(px,py,zp+0.05),(pw-0.4,pd-0.4,0.1)); J.link_bm(sc,'pavement',pv,m_pave)
    cw=bmesh.new()                                                              # inner court wall (three courses of stone and a course of cedar)
    for (cx,cy,sx,sy) in ((px,py+pd/2-14,pw-20,1.2),(px,py-pd/2+14,pw-20,1.2),(px-pw/2+10,py,1.2,pd-28)):
        J.box(cw,(cx,cy,zp+1.6),(sx,sy,3.2))
    J.box(cw,(px+pw/2-10,py+17,zp+1.6),(1.2,pd/2-24,3.2)); J.box(cw,(px+pw/2-10,py-17,zp+1.6),(1.2,pd/2-24,3.2))   # east gate gap
    J.box(cw,(px+pw/2-10,py+5.5,zp+4.5),(2.5,2.5,9)); J.box(cw,(px+pw/2-10,py-5.5,zp+4.5),(2.5,2.5,9))            # gate piers
    J.link_bm(sc,'court_wall',cw,m_fine)
    # ---- the house (1 Kgs 6): 60x20 cubits (~30x10 m), 30 cubits high, side chambers 3 storeys, porch 10 cubits deep on the east
    hx,hy=px-18,py; c=0.5
    hb=bmesh.new(); J.box(hb,(hx,hy,zp+15*c*2/2),(60*c,20*c,30*c)); J.box(hb,(hx-1,hy,zp+9*c),(62*c,32*c,18*c))     # house + side chambers
    J.box(hb,(hx+30*c/1+5*c+0.0,hy,zp+20*c),(10*c,20*c,40*c))                                                      # porch (tower-like, 20 m)
    J.box(hb,(hx,hy,zp-0.6),(70*c,42*c,1.2))                                                                         # podium
    for k in range(7):
        xx=hx-27*c+k*9*c
        for sy in (-1,1): J.box(hb,(xx,hy+sy*16*c,zp+9*c),(1.0,0.6,18*c))                     # pilasters on the side chambers
    J.link_bm(sc,'house',hb,m_fine)
    wd=bmesh.new()
    for k in range(6):
        xx=hx-22.5*c+k*9*c
        for sy in (-1,1): J.box(wd,(xx,hy+sy*(10*c+0.03),zp+25*c),(0.7,0.1,2.6))                  # clerestory windows above the side chambers
        for sy in (-1,1):
            for lv in range(3): J.box(wd,(xx,hy+sy*(16*c+0.03),zp+1.6+lv*3.0),(0.6,0.1,1.0))
    J.link_bm(sc,'house_windows',wd,m_dark)
    gt=bmesh.new(); J.box(gt,(hx+30*c/1+5*c,hy,zp+40*c+0.25),(10*c+0.3,20*c+0.3,0.5)); J.box(gt,(hx,hy,zp+30*c+0.25),(60*c+0.3,20*c+0.3,0.5))
    J.link_bm(sc,'gilded_cornice',gt,m_gold)
    dr=bmesh.new(); J.box(dr,(hx+30*c/1+10*c+0.02,hy,zp+5.5),(0.08,4.0,11.0)); door=J.link_bm(sc,'porch_door',dr,J.emissive_mat('glory_door',(1.0,0.82,0.52,1),18.0))
    # Jachin and Boaz (1 Kgs 7:15-22): bronze pillars 18 cubits + capitals 5 cubits, before the porch
    pl=bmesh.new(); ex=hx+30*c+10*c+3.0
    for s in (-1,1):
        bmesh.ops.create_cone(pl,cap_ends=True,segments=24,radius1=0.95,radius2=0.95,depth=9.0,matrix=__import__('mathutils').Matrix.Translation((ex,hy+s*3.6,zp+4.5)))
        bmesh.ops.create_uvsphere(pl,u_segments=16,v_segments=8,radius=1.35,matrix=__import__('mathutils').Matrix.Translation((ex,hy+s*3.6,zp+10.1)))
    J.link_bm(sc,'pillars',pl,m_brz)
    # bronze altar (2 Chr 4:1: 20x20x10 cubits) with its smoke; the sea of bronze on twelve oxen (simplified bowl)
    ab=bmesh.new(); ax,ay=px+30,py; J.box(ab,(ax,ay,zp+2.5),(10,10,5)); J.box(ab,(ax-6.5,ay,zp+0.9),(3,4,1.8)); J.link_bm(sc,'bronze_altar',ab,m_brz)
    sb=bmesh.new(); bmesh.ops.create_cone(sb,cap_ends=True,segments=32,radius1=2.2,radius2=2.6,depth=2.5,matrix=__import__('mathutils').Matrix.Translation((px+16,py-14,zp+2.6)))
    J.box(sb,(px+16,py-14,zp+0.7),(3.0,3.0,1.4)); J.link_bm(sc,'sea',sb,m_brz)
    if A.get('smoke',1)>0:
        S.volume_column('altar_smoke',ax,ay,zp+5.0,55,9,0.9,color=(0.56,0.55,0.54,1),absorb=(0.40,0.39,0.38,1),shear=1.4,emit=((1.0,0.45,0.12,1),70.0,0.05),base=0.02,seed=11)
        # the cloud of glory: a luminous cloud welling out of the house and over the roof (2 Chr 5:14, 7:1-3)
        S.volume_column('glory_cloud',hx+4,hy,zp+6,40,34,float(A.get('glory',0.55)),color=(0.95,0.92,0.86,1),absorb=(0.18,0.17,0.16,1),shear=0.4,
                        emit=((1.0,0.86,0.58,1),float(A.get('glory_emit',2.2)),0.6),base=0.25,seed=17)
    J.point_light(sc,'glory_light',(hx,hy,zp+28),float(A.get('glory_light',1.2e5)),(1.0,0.86,0.62),size=8.0)
    # ---- palace complex between the temple mount and the city (1 Kgs 7): house of the forest of Lebanon, hall of pillars, the king's house
    pa=bmesh.new(); pw_=bmesh.new()
    for (x,y,w,d,h) in ((30,-62,50,25,12),(-10,-70,25,15,9),(60,-88,30,20,10),(5,-95,35,18,8)):
        zs=[gz(x+dx,y+dy) for dx in (-w/2,w/2) for dy in (-d/2,d/2)]; z0,z1=min(zs),max(zs); J.box(pa,(x,y,(z0-2+z1+h)/2),(w,d,z1+h-z0+2))
        J.box(pa,(x,y,z1+h+0.5),(w+0.4,d+0.4,0.3)); 
        for k in range(int(w/3.2)):
            xx=x-w/2+1.6+k*3.2
            for lv in range(max(1,int(h/4))): J.box(pw_,(xx,y+d/2+0.03,z1+2.2+lv*3.6),(1.0,0.1,1.7)); J.box(pw_,(xx,y-d/2-0.03,z1+2.2+lv*3.6),(1.0,0.1,1.7))
        for k in range(int(d/3.2)):
            yy=y-d/2+1.6+k*3.2
            for lv in range(max(1,int(h/4))): J.box(pw_,(x+w/2+0.03,yy,z1+2.2+lv*3.6),(0.1,1.0,1.7))
    J.link_bm(sc,'palace_windows',pw_,m_dark)
    J.link_bm(sc,'palace',pa,m_fine)
    # ---- olive grove on the near slope of the Mount of Olives
    rng2=np.random.default_rng(13); m_bark=AS.principled('ob2',(0.13,0.11,0.09,1),0.9); m_cr=K3.crown_mat('oc2'); m_lf=AS.leaf_mat('ol2',[(0.16,0.18,0.12,1),(0.30,0.32,0.22,1)],0.25)
    ol=[]
    for i in range(3):
        w,l,cr=K3.make_olive(2100+i,rng2.uniform(4.5,6.0)); ol.append([AS.new_obj(f'gw{i}',w,[m_bark]),AS.new_obj(f'gl{i}',l,[m_lf]),AS.new_obj(f'gc{i}',cr,[m_cr])])
    for i in range(170):
        x=rng2.uniform(440,690); y=rng2.uniform(-150,80)
        if abs(y-(-40+(x-600)*0.0))<16 and x>500: continue
        s=rng2.uniform(0.9,1.3); rz=rng2.uniform(0,6.3)
        for me in ol[i%3]:
            ob=bpy.data.objects.new('g',me); ob.location=(x,y,gz(x,y)-0.15); ob.rotation_euler=(0,0,rz); ob.scale=(s,s,s); sc.collection.objects.link(ob)
    J.finish(sc,A)
    return dict(gz=gz,A=A,anchors=dict(house=[hx,hy,zp],altar=[ax,ay]))
