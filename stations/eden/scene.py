"""Station 1 — Edén (Gen 2:8-10 "a garden eastward in Eden... every tree that is pleasant to the sight, and good for food...
and a river went out of Eden to water the garden"). Family: Creation (K1 garden kit). A broad green valley at sunrise: the river
winding through flowering meadows, lush fruit trees and groves, reeds and mist on the water, rounded hills and, at the head of the
valley, a high snowy dome (the source of the waters). Procedural, deterministic terrain (no DEM): rounded forms only."""
import os, sys, math, numpy as np, bmesh, bpy
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
from core import scene as S
from kits import garden as K1, judean_limestone as K3, jerusalem as J
import assets as AS
def build(sc,A):
    A=dict(A); rng=np.random.default_rng(int(A.get('seed',5)))
    (us,vs,H),(uf,vf,Hf)=K1.build_terrain(int(A.get('tseed',11)))
    near=S.heightfield_mesh(sc,'terrain_near',us,vs,H); far=S.heightfield_mesh(sc,'terrain_far',uf,vf,Hf,zoff=-3.0)
    m=K1.meadow_mat(); near.data.materials.append(m); far.data.materials.append(m)
    gz=S.ground_sampler(us,vs,H)
    wb=bmesh.new(); J.box(wb,(0,1200,-0.05),(28000,26000,0.1)); J.link_bm(sc,'water',wb,K1.water_mat())
    def dist_river(x,y): return abs(x-float(K1.river_x(y)))
    cam=lambda x,y: abs(x-(float(K1.river_x(-300))+14))<4 and -330<y<-180
    c=bpy.data.collections.new('garden'); sc.collection.children.link(c)
    def inst(me,x,y,z,s,rz,sx=1,sy=1,sz=1,tilt=0.0):
        ob=bpy.data.objects.new('i',me); ob.location=(x,y,z); ob.rotation_euler=(rng.normal()*tilt,rng.normal()*tilt,rz); ob.scale=(s*sx,s*sy,s*sz); c.objects.link(ob)
    m_bark=AS.principled('bark',(0.10,0.08,0.06,1),0.9)
    crowns=[K3.crown_mat('crown_a',(0.04,0.10,0.02,1),(0.14,0.24,0.05,1)),K3.crown_mat('crown_b',(0.06,0.12,0.03,1),(0.20,0.28,0.07,1))]
    leaves=[AS.leaf_mat('leaf_a',[(0.05,0.12,0.02,1),(0.16,0.26,0.05,1)],0.4),AS.leaf_mat('leaf_b',[(0.08,0.14,0.03,1),(0.22,0.30,0.08,1)],0.4)]
    fruit=AS.principled('fruit',(0.55,0.08,0.03,1),0.5); blossom=AS.leaf_mat('blossom',[(0.85,0.70,0.72,1),(0.95,0.90,0.88,1)],0.5)
    # trees: broad fruit trees (olive form with lush crowns, scaled up), umbrella trees (acacia form, lush leaves)
    trees=[]
    for i in range(4):
        w,l,cr=K3.make_olive(3000+i,rng.uniform(5.5,7.5)); trees.append([AS.new_obj(f'tw{i}',w,[m_bark]),AS.new_obj(f'tl{i}',l,[leaves[i%2]]),AS.new_obj(f'tc{i}',cr,[crowns[i%2]])])
    for i in range(2):
        w,l=AS.make_acacia(3100+i,rng.uniform(8,11)); trees.append([AS.new_obj(f'aw{i}',w,[m_bark]),AS.new_obj(f'al{i}',l,[leaves[i]])])
    fb=bmesh.new()
    for _ in range(140):
        a=rng.uniform(0,6.3); r=rng.uniform(1.0,2.6); bmesh.ops.create_uvsphere(fb,u_segments=6,v_segments=4,radius=0.09,matrix=__import__('mathutils').Matrix.Translation((r*math.cos(a),r*math.sin(a),rng.uniform(3.0,5.0))))
    fruit_me=AS.new_obj('fruits',fb,[fruit])
    for i in range(int(A.get('trees',700))):
        x=rng.uniform(-650,650); y=rng.uniform(-260,1100); d=dist_river(x,y)
        if d<12 or cam(x,y) or (y<-150 and abs(x-float(K1.river_x(-300))-14)<10): continue
        if rng.random()>0.55+0.45*math.exp(-d/220): continue
        k=rng.integers(len(trees)); s=rng.uniform(0.9,1.4); rz=rng.uniform(0,6.3); z=gz(x,y)-0.2
        for me in trees[k]: inst(me,x,y,z,s,rz)
        if k<4 and rng.random()<0.5: inst(fruit_me,x,y,z,s,rz)
    for i in range(int(A.get('trees_mid',600))):
        x=rng.uniform(-260,260); y=rng.uniform(-150,350); d=dist_river(x,y)
        if d<14: continue
        k=rng.integers(len(trees)); s_=rng.uniform(0.9,1.4); rz=rng.uniform(0,6.3); z=gz(x,y)-0.2
        for me in trees[k]: inst(me,x,y,z,s_,rz)
        if k<4 and rng.random()<0.5: inst(fruit_me,x,y,z,s_,rz)
    # shrubs and blossoming bushes, reeds along the banks, meadow grass and flowers near the camera
    bushes=[]
    for i in range(3):
        w,l=AS.make_bush(3200+i,1.6); bushes.append([AS.new_obj(f'bw{i}',w,[m_bark]),AS.new_obj(f'bl{i}',l,[leaves[i%2] if i<2 else blossom])])
    for i in range(3000):
        x=rng.uniform(-400,400); y=rng.uniform(-420,700); d=dist_river(x,y)
        if d<9 or cam(x,y): continue
        if rng.random()>math.exp(-d/120): continue
        for me in bushes[i%3]: inst(me,x,y,gz(x,y)-0.05,rng.uniform(0.7,1.6),rng.uniform(0,6.3))
    m_reed=AS.leaf_mat('reed',[(0.12,0.18,0.04,1),(0.30,0.32,0.10,1)],0.4); reeds=[AS.new_obj(f'rd{i}',AS.make_grass(3300+i,1.8,30),[m_reed]) for i in range(3)]
    for i in range(int(A.get('reeds',9000))):
        y=rng.uniform(-420,500); side=1 if rng.random()<0.5 else -1; x=float(K1.river_x(y))+side*rng.uniform(6.5,10.5)
        if side>0 and -340<y<-120: continue
        if math.sin(y*0.09)+0.6*math.sin(y*0.23+side)<-0.3: continue
        inst(reeds[i%3],x,y,gz(x,y)-0.1,rng.uniform(0.6,1.1),rng.uniform(0,6.3))
    meadow_materials = [
        AS.leaf_mat('meadow_grass', [(0.075, 0.15, 0.025, 1), (0.19, 0.28, 0.055, 1)], 0.38),
        AS.leaf_mat('meadow_grass_warm', [(0.11, 0.17, 0.035, 1), (0.25, 0.29, 0.085, 1)], 0.44),
    ]
    # Keep most of the meadow low and wide. Taller blades cluster in sheltered patches.
    grass = [
        [AS.new_obj(f'g{group}_{i}', AS.make_grass(3400 + group * 4 + i, height, blades),
                    [meadow_materials[i % 2]]) for i in range(4)]
        for group, (height, blades) in enumerate([(0.13, 48), (0.22, 68), (0.31, 80)])
    ]
    flw=[AS.leaf_mat('flower_y',[(0.85,0.65,0.08,1),(0.95,0.80,0.20,1)],0.5),AS.leaf_mat('flower_w',[(0.85,0.85,0.80,1),(0.95,0.95,0.92,1)],0.5),AS.leaf_mat('flower_r',[(0.55,0.05,0.04,1),(0.75,0.12,0.08,1)],0.5)]
    flowers=[AS.new_obj(f'f{i}',AS.make_grass(3500+i,0.3,14),[flw[i]]) for i in range(3)]
    cx=float(K1.river_x(-300))+14
    for i in range(int(A.get('grass',30000))):
        x=cx+rng.uniform(-30,35); y=rng.uniform(-312,-170)
        if dist_river(x,y)<8: continue
        # Overlap waves of different scales to create irregular patches with gradual edges.
        patch = (0.5 + 0.23 * math.sin(0.36*x + 0.19*y)
                 + 0.17 * math.sin(0.22*x - 0.51*y)
                 + 0.10 * math.sin(0.79*x + 0.41*y))
        z = gz(x, y) - 0.015
        if rng.random() < 0.015 + 0.10 * patch**2:
            inst(flowers[i % len(flowers)], x, y, z, rng.uniform(0.6, 1), rng.uniform(0, 2*math.pi))
            continue
        group = min(len(grass) - 1, int((patch + rng.random()) * 1.45))
        width = rng.uniform(1.35, 2.2)
        inst(grass[group][rng.integers(4)], x, y, z, rng.uniform(0.65, 1.3),
             rng.uniform(0, 2*math.pi), width, width, rng.uniform(0.65, 1.05), tilt=0.18)
    # morning mist lying on the river
    if A.get('smoke',1)>0:
        S.volume_column('river_mist',float(K1.river_x(100)),100,0.0,7,420,float(A.get('mist',0.025)),color=(0.92,0.92,0.93,1),absorb=(0.05,0.05,0.05,1),shear=0.0,base=0.6,seed=51)
    S.world(sc,A); S.aerial_perspective(A)
    return dict(gz=gz,A=A)
