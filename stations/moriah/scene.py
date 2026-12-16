"""Environment: MORIAH (station 2, chapter 'Promesa y desierto', production kit K3 Judean limestone — the same hill as the Temple).
Gen 22: the third day, the place seen afar off, an altar of unhewn stones, the wood, the fire, the ram caught in a thicket by his horns.
Scene frame: origin = hilltop of Mount Moriah (31.7780 N, 35.2354 E, real DEM), +Y = compass north, +Z up, metres.
Epoch 0 (Abraham): urban DSM roughness and the Herodian platform are smoothed away -> natural limestone hilltop with benches."""
import bpy, math, os, sys, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
TER=os.path.join(ROOT,'data','jerusalem')
from core import scene as S
from kits import judean_limestone as K3
import assets as AS

DEFAULTS=dict(sun_el=10.0,sun_rot=-82.0,exp=-3.3,haze=0.6,quality=1.0,aerosol=1.8)
ALTAR=(0.0,0.0); THICKET=(5.2,4.0)
PATH0=(-16.0,-118.0); PATH1=(-2.0,-10.0)
def corridor(x,y,w=9.0):     # keep the camera path clear (straight approach PATH0 -> PATH1)
    t=np.clip((y-PATH0[1])/(PATH1[1]-PATH0[1]),0,1); cx=PATH0[0]+(PATH1[0]-PATH0[0])*t; return abs(x-cx)<w and y<PATH1[1]+2 and y>PATH0[1]-30
