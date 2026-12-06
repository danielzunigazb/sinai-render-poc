"""K3 · Judean-limestone kit — serves Moriah, Zion, Solomon's Temple, Nehemiah, Christ and Pentecost (6 of 10 stations, same hill).
Terrain from the real DEM (AWS Terrain Tiles) + procedural Cenomanian/Turonian limestone benches (natural stepped bedding ledges),
karst outcrops, terra-rossa pockets, spring grass; procedural assets: olive trees, garrigue cushions (Sarcopoterium), field stones,
the unhewn-stone altar (Ex 20:25 / Gen 22:9), wood, and a ram caught in a thicket (Gen 22:13). All seeded and deterministic."""
import bpy, bmesh, math, numpy as np, os, sys
from mathutils import Vector, Matrix, noise
from scipy.ndimage import gaussian_filter
from core.scene import G
from core.dem import DEM
import assets as AS   # sinai_v1 helpers (new_obj, leaf_mat, principled, make_boulder, _tube, _leaf, make_grass)

# ------------------------------------------------------------------ terrain (numpy, run outside Blender too)
def fractal(shape,step,wl_min,wl_max,beta,seed):
    rng=np.random.default_rng(seed); ny,nx=shape
    ky=np.fft.fftfreq(ny,step)[:,None]; kx=np.fft.fftfreq(nx,step)[None,:]; k=np.hypot(kx,ky); k[0,0]=1
    spec=k**(-beta/2); spec[(k>1/wl_min)|(k<1/wl_max)]=0; spec[0,0]=0
    f=np.fft.ifft2(spec*np.exp(2j*np.pi*rng.random(shape))).real; return (f/f.std()).astype(np.float32)
def build_terrain(dem_prefix,lat0,lon0,az,out_prefix,near_ext=((-700,700),(-700,1300)),near_step=2.0,far_ext=((-9000,9000),(-6000,14000)),far_step=20.0,
                  epoch_natural=True,seed=31,far_dem=None):
    d0=DEM(dem_prefix); dF=DEM(far_dem) if far_dem else d0; a=math.radians(az)
    def grid(ext,step,d):
        us=np.arange(ext[0][0],ext[0][1],step,dtype=np.float32); vs=np.arange(ext[1][0],ext[1][1],step,dtype=np.float32); U,V=np.meshgrid(us,vs)
        E=U*math.cos(a)+V*math.sin(a); N=-U*math.sin(a)+V*math.cos(a); return us,vs,U,V,d.sample_enu(lat0,lon0,E,N)
    z0=float(d0.sample_enu(lat0,lon0,np.array([0.0]),np.array([0.0]))[0])
    for name,ext,step,detail in (('near',near_ext,near_step,True),('far',far_ext,far_step,False)):
        us,vs,U,V,H=grid(ext,step,d0 if detail else dF)
        # DSM -> natural ground: remove urban roughness (buildings, the Herodian platform/walls) with a radius-weighted smoothing.
        if epoch_natural:
            r=np.hypot(U,V); w=np.clip(1-(r-250)/900,0,1)[...,None][...,0]
            H=H*(1-w)+gaussian_filter(H,45/step)*w; H=gaussian_filter(H,12/step) if step<10 else gaussian_filter(H,1.0)
        if detail:
            gy,gx=np.gradient(gaussian_filter(H,6/step),step); slope=np.hypot(gx,gy)
            st=np.clip((slope-0.06)/0.25,0,1)
            # (a) bedding benches: limestone layers 1.2-2.6 m thick, warped -> stepped hillsides with low cliffs (risers)
            warp=fractal(H.shape,step,60,600,2.6,seed)*3.0; Hs=H+warp; th=1.9
            q=Hs/th; f=q-np.floor(q); riser=np.clip((f-0.78)/0.22,0,1); stepH=(np.floor(q)+riser*riser*(3-2*riser))*th-warp
            H=H*(1-0.85*st)+stepH*0.85*st
            # (b) karst outcrops / clints and grikes
            o=gaussian_filter(fractal(H.shape,step,8,60,2.2,seed+1),1.0); H=H+np.maximum(o-0.8,0)*0.6*(0.3+st)
        np.savez_compressed(f'{out_prefix}_{name}.npz',us=us,vs=vs,H=(H-z0).astype(np.float32),z0=z0)
        print(name,H.shape,float(H.min()-z0),float(H.max()-z0))

