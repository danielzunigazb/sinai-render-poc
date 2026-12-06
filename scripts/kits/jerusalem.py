"""Family 'Jerusalem through time' (stations 4-8) — shared landscape + procedural architecture kit on the K3 limestone terrain.
Same DEM / scene frame as Moriah: origin = Temple Mount hilltop (31.7780 N, 35.2354 E), +X east, +Y north, +Z up, metres.
Real topography used for placement: City of David / Ophel spur runs SOUTH of the origin (y -150..-600, x 0..+80), Kidron valley EAST
(x ~ +250..+350, ~60 m lower), Mount of Olives further east (x ~ +700..+900, ~50 m higher), Western hill (upper city) WEST (x ~ -300..-600).
Building blocks (all seeded, deterministic): ashlar walls with towers/battlements, terraced houses, gates, Solomon's temple
(1 Kings 6-7: house 60x20x30 cubits, porch 20x10, Jachin & Boaz, bronze altar 20x20x10, bronze sea), crosses, rock-cut tomb with rolling stone."""
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix
from core import scene as S
from core.scene import G
from kits import judean_limestone as K3
import assets as AS
CUBIT=0.4572
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
TER=os.path.join(ROOT,'data','jerusalem')

# ------------------------------------------------------------------ materials
def ashlar_mat(name='ashlar',tint=(0.66,0.61,0.52,1),course=0.55,block=1.3,weather=0.6,mortar=True):
    """Dressed limestone masonry: brick texture in world space (courses ~0.5 m), per-block tint, drafted-margin bump, weathering streaks."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial')
    geo=g.node('ShaderNodeNewGeometry'); P=geo.outputs['Position']; px,py,pz=g.sep(P); N=geo.outputs['Normal']; nx,ny,nz=g.sep(N)
    # project bricks on the dominant vertical plane: u along the wall (x or y), v = z
    ax=g.math('GREATER_THAN',g.math('ABSOLUTE',nx),g.math('ABSOLUTE',ny)); u=g.mixf(ax,px,py)
    br=g.node('ShaderNodeTexBrick'); br.offset=0.5; br.squash_frequency=2
    g.set(br,Scale=1.0,Mortar_Size=0.035 if mortar else 0.01,Brick_Width=block,Row_Height=course,Bias=0.0); br.inputs['Mortar Smooth'].default_value=0.4
    br.inputs['Color1'].default_value=(1,1,1,1); br.inputs['Color2'].default_value=(0.78,0.78,0.78,1); br.inputs['Mortar'].default_value=(0.0,0.0,0.0,1)
    g.l.new(g.comb(u,pz,0.0),br.inputs['Vector'])
    n=g.noise(g.mapping(P,(1.5,1.5,1.5)),1,5,0.6).outputs['Factor']
    base=g.ramp(n,[(0.3,(tint[0]*0.7,tint[1]*0.7,tint[2]*0.7,1)),(0.7,tint)])
    col=g.mixc(1.0,base,base); col=g.node('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY')
    for i in col.inputs:
        if i.identifier=='Factor_Float': i.default_value=1.0
    g.l.new(base,[i for i in col.inputs if i.identifier=='A_Color'][0]); g.l.new(br.outputs['Color'],[i for i in col.inputs if i.identifier=='B_Color'][0])
    c=[o for o in col.outputs if o.identifier=='Result_Color'][0]
    st=g.noise(g.mapping(P,(2.0,2.0,0.15)),1,4,0.6).outputs['Factor']
    c=g.mixc(g.math('MULTIPLY',g.sep(g.ramp(st,[(0.55,(0,0,0,1)),(0.75,(1,1,1,1))]))[0],weather),c,(0.20,0.18,0.15,1))
    mm=g.math('SUBTRACT',1.0,br.outputs['Fac']); c=g.mixc(g.math('MULTIPLY',mm,0.0),c,c)
    h=g.math('ADD',g.math('MULTIPLY',g.math('SUBTRACT',1.0,br.outputs['Fac']),0.8),g.math('MULTIPLY',g.noise(g.mapping(P,(8,8,8)),1,4,0.6).outputs['Factor'],0.3))
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.7,Distance=0.04,Height=h)
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=c,Roughness=0.85); g.l.new(bump.outputs[0],b.inputs['Normal']); g.l.new(b.outputs[0],out.inputs['Surface']); return m
def plaster_mat(name='plaster',col=(0.72,0.66,0.56,1)):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial'); P=g.node('ShaderNodeNewGeometry').outputs['Position']
    n=g.noise(g.mapping(P,(0.8,0.8,0.8)),1,6,0.6).outputs['Factor']; oi=g.node('ShaderNodeObjectInfo')
    c=g.ramp(n,[(0.3,(col[0]*0.75,col[1]*0.75,col[2]*0.75,1)),(0.7,col)])
    hv=g.node('ShaderNodeTexVoronoi',voronoi_dimensions='3D',feature='F1'); hv.inputs['Scale'].default_value=0.16; g.l.new(P,hv.inputs['Vector'])   # per-house tone (cell ~6 m)
    c=g.mixc(g.math('MULTIPLY',hv.outputs['Distance'],0.0),c,c); tone=g.ramp(g.sep(hv.outputs['Color'])[0],[(0.0,(0.48,0.40,0.31,1)),(0.5,(0.66,0.58,0.47,1)),(1.0,(0.78,0.71,0.60,1))])
    c=g.mixc(0.65,c,tone); c=g.mixc(g.math('MULTIPLY',oi.outputs['Random'],0.25),c,(0.45,0.38,0.30,1))
    dirt=g.smooth(g.math('SUBTRACT',1.0,g.sep(g.node('ShaderNodeNewGeometry').outputs['Normal'])[2]),0.6,1.0)
    lowz=g.noise(g.mapping(P,(0.5,0.5,0.5)),1,4,0.6).outputs['Factor']; c=g.mixc(g.math('MULTIPLY',g.smooth(lowz,0.55,0.75),0.5),c,(0.30,0.25,0.19,1))
    st=g.noise(g.mapping(P,(3,3,0.3)),1,4,0.6).outputs['Factor']; c=g.mixc(g.math('MULTIPLY',g.sep(g.ramp(st,[(0.6,(0,0,0,1)),(0.8,(1,1,1,1))]))[0],0.5),c,(0.25,0.22,0.18,1))
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.4,Distance=0.02,Height=g.noise(g.mapping(P,(12,12,12)),1,4,0.6).outputs['Factor'])
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=c,Roughness=0.9); g.l.new(bump.outputs[0],b.inputs['Normal']); g.l.new(b.outputs[0],out.inputs['Surface']); return m
def emissive_mat(name,col,strength):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial')
    e=g.node('ShaderNodeEmission'); e.inputs['Color'].default_value=col; e.inputs['Strength'].default_value=strength; g.l.new(e.outputs[0],out.inputs['Surface']); return m

# ------------------------------------------------------------------ geometry helpers (bmesh boxes in world space)
def box(bm,c,size,rz=0.0):
    M=Matrix.Translation(Vector(c))@Matrix.Rotation(rz,4,'Z')@Matrix.Diagonal((size[0],size[1],size[2],1.0))
    bmesh.ops.create_cube(bm,size=1.0,matrix=M)
def link_bm(sc,name,bm,mat,coll=None):
    me=AS.new_obj(name,bm,[mat]); ob=bpy.data.objects.new(name,me); (coll or sc.collection).objects.link(ob); return ob
def wall(bm,gz,pts,height,thick,seg=4.0,crenel=True,tower_every=0.0,tower=(7,7,4),ruin=None,rng=None,bmt=None):
    """Wall following polyline pts [(x,y)...] on the terrain. Foundations go 3 m below ground. ruin: fn(t)->height factor (Nehemiah)."""
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,y1-y0); n=max(1,int(L/seg)); a=math.atan2(y1-y0,x1-x0)
        for i in range(n):
            t=(i+0.5)/n; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t; g0=gz(x,y); hf=ruin(x,y) if ruin else 1.0
            if hf<=0.02: continue
            hh=height*hf; box(bm,(x,y,g0-3+(hh+3)/2),(L/n+0.05,thick,hh+3),a)
            if crenel and hf>0.97:
                for k in range(2): box(bm,(x+math.cos(a)*(k-0.5)*L/n*0.5,y+math.sin(a)*(k-0.5)*L/n*0.5,g0+hh+0.45),(L/n*0.28,thick,0.9),a)
        if tower_every>0:
            for k in range(int(L/tower_every)+1):
                t=k*tower_every/L; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t; g0=gz(x,y); hf=ruin(x,y) if ruin else 1.0
                if hf<0.3: continue
                th=(height+tower[2])*hf; box(bmt or bm,(x,y,g0-3+(th+3)/2),(tower[0],tower[1],th+3),a)
                if hf>0.97:
                    for cx in (-1,1):
                        for cy in (-1,1): box(bmt or bm,(x+cx*tower[0]*0.35,y+cy*tower[1]*0.35,g0+th+0.5),(1.2,1.2,1.0),a)
def house(bm,bmr,gz,x,y,w,d,h,rz,rng,dark=None):
    """Flat-roofed stone house on the slope (base sunk to the downhill side), roof parapet, door/window insets (dark boxes in `dark`)."""
    zs=[gz(x+dx,y+dy) for dx in (-w/2,w/2) for dy in (-d/2,d/2)]; z0=min(zs); z1=max(zs)
    box(bm,(x,y,z0-1+(z1-z0+h+1)/2),(w,d,z1-z0+h+1),rz); top=z1+h
    box(bmr,(x,y,top+0.12),(w+0.15,d+0.15,0.25),rz)
    for s in (-1,1):
        box(bm,(x+math.cos(rz)*0,y,top+0.45),(0.01,0.01,0.01),rz)
    if dark is not None:
        ca,sa=math.cos(rz),math.sin(rz); fx,fy=-sa*d/2,ca*d/2      # front face (local +y)
        box(dark,(x-fx*0.0+fx*1.01,y+fy*1.01,z1+0.9),(0.9,0.06,1.8),rz)
        if rng.random()<0.7: box(dark,(x+fx*1.01+ca*w*0.28,y+fy*1.01+sa*w*0.28,z1+h*0.7),(0.5,0.06,0.5),rz)
    return top
def town(sc,gz,region,n,rng,mats,keep=lambda x,y:True,hmin=3.0,hmax=5.5,coll=None,lit=0.0):
    """Dense terraced town: n houses sampled in region (fn rng->(x,y)), aligned to the slope, packed with small lanes."""
    bm=bmesh.new(); bmr=bmesh.new(); dk=bmesh.new(); placed=[]
    for _ in range(n*6):
        if len(placed)>=n: break
        x,y=region(rng)
        if not keep(x,y): continue
        w,d=rng.uniform(5,9),rng.uniform(5,8)
        if any(abs(x-px)<(w+pw)/2+0.8 and abs(y-py)<(d+pd)/2+0.8 for px,py,pw,pd in placed[-400:]): continue
        dzx=gz(x+3,y)-gz(x-3,y); dzy=gz(x,y+3)-gz(x,y-3); rz=math.atan2(dzy,dzx)+math.pi/2+rng.normal()*0.06
        house(bm,bmr,gz,x,y,w,d,rng.uniform(hmin,hmax),rz,rng,dk); placed.append((x,y,w,d))
    link_bm(sc,'houses',bm,mats['wall'],coll); link_bm(sc,'roofs',bmr,mats['roof'],coll); link_bm(sc,'openings',dk,mats['dark'],coll)
    return placed

# ------------------------------------------------------------------ shared landscape (terrain, olives, garrigue, stones) — Moriah minus the altar
def landscape(sc,A,keepout=lambda x,y:False,trees=260,shrubs=5000,stones=1600,grass_box=None,season='spring'):
    rng=np.random.default_rng(int(A.get('seed',4)))
    us,vs,H=S.load_npz(os.path.join(TER,'terrain_near.npz')); near=S.heightfield_mesh(sc,'terrain_near',us,vs,H)
    uf,vf,Hf=S.load_npz(os.path.join(TER,'terrain_far.npz')); far=S.heightfield_mesh(sc,'terrain_far',uf,vf,Hf,zoff=-4.0)
    gz=S.ground_sampler(us,vs,H); tm=K3.terrain_material(grass=A.get('grass',0.55)); near.data.materials.append(tm); far.data.materials.append(tm)
    def nz(x,y,d=2.0):
        dx=(gz(x+d,y)-gz(x-d,y))/(2*d); dy=(gz(x,y+d)-gz(x,y-d))/(2*d); return 1/math.sqrt(1+dx*dx+dy*dy)
    c=bpy.data.collections.new('landscape'); sc.collection.children.link(c)
    def inst(me,x,y,z,s,rz,sx=1,sy=1,sz=1,tilt=0.0): ob=bpy.data.objects.new('i',me); ob.location=(x,y,z); ob.rotation_euler=(rng.normal()*tilt,rng.normal()*tilt,rz); ob.scale=(s*sx,s*sy,s*sz); c.objects.link(ob)
    m_lime=K3.limestone_mat(); m_bark=AS.principled('olive_bark',(0.13,0.11,0.09,1),0.9); m_crown=K3.crown_mat()
    m_oleaf=AS.leaf_mat('olive_leaf',[(0.16,0.18,0.12,1),(0.30,0.32,0.22,1)],0.25); m_cush=AS.leaf_mat('garrigue',[(0.09,0.11,0.05,1),(0.19,0.19,0.08,1)],0.15)
    m_grass=AS.leaf_mat('grass',[(0.16,0.20,0.06,1),(0.40,0.36,0.14,1)] if season=='spring' else [(0.38,0.30,0.14,1),(0.58,0.48,0.25,1)],0.35)
    blocks=[AS.new_obj(f'lb{i}',AS.make_boulder(900+i,3),[m_lime]) for i in range(6)]
    cx,cy=A.get('focus',(0.0,0.0)); R=A.get('radius',700.0)
    for i in range(stones):
        r=20+rng.random()**0.7*R; a=rng.uniform(0,2*math.pi); x,y=cx+r*math.cos(a),cy+r*math.sin(a)
        if keepout(x,y): continue
        s=rng.uniform(0.3,1.5)*(1.6 if nz(x,y)<0.85 else 1.0); inst(blocks[i%6],x,y,gz(x,y)-0.35*s,s,rng.uniform(0,6.3),1.2,1.0,0.55,0.15)
    ol=[]
    for i in range(4):
        w,l,cr=K3.make_olive(1000+i,rng.uniform(4.0,6.0)); ol.append((AS.new_obj(f'ow{i}',w,[m_bark]),AS.new_obj(f'ol{i}',l,[m_oleaf]),AS.new_obj(f'oc{i}',cr,[m_crown])))
    for i in range(trees):
        r=30+rng.random()**0.8*R; a=rng.uniform(0,2*math.pi); x,y=cx+r*math.cos(a),cy+r*math.sin(a)
        if keepout(x,y) or nz(x,y)<0.8: continue
        s=rng.uniform(0.8,1.3); rz=rng.uniform(0,6.3)
        for me in ol[rng.integers(4)]: inst(me,x,y,gz(x,y)-0.15,s,rz)
    cush=[AS.new_obj(f'cu{i}',K3.make_cushion(1100+i),[m_cush]) for i in range(4)]
    for i in range(shrubs):
        r=4+rng.random()**1.4*R*0.6; a=rng.uniform(0,2*math.pi); x,y=cx+r*math.cos(a),cy+r*math.sin(a)
        if keepout(x,y): continue
        inst(cush[i%4],x,y,gz(x,y)-0.08,rng.uniform(0.5,1.4),rng.uniform(0,6.3),1,1,0.75)
    if grass_box:
        grass=[AS.new_obj(f'gs{i}',AS.make_grass(1250+i,0.25,40),[m_grass]) for i in range(4)]; (x0,x1,y0,y1,n)=grass_box
        for i in range(n):
            x=rng.uniform(x0,x1); y=rng.uniform(y0,y1)
            if keepout(x,y): continue
            inst(grass[i%4],x,y,gz(x,y)-0.02,rng.uniform(0.6,1.5),rng.uniform(0,6.3))
    return gz,nz,rng,dict(lime=m_lime)
def finish(sc,A):
    S.world(sc,A); S.aerial_perspective(A)
def point_light(sc,name,loc,energy,col,size=0.3):
    l=bpy.data.lights.new(name,'POINT'); l.energy=energy; l.color=col; l.shadow_soft_size=size; o=bpy.data.objects.new(name,l); o.location=loc; sc.collection.objects.link(o); return o
def sun_lamp(sc,el,rot_from_view_y,strength,col):
    """Optional explicit sun (used for night/moon stations where the physical sky is replaced)."""
    l=bpy.data.lights.new('sun','SUN'); l.energy=strength; l.color=col; l.angle=math.radians(0.6); o=bpy.data.objects.new('sun',l)
    o.rotation_euler=(math.radians(90-el),0,math.radians(180+rot_from_view_y)); sc.collection.objects.link(o); return o