def build(sc,A=None):
    A={**DEFAULTS,**(A or {})}; q=A['quality']; rng=np.random.default_rng(22)
    us,vs,H=S.load_npz(os.path.join(TER,'terrain_near.npz')); near=S.heightfield_mesh(sc,'terrain_near',us,vs,H)
    uf,vf,Hf=S.load_npz(os.path.join(TER,'terrain_far.npz')); far=S.heightfield_mesh(sc,'terrain_far',uf,vf,Hf,zoff=-4.0)
    gz=S.ground_sampler(us,vs,H)
    terrain_material = K3.terrain_material()
    near_grass_cover = A.get('near_grass_cover')
    near.data.materials.append(terrain_material if near_grass_cover is None else K3.terrain_material(grass=float(near_grass_cover)))
    far.data.materials.append(terrain_material)
    def nz(x,y,d=2.0):
        dx=(gz(x+d,y)-gz(x-d,y))/(2*d); dy=(gz(x,y+d)-gz(x,y-d))/(2*d); return 1/math.sqrt(1+dx*dx+dy*dy)
    def coll(n): c=bpy.data.collections.new(n); sc.collection.children.link(c); return c
    def inst(me,c,x,y,z,s,rz,sx=1,sy=1,sz=1,tilt=0.0): ob=bpy.data.objects.new('i',me); ob.location=(x,y,z); ob.rotation_euler=(rng.normal()*tilt,rng.normal()*tilt,rz); ob.scale=(s*sx,s*sy,s*sz); c.objects.link(ob)
    m_lime=K3.limestone_mat(); m_bark=AS.principled('olive_bark',(0.13,0.11,0.09,1),0.9)
    m_crown=K3.crown_mat(); m_oleaf=AS.leaf_mat('olive_leaf',[(0.16,0.18,0.12,1),(0.30,0.32,0.22,1)],0.25)
    m_cush=AS.leaf_mat('garrigue',[(0.09,0.11,0.05,1),(0.19,0.19,0.08,1)],0.15)
    m_grass=AS.leaf_mat('spring_grass',[(0.16,0.20,0.06,1),(0.40,0.36,0.14,1)],0.35)
    m_wood=AS.principled('firewood',(0.20,0.14,0.09,1),0.85); m_wool=K3.wool_mat(); m_face=AS.principled('ram_face',(0.05,0.04,0.035,1),0.7); m_horn=AS.principled('horn',(0.30,0.25,0.18,1),0.5)
    # ---- stones: outcrop blocks + field stones (limestone, reuse sinai_v1 boulder generator)
    cs=coll('stones'); blocks=[AS.new_obj(f'lb{i}',AS.make_boulder(900+i,3),[m_lime]) for i in range(6)]
    for i in range(int(1600*q)):
        r=60+rng.random()**0.7*520; a=rng.uniform(0,2*math.pi); x,y=r*math.cos(a),r*math.sin(a)
        if corridor(x,y): continue
        s=rng.uniform(0.3,1.6)*(1.6 if nz(x,y)<0.85 else 1.0); inst(blocks[i%6],cs,x,y,gz(x,y)-0.35*s,s,rng.uniform(0,6.3),1.2,1.0,0.55,0.15)
    for i in range(int(2600*q)):
        x=rng.uniform(-60,60); y=rng.uniform(-175,30)
        if corridor(x,y) and rng.random()<0.7: continue
        s=rng.uniform(0.06,0.35); inst(blocks[i%6],cs,x,y,gz(x,y)-0.3*s,s,rng.uniform(0,6.3),1.2,1.0,0.6,0.2)
    # ---- olive trees (scattered, some groves), garrigue, grass
    co=coll('olives'); ol=[]
    for i in range(4):
        w,l,cr=K3.make_olive(1000+i,rng.uniform(4.0,6.0)); ol.append((AS.new_obj(f'ow{i}',w,[m_bark]),AS.new_obj(f'ol{i}',l,[m_oleaf]),AS.new_obj(f'oc{i}',cr,[m_crown])))
    trees=[(-30,-62,1.0),(14,-92,0.9),(-24,-24,1.1),(17,-38,1.2),(-8,30,1.0),(24,17,0.9),(-40,-100,1.2),(9,-58,0.8)]
    for i in range(int(220*q)):
        r=45+rng.random()**0.8*650; a=rng.uniform(0,2*math.pi); x,y=r*math.cos(a),r*math.sin(a)
        if corridor(x,y) or nz(x,y)<0.8: continue
        trees.append((x,y,rng.uniform(0.8,1.3)))
    for (x,y,s) in trees:
        rz=rng.uniform(0,6.3); z=gz(x,y)-0.15
        for me in ol[rng.integers(4)]: inst(me,co,x,y,z,s,rz)
    cg=coll('garrigue'); cush=[AS.new_obj(f'cu{i}',K3.make_cushion(1100+i),[m_cush]) for i in range(4)]
    grass=[AS.new_obj(f'gr{i}',AS.make_grass(1200+i,0.45,60),[m_grass]) for i in range(4)]
    for i in range(int(6000*q)):
        r=4+rng.random()**1.6*380; a=rng.uniform(0,2*math.pi); x,y=r*math.cos(a),r*math.sin(a)-30
        if corridor(x,y,2.5) or math.hypot(x-ALTAR[0],y-ALTAR[1])<4: continue
        inst(cush[i%4],cg,x,y,gz(x,y)-0.08,rng.uniform(0.5,1.4),rng.uniform(0,6.3),1,1,0.75)
    grass=[AS.new_obj(f'gs{i}',AS.make_grass(1250+i,0.22,40),[m_grass]) for i in range(4)]
    for i in range(int(30000*q)):
        x=rng.uniform(-38,38); y=rng.uniform(-135,15)
        if math.hypot(x-ALTAR[0],y-ALTAR[1])<3: continue
        inst(grass[i%4],cg,x,y,gz(x,y)-0.02,rng.uniform(0.6,1.5),rng.uniform(0,6.3))
    # ---- the altar of unhewn stones, the wood, the fire
    ca=coll('altar'); m_alt=K3.limestone_mat('altar_stone',(0.44,0.41,0.36,1)); stones=[AS.new_obj(f'as{i}',AS.make_boulder(1300+i,1),[m_alt]) for i in range(5)]; za=gz(*ALTAR)
    for k,(x,y,z,s,rz) in enumerate(K3.make_altar(7)): inst(stones[k%5],ca,ALTAR[0]+x,ALTAR[1]+y,za+z,s,rz,1.25,1.0,0.75,0.1)
    import bmesh
    for k in range(9):
        bm=bmesh.new(); L=rng.uniform(1.4,1.9); bmesh.ops.create_cone(bm,cap_ends=True,segments=7,radius1=0.07,radius2=0.06,depth=L)
        me=AS.new_obj(f'log{k}',bm,[m_wood]); ob=bpy.data.objects.new('log',me); ob.location=(ALTAR[0]+rng.normal()*0.15,ALTAR[1]+rng.normal()*0.12,za+0.98+(k//3)*0.12)
        ob.rotation_euler=(math.pi/2,0,(0.15 if k%2 else math.pi/2-0.15)+rng.normal()*0.2); ca.objects.link(ob)
    if A.get("smoke",1)>0:
      sm=S.volume_column("altar_smoke",ALTAR[0],ALTAR[1],za+1.15,50,13.0,1.0,base=0.012,color=(0.55,0.55,0.56,1),absorb=(0.42,0.42,0.43,1),shear=1.6,emit=((1.0,0.45,0.12,1),90.0,0.06),seed=5)
      sm.rotation_euler=(0,0,math.radians(-90))      # wind carries the smoke toward the approaching camera (-Y)
    fl=bpy.data.lights.new('fire','POINT'); fl.energy=2500; fl.color=(1.0,0.55,0.22); fl.shadow_soft_size=0.6
    fo=bpy.data.objects.new('fire',fl); fo.location=(ALTAR[0],ALTAR[1],za+1.7); sc.collection.objects.link(fo)
    # ---- the ram caught in a thicket by his horns
    tw,tl=K3.make_thicket(1400); mtw=AS.new_obj('thw',tw,[m_bark]); mtl=AS.new_obj('thl',tl,[m_cush]); zt=gz(*THICKET)
    for me in (mtw,mtl): inst(me,ca,THICKET[0],THICKET[1],zt-0.05,1.0,0.3)
    b,h_,lg,hn=K3.make_ram(); rz=math.radians(200)
    for bm,mt in ((b,m_wool),(h_,m_face),(lg,m_face),(hn,m_horn)):
        me=AS.new_obj('ram',bm,[mt]); ob=bpy.data.objects.new('ram',me); ob.location=(THICKET[0]+0.6,THICKET[1]-0.9,zt); ob.rotation_euler=(0,0,rz); ca.objects.link(ob)
    S.world(sc,A); S.aerial_perspective(A)
    return dict(gz=gz,A=A,anchors=dict(altar=list(ALTAR),thicket=list(THICKET)))