# ------------------------------------------------------------------ terrain material
def terrain_material(grass=0.55):
    m=bpy.data.materials.new('limestone_terrain'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt)
    out=g.node('ShaderNodeOutputMaterial'); geo=g.node('ShaderNodeNewGeometry'); P=geo.outputs['Position']; N=geo.outputs['Normal']
    px,py,pz=g.sep(P); nz=g.sep(N)[2]
    steep=g.math('SUBTRACT',1.0,g.smooth(nz,0.72,0.93))                       # risers / outcrops
    # limestone: cream to warm grey, dark lichen/weathering blotches, solution runnels
    n1=g.noise(g.mapping(P,(0.08,0.08,0.08)),1,5,0.55).outputs['Factor']
    lime=g.ramp(n1,[(0.3,(0.30,0.29,0.26,1)),(0.55,(0.43,0.41,0.36,1)),(0.8,(0.56,0.53,0.46,1))])
    lich=g.noise(g.mapping(P,(0.9,0.9,0.9)),1,6,0.62,0.3).outputs['Factor']
    lime=g.mixc(g.math('MULTIPLY',g.sep(g.ramp(lich,[(0.55,(0,0,0,1)),(0.7,(1,1,1,1))]))[0],0.75),lime,(0.17,0.16,0.14,1))
    run=g.noise(g.mapping(P,(1.5,1.5,0.12)),1,4,0.6).outputs['Factor']
    lime=g.mixc(g.math('MULTIPLY',g.sep(g.ramp(run,[(0.55,(0,0,0,1)),(0.68,(1,1,1,1))]))[0],0.45),lime,(0.30,0.27,0.22,1))
    Pw=g.node('ShaderNodeVectorMath',operation='ADD'); g.l.new(P,Pw.inputs[0]); g.l.new(g.noise(g.mapping(P,(0.6,0.6,0.6)),1,3,0.5).outputs['Color'],Pw.inputs[1])
    vor=g.voro(g.mapping(Pw.outputs[0],(1.1,1.1,1.6)),1.0,'DISTANCE_TO_EDGE').outputs['Distance']; crk=g.sep(g.ramp(vor,[(0.0,(0,0,0,1)),(0.035,(1,1,1,1))]))[0]
    lime=g.mixc(g.math('MULTIPLY',g.math('SUBTRACT',1.0,crk),0.6),lime,(0.08,0.07,0.06,1))
    # soil: terra rossa + spring grass (green / straw) in patches; pebbles
    sn=g.noise(g.mapping(P,(0.03,0.03,0.03)),1,5,0.5).outputs['Factor']
    soil=g.ramp(sn,[(0.3,(0.30,0.15,0.08,1)),(0.6,(0.42,0.24,0.13,1))])
    gn=g.noise(g.mapping(P,(0.05,0.05,0.05),loc=(4,2,0)),1,6,0.6,0.2).outputs['Factor']
    grs=g.ramp(g.noise(g.mapping(P,(0.4,0.4,0.4)),1,6,0.6).outputs['Factor'],[(0.3,(0.10,0.13,0.04,1)),(0.55,(0.20,0.22,0.07,1)),(0.8,(0.42,0.37,0.15,1))])
    gmask=g.math('MULTIPLY',g.smooth(gn,0.5-grass*0.4,0.62-grass*0.4),g.smooth(nz,0.80,0.95))
    ground=g.mixc(gmask,soil,grs)
    pv=g.voro(g.mapping(P,(3.0,3.0,3.0)),1.0,'F1'); peb=g.math('MULTIPLY',g.math('SUBTRACT',1.0,g.smooth(pv.outputs['Distance'],0.0,0.18)),g.math('SUBTRACT',1.0,gmask))
    ground=g.mixc(g.math('MULTIPLY',peb,0.7),ground,(0.62,0.58,0.50,1))
    # outcrop mask: steep OR bare-rock patches on flats (karst pavement)
    bare=g.smooth(g.noise(g.mapping(P,(0.05,0.05,0.05),loc=(9,1,0)),1,6,0.65).outputs['Factor'],0.64,0.70)
    rk=g.math('MAXIMUM',steep,bare,clamp=True)
    col=g.mixc(rk,ground,lime)
    ao=g.node('ShaderNodeAmbientOcclusion',samples=4); ao.inputs['Distance'].default_value=4.0
    col=g.mixc(g.math('SUBTRACT',1.0,g.math('POWER',ao.outputs['AO'],1.5)),col,(0.03,0.025,0.02,1))
    h=g.math('ADD',g.math('MULTIPLY',crk,0.6),g.math('MULTIPLY',g.noise(g.mapping(P,(6,6,6)),1,4,0.6).outputs['Factor'],0.4))
    hg=g.math('ADD',g.math('MULTIPLY',g.noise(g.mapping(P,(2.2,2.2,2.2)),1,5,0.6).outputs['Factor'],0.5),g.math('MULTIPLY',g.noise(g.mapping(P,(25,25,25)),1,3,0.5).outputs['Factor'],0.15))
    h=g.mixf(rk,hg,h)
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.5,Distance=0.08,Height=h)
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=col,Roughness=0.9); g.l.new(bump.outputs[0],b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value=0.3
    g.l.new(b.outputs[0],out.inputs['Surface']); return m
def limestone_mat(name='limestone_block',tint=(0.70,0.66,0.57,1)):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt)
    out=g.node('ShaderNodeOutputMaterial'); geo=g.node('ShaderNodeNewGeometry'); P=geo.outputs['Position']; nz=g.sep(geo.outputs['Normal'])[2]
    n=g.noise(g.mapping(P,(1.2,1.2,1.2)),1,6,0.6,0.3).outputs['Factor']
    c=g.ramp(n,[(0.3,(tint[0]*0.6,tint[1]*0.6,tint[2]*0.6,1)),(0.6,tint),(0.85,(min(1,tint[0]*1.15),min(1,tint[1]*1.15),min(1,tint[2]*1.15),1))])
    l=g.noise(g.mapping(P,(4,4,4)),1,5,0.6).outputs['Factor']; c=g.mixc(g.math('MULTIPLY',g.sep(g.ramp(l,[(0.6,(0,0,0,1)),(0.72,(1,1,1,1))]))[0],0.7),c,(0.15,0.14,0.12,1))
    soot=g.math('MULTIPLY',g.smooth(g.sep(P)[2],-1.0,1.0),0.0)
    h=g.noise(g.mapping(P,(9,9,9)),1,4,0.6).outputs['Factor']; bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.6,Distance=0.03,Height=h)
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=c,Roughness=0.88); g.l.new(bump.outputs[0],b.inputs['Normal']); g.l.new(b.outputs[0],out.inputs['Surface']); return m
def wool_mat():
    m=bpy.data.materials.new('wool'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial'); tc=g.node('ShaderNodeTexCoord')
    n=g.noise(g.mapping(tc.outputs['Object'],(18,18,18)),1,6,0.7).outputs['Factor']; c=g.ramp(n,[(0.3,(0.42,0.38,0.32,1)),(0.7,(0.78,0.73,0.64,1))])
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.8,Distance=0.02,Height=n)
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=c,Roughness=0.95); b.inputs['Sheen Weight'].default_value=0.6; b.inputs['Subsurface Weight'].default_value=0.1
    g.l.new(bump.outputs[0],b.inputs['Normal']); g.l.new(b.outputs[0],out.inputs['Surface']); return m

# ------------------------------------------------------------------ assets
def make_olive(seed,h=5.0):
    """Gnarled, often multi-stem olive: short twisted trunk, broad rounded crown of small grey-green leaves (silver undersides)."""
    rng=np.random.default_rng(seed); wood=bmesh.new(); leaf=bmesh.new(); tips=[]
    for s in range(rng.integers(1,4)):
        a=rng.uniform(0,2*math.pi); lean=rng.uniform(0.1,0.35); base=Vector((math.cos(a)*0.25,math.sin(a)*0.25,0))
        pts=[base]; p=base.copy(); d=Vector((math.cos(a)*lean,math.sin(a)*lean,1)).normalized()
        for k in range(5):
            d=(d+Vector(rng.normal(size=3))*Vector((0.35,0.35,0.1))).normalized(); p=p+d*h*0.11; pts.append(p.copy())
        AS._tube(wood,pts,0.30*h/5,0.13*h/5,7)
        for b in range(rng.integers(3,6)):
            a2=rng.uniform(0,2*math.pi); q=[pts[-1]]; pp=pts[-1].copy(); dd=Vector((math.cos(a2),math.sin(a2),rng.uniform(0.5,1.3))).normalized()
            for k in range(4):
                dd=(dd+Vector(rng.normal(size=3))*0.3).normalized(); pp=pp+dd*h*0.09; q.append(pp.copy())
            AS._tube(wood,q,0.09*h/5,0.025*h/5,5); tips+=q[1:]
    cen=sum(tips,Vector())/len(tips); crown=bmesh.new()
    for k in range(int(34*h/5)):
        t=tips[rng.integers(len(tips))]; c0=t+Vector(rng.normal(size=3))*Vector((h*0.07,h*0.07,h*0.04)); c0=cen+(c0-cen)*1.08
        c0.z=max(c0.z,h*0.45); r=rng.uniform(0.45,0.85)*h/5
        m=Matrix.Translation(c0)@Matrix.Diagonal((r*rng.uniform(0.9,1.3),r*rng.uniform(0.9,1.3),r*0.75,1.0))
        bmesh.ops.create_icosphere(crown,subdivisions=2,radius=1.0,matrix=m)
    for v in crown.verts: v.co+=Vector((noise.noise(v.co*1.7),noise.noise(v.co*1.7+Vector((5,0,0))),noise.noise(v.co*1.7+Vector((0,9,0)))))*0.18
    for _ in range(int(2500*h/5)):
        t=tips[rng.integers(len(tips))]; c0=t+Vector(rng.normal(size=3))*Vector((h*0.12,h*0.12,h*0.07)); c0=cen+(c0-cen)*1.12
        if c0.z<h*0.4: continue
        AS._leaf(leaf,c0,Vector(rng.normal(size=3))+Vector((0,0,0.3)),rng.uniform(0.06,0.09),w=0.28)
    return wood,leaf,crown
def crown_mat(name='olive_crown',c0=(0.12,0.14,0.09,1),c1=(0.27,0.29,0.20,1)):
    """Porous foliage mass: leafy noise drives colour (silver undersides), bump and alpha holes so the sky shows through."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial')
    tc=g.node('ShaderNodeTexCoord'); P=tc.outputs['Object']; oi=g.node('ShaderNodeObjectInfo')
    v=g.voro(g.mapping(P,(9,9,9)),1.0,'F1'); n=g.noise(g.mapping(P,(3,3,3)),1,6,0.65).outputs['Factor']
    col=g.ramp(g.math('ADD',g.math('MULTIPLY',v.outputs['Distance'],0.6),g.math('MULTIPLY',n,0.6)),[(0.3,c0),(0.75,c1),(0.95,(0.42,0.44,0.36,1))])
    col=g.mixc(g.math('MULTIPLY',oi.outputs['Random'],0.3),col,(0.20,0.20,0.10,1))
    holes=g.smooth(g.noise(g.mapping(P,(5,5,5)),1,6,0.7).outputs['Factor'],0.40,0.50)
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=1.0,Distance=0.1,Height=v.outputs['Distance'])
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=col,Roughness=0.7); g.l.new(bump.outputs[0],b.inputs['Normal'])
    tr=g.node('ShaderNodeBsdfTranslucent'); g.l.new(col,tr.inputs['Color']); mx=g.node('ShaderNodeMixShader'); mx.inputs['Fac'].default_value=0.25
    g.l.new(b.outputs[0],mx.inputs[1]); g.l.new(tr.outputs[0],mx.inputs[2])
    tp=g.node('ShaderNodeBsdfTransparent'); m2=g.node('ShaderNodeMixShader'); g.l.new(holes,m2.inputs['Fac']); g.l.new(mx.outputs[0],m2.inputs[1]); g.l.new(tp.outputs[0],m2.inputs[2])
    g.l.new(m2.outputs[0],out.inputs['Surface']); return m
def _unused():
    return wood,leaf
def make_cushion(seed,r=0.5):
    """Garrigue cushion shrub (thorny burnet): dense hemispherical mass of tiny leaves."""
    rng=np.random.default_rng(seed); leaf=bmesh.new()
    for _ in range(900):
        v=Vector(rng.normal(size=3)); v.z=abs(v.z)*0.8; v.normalize(); c=v*r*rng.uniform(0.75,1.0); c.x*=1.2
        AS._leaf(leaf,c,Vector(rng.normal(size=3)),rng.uniform(0.04,0.08),w=0.6)
    return leaf
def make_thicket(seed,r=1.6):
    rng=np.random.default_rng(seed); wood=bmesh.new(); leaf=bmesh.new()
    for _ in range(70):
        a=rng.uniform(0,2*math.pi); d=rng.uniform(0,r*0.5); base=Vector((math.cos(a)*d,math.sin(a)*d,0)); p=base.copy(); dd=Vector((rng.normal()*0.5,rng.normal()*0.5,1)).normalized(); pts=[p.copy()]
        for k in range(6):
            dd=(dd+Vector(rng.normal(size=3))*0.45).normalized(); p=p+dd*r*0.17; pts.append(p.copy())
        AS._tube(wood,pts,0.018,0.004,3)
        for k in range(2,7):
            for _ in range(5): AS._leaf(leaf,pts[k]+Vector(rng.normal(size=3))*0.04,Vector(rng.normal(size=3)),rng.uniform(0.04,0.08),w=0.5)
    return wood,leaf
def make_ram():
    """Simple ram: wool body, dark face, curled horns. Built at origin facing +X, standing on z=0."""
    body=bmesh.new(); bmesh.ops.create_icosphere(body,subdivisions=4,radius=1.0)
    for v in body.verts:
        p=v.co; f=1+0.06*noise.noise(p*6)+0.03*noise.noise(p*15); v.co=Vector((p.x*0.62*f,p.y*0.30*f,p.z*0.33*f+0.72))
    head=bmesh.new(); bmesh.ops.create_icosphere(head,subdivisions=3,radius=1.0)
    for v in head.verts: p=v.co; v.co=Vector((p.x*0.17+0.70,p.y*0.10,p.z*0.11+0.92-max(0,p.x)*0.05))
    legs=bmesh.new()
    for sx in (-0.38,0.38):
        for sy in (-0.14,0.14): bmesh.ops.create_cone(legs,cap_ends=True,segments=6,radius1=0.045,radius2=0.04,depth=0.55,matrix=Matrix.Translation((sx,sy,0.28)))
    horn=bmesh.new()
    for side in (-1,1):
        pts=[Vector((0.62+0.10*math.cos(t*4.4)*(1-t*0.3)-0.05*t, side*(0.09+0.10*t), 1.00+0.10*math.sin(t*4.4)*(1-t*0.3))) for t in np.linspace(0,1,14)]
        AS._tube(horn,pts,0.045,0.012,6)
    return body,head,legs,horn
def make_altar(seed,w=1.9,d=1.4,h=1.1):
    """Unhewn field stones dry-stacked into a rectangular altar (Ex 20:25); returns one boulder-variant mesh list + placements."""
    rng=np.random.default_rng(seed); place=[]
    layers=int(h/0.28)
    for l in range(layers):
        z=0.14+l*0.27; shrink=0.04*l
        for side in range(4):
            L=(w if side%2==0 else d)-2*shrink; n=max(2,int(L/0.42))
            for k in range(n):
                t=(k+0.5)/n-0.5
                if side==0: x,y=t*L,-(d/2-shrink)
                elif side==1: x,y=(w/2-shrink),t*L
                elif side==2: x,y=-t*L,(d/2-shrink)
                else: x,y=-(w/2-shrink),-t*L
                s=rng.uniform(0.17,0.25); place.append((x+rng.normal()*0.03,y+rng.normal()*0.03,z+rng.normal()*0.02,s,rng.uniform(0,6.28)))
        for k in range(int((w-0.5)*(d-0.5)/0.12)):   # rubble core
            place.append((rng.uniform(-w/2+0.35,w/2-0.35),rng.uniform(-d/2+0.35,d/2-0.35),z,rng.uniform(0.15,0.22),rng.uniform(0,6.28)))
    return place
