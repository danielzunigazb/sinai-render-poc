"""COREL Cinematic - Mount Sinai hero scene.  Run:  python scripts/scene_build.py [--res 1920x1080] [--spp 128] [--out renders/x.png] [--stage N]
Blender frame: +X right, +Y forward (view az 208 deg), +Z up; origin = camera ground point on Wadi er-Raha plain."""
import bpy, numpy as np, math, sys, os, time, argparse
sys.path.insert(0,os.path.join(os.path.dirname(__file__)))
from nodes import G
ap=argparse.ArgumentParser()
ap.add_argument('--res',default='960x540'); ap.add_argument('--spp',type=int,default=24); ap.add_argument('--out',default='renders/test.png')
ap.add_argument('--stage',type=int,default=9); ap.add_argument('--camh',type=float,default=4.0); ap.add_argument('--pitch',type=float,default=6.0)
ap.add_argument('--lens',type=float,default=24.0); ap.add_argument('--sun_el',type=float,default=9.0); ap.add_argument('--sun_rot',type=float,default=0.0)
ap.add_argument('--exp',type=float,default=-3.5); ap.add_argument('--assets',type=int,default=1); ap.add_argument('--quality',type=float,default=1.0); ap.add_argument('--path',default=''); ap.add_argument('--frames',default=''); ap.add_argument('--outdir',default='renders/path'); ap.add_argument('--device',default='AUTO',help='CPU|GPU|AUTO'); ap.add_argument('--haze',type=float,default=0.5); ap.add_argument('--smoke',type=float,default=1.0); ap.add_argument('--cirrus',type=float,default=1.0); ap.add_argument('--cirrus_str',type=float,default=6.0); ap.add_argument('--fog_tint',type=float,default=0.9); ap.add_argument('--save',default='')
ap.add_argument('--variant',default=''); ap.add_argument('--hdcfg',default='stations/sinai/hd.json'); ap.add_argument('--depth',action='store_true')
ap.add_argument('--camx',type=float,default=0.0); ap.add_argument('--camy',type=float,default=0.0); ap.add_argument('--yaw',type=float,default=0.0)
A=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
RX,RY=map(int,A.res.split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

# ---------------- terrain meshes ----------------
def heightfield_mesh(name,path,zoff=0.0):
    d=np.load(path); us,vs,H=d['us'],d['vs'],d['H']; ny,nx=H.shape
    X,Y=np.meshgrid(us,vs); V=np.stack([X,Y,H+zoff],-1).reshape(-1,3).astype(np.float32)
    idx=np.arange(ny*nx).reshape(ny,nx); F=np.stack([idx[:-1,:-1].ravel(),idx[:-1,1:].ravel(),idx[1:,1:].ravel(),idx[1:,:-1].ravel()],1)
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start',np.arange(len(F))*4); me.polygons.foreach_set('loop_total',np.full(len(F),4))
    me.update()
    try: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    except Exception as e: print('smooth fail',e)
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); return ob,(us,vs,H)
near,nh=heightfield_mesh('terrain_near','data/terrain_near.npz')
far,_=heightfield_mesh('terrain_far','data/terrain_far.npz',zoff=-6.0)
def ground_z(x,y):
    us,vs,H=nh; i=np.clip((np.asarray(x)-us[0])/(us[1]-us[0]),0,len(us)-1.001); j=np.clip((np.asarray(y)-vs[0])/(vs[1]-vs[0]),0,len(vs)-1.001)
    i0=i.astype(int); j0=j.astype(int); fx=i-i0; fy=j-j0
    return (H[j0,i0]*(1-fx)*(1-fy)+H[j0,i0+1]*fx*(1-fy)+H[j0+1,i0]*(1-fx)*fy+H[j0+1,i0+1]*fx*fy)

# ---------------- terrain material ----------------
def terrain_material():
    m=bpy.data.materials.new('terrain'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt)
    out=g.node('ShaderNodeOutputMaterial'); geo=g.node('ShaderNodeNewGeometry'); P=geo.outputs['Position']; N=geo.outputs['Normal']
    px,py,pz=g.sep(P); nz=g.sep(N)[2]
    flat=g.smooth(nz,0.90,0.965)          # 1 on sand plain / gentle ground
    steep=g.math('SUBTRACT',1.0,g.smooth(nz,0.60,0.84))                  # 1 on cliffs
    rockn=g.math('MULTIPLY',steep,g.smooth(pz,3.0,30.0))                 # rock-ness: steep AND above the plain
    mid=g.math('SUBTRACT',1.0,rockn)       # legacy name: 0 on rock
    # --- rock colour: Sinai granite (pink / red-brown) + dark desert varnish streaks
    c_large=g.noise(g.mapping(P,(0.004,0.004,0.006)),1,4,0.55,0.4).outputs['Factor']
    granite=g.ramp(c_large,[(0.25,(0.26,0.135,0.095,1)),(0.5,(0.40,0.22,0.15,1)),(0.75,(0.56,0.34,0.24,1))])
    streak_n=g.noise(g.mapping(P,(0.55,0.55,0.035)),1,6,0.6,0.3).outputs['Factor']
    streak=g.ramp(streak_n,[(0.50,(0,0,0,1)),(0.66,(1,1,1,1))]); streak=g.math('MULTIPLY',g.sep(streak)[0],1.0)
    streak=g.math('MULTIPLY',streak,rockn)   # only on steep rock
    varnish=(0.075,0.04,0.03,1)
    rock=g.mixc(g.math('MULTIPLY',streak,0.85),granite,varnish)
    # dark dolerite dikes: long thin diagonal bands cutting the massif
    dk=g.noise(g.mapping(P,(0.0035,0.0035,0.010),rot=(0,0.5,0.6)),1,2,0.5,0.0).outputs['Factor']
    dkm=g.math('MULTIPLY',g.sep(g.ramp(dk,[(0.46,(0,0,0,1)),(0.50,(1,1,1,1)),(0.54,(0,0,0,1))]))[0],0.45)
    rock=g.mixc(g.math('MULTIPLY',dkm,rockn),rock,(0.09,0.06,0.05,1))
    # joints / blocks
    vor=g.voro(g.mapping(P,(0.22,0.22,0.35)),1.0,'DISTANCE_TO_EDGE').outputs['Distance']
    cracks=g.ramp(vor,[(0.0,(0,0,0,1)),(0.06,(1,1,1,1))])
    crk=g.sep(cracks)[0]
    rock=g.mixc(g.math('MULTIPLY',g.math('SUBTRACT',1.0,crk),0.55),rock,(0.04,0.022,0.016,1))
    fine=g.noise(g.mapping(P,(1.4,1.4,0.5)),1,8,0.65,0.2).outputs['Factor']
    rock=g.mixc(g.math('MULTIPLY',g.math('SUBTRACT',fine,0.5),0.5),rock,(0.62,0.45,0.35,1))
    # --- scree / desert pavement: dark varnished pebbles on tan
    pv=g.voro(g.mapping(P,(2.5,2.5,2.5)),1.0,'F1'); pr=g.noise(g.mapping(P,(0.03,0.03,0.03)),1,3,0.5).outputs['Factor']
    pebble_col=g.mixc(g.math('MULTIPLY',pv.outputs['Distance'],1.0),(0.20,0.11,0.075,1),(0.52,0.37,0.26,1))
    scree=g.mixc(g.ramp(pr,[(0.35,(0,0,0,1)),(0.65,(1,1,1,1))]),pebble_col,(0.50,0.34,0.22,1))
    # --- sand plain
    sn=g.noise(g.mapping(P,(0.02,0.02,0.02)),1,5,0.5).outputs['Factor']
    sand=g.ramp(sn,[(0.3,(0.46,0.30,0.17,1)),(0.5,(0.56,0.38,0.22,1)),(0.7,(0.66,0.48,0.30,1))])
    pebsand=g.mixc(g.math('MULTIPLY',g.smooth(pv.outputs['Distance'],0.0,0.25),0.0),sand,sand)
    col=g.mixc(rockn,scree,rock); col=g.mixc(flat,col,sand)
    ao=g.node('ShaderNodeAmbientOcclusion',samples=4); ao.inputs['Distance'].default_value=9.0; ao.inputs['Color'].default_value=(1,1,1,1)
    aof=g.math('POWER',ao.outputs['AO'],1.7)
    col=g.mixc(g.math('SUBTRACT',1.0,aof),col,(col_dark:=(0.03,0.02,0.015,1)))
    # dust settled on ledges and gentle slopes
    dust=g.math('MULTIPLY',g.smooth(nz,0.30,0.85),0.32)
    col=g.mixc(dust,col,(0.60,0.42,0.27,1))
    # --- bump height
    h_rock=g.math('ADD',g.math('MULTIPLY',fine,0.5),g.math('MULTIPLY',crk,0.9))
    # wind ripples: sinusoid along a wind axis, phase-warped by noise; plus fine grain
    wind=g.math('ADD',g.math('MULTIPLY',px,0.92),g.math('MULTIPLY',py,0.39))
    warp=g.noise(g.mapping(P,(0.35,0.35,0.35)),1,3,0.5).outputs['Factor']
    phase=g.math('ADD',g.math('MULTIPLY',wind,2*math.pi/0.55),g.math('MULTIPLY',warp,9.0))
    rip=g.math('ADD',g.math('MULTIPLY',g.math('SINE',phase),0.5),0.5)
    rip=g.math('MULTIPLY',rip,g.smooth(g.noise(g.mapping(P,(0.05,0.05,0.05)),1,2,0.5).outputs['Factor'],0.35,0.65))
    grain=g.noise(g.mapping(P,(14,14,14)),1,3,0.5).outputs['Factor']
    h_sand=g.math('ADD',g.math('MULTIPLY',rip,0.5),g.math('MULTIPLY',grain,0.18))
    h_scree=g.math('MULTIPLY',pv.outputs['Distance'],1.0)
    h=g.mixf(rockn,h_scree,h_rock); h=g.mixf(flat,h,h_sand)
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.85,Distance=0.35,Height=h)
    bsdf=g.node('ShaderNodeBsdfPrincipled'); g.set(bsdf,Base_Color=col,Roughness=0.92); g.l.new(bump.outputs[0],bsdf.inputs['Normal'])
    bsdf.inputs['Specular IOR Level'].default_value=0.25
    g.l.new(bsdf.outputs[0],out.inputs['Surface']); return m
tm=terrain_material()
for o in (near,far): o.data.materials.append(tm)

# ---------------- assets (boulders, scrub, acacia, tabernacle, camp) ----------------
if A.assets:
    import layout; t0=time.time(); layout.build_all(sc,lambda x,y: float(ground_z(x,y)),A.quality); print('ASSETS_SECONDS',round(time.time()-t0,1))

# ---------------- smoke column on the summit (Exodus 19:18) ----------------
def smoke_column(sx,sy,base_z,height,width):
    bpy.ops.mesh.primitive_cube_add(size=2.0,location=(sx,sy,base_z+height/2)); ob=bpy.context.active_object; ob.name='smoke_volume'; ob.scale=(width,width,height/2)
    m=bpy.data.materials.new('smoke'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial')
    tc=g.node('ShaderNodeTexCoord'); P0=tc.outputs['Object']; x0,y0,z=g.sep(P0); h=g.math('MULTIPLY',g.math('ADD',z,1.0),0.5)
    shear=g.math('MULTIPLY',g.math('MULTIPLY',h,h),0.30)          # wind bends the column toward +X
    x=g.math('SUBTRACT',x0,shear); y=y0; P=g.comb(x,y,z)
    r=g.math('POWER',g.math('ADD',g.math('MULTIPLY',x,x),g.math('MULTIPLY',y,y)),0.5)
    warp=g.noise(g.mapping(P,(1.8,1.8,1.2),loc=(5,3,0)),1,5,0.6,0.6).outputs['Factor']
    r2=g.math('ADD',r,g.math('MULTIPLY',g.math('SUBTRACT',warp,0.5),0.8))
    R=g.math('ADD',0.15,g.math('MULTIPLY',g.math('POWER',h,0.7),0.34))
    body=g.smooth(g.math('SUBTRACT',R,r2),0.0,0.35)
    vf=g.math('MULTIPLY',g.smooth(h,0.0,0.10),g.math('SUBTRACT',1.0,g.smooth(h,0.70,1.0)))
    det=g.noise(g.mapping(P,(2.6,2.6,2.0),loc=(1,7,2)),1,9,0.66,1.8).outputs['Factor']; detm=g.smooth(det,0.38,0.70)
    dens=g.math('MULTIPLY',g.math('MULTIPLY',body,vf),g.math('ADD',g.math('MULTIPLY',detm,1.3),0.05))
    pv=g.node('ShaderNodeVolumePrincipled'); g.set(pv,Color=(0.40,0.34,0.30,1),Density=g.math('MULTIPLY',dens,0.0125*A.smoke*(500.0/width)),Anisotropy=0.35)
    pv.inputs['Absorption Color'].default_value=(0.30,0.22,0.17,1)
    g.l.new(pv.outputs[0],out.inputs['Volume']); ob.data.materials.append(m); ob.visible_shadow=False
    return ob
if A.smoke>0:
    sxy=(-488.0,1538.0); smoke_column(sxy[0],sxy[1],float(ground_z(*sxy))-40,780,560)

# ---------------- high cirrus (shadowless, camera-visible plane) ----------------
def cirrus(alt=7500.0,size=70000.0,amount=1.0):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,9000,alt)); ob=bpy.context.active_object; ob.name='cirrus'
    m=bpy.data.materials.new('cirrus'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial'); tc=g.node('ShaderNodeTexCoord'); P=tc.outputs['Object']
    px,py,pz=g.sep(P)
    wp=g.noise(g.mapping(P,(2.2e-5,2.2e-5,1),loc=(3,1,0)),1,3,0.5).outputs['Factor']
    P2=g.comb(g.math('ADD',px,g.math('MULTIPLY',wp,3e3)),g.math('ADD',py,g.math('MULTIPLY',wp,9e3)),0.0)
    streak=g.noise(g.mapping(P2,(2.2e-4,5.5e-5,1)),1,7,0.62,0.4).outputs['Factor']
    cover=g.noise(g.mapping(P,(2.0e-5,2.0e-5,1),loc=(9,4,0)),1,3,0.5).outputs['Factor']
    a=g.math('MULTIPLY',g.smooth(streak,0.46,0.78),g.smooth(cover,0.38,0.68)); a=g.math('MULTIPLY',a,0.75*amount)
    em=g.node('ShaderNodeEmission'); em.inputs['Color'].default_value=(1.0,0.80,0.62,1); em.inputs['Strength'].default_value=A.cirrus_str
    tr=g.node('ShaderNodeBsdfTransparent'); mix=g.node('ShaderNodeMixShader'); g.l.new(a,mix.inputs['Fac']); g.l.new(tr.outputs[0],mix.inputs[1]); g.l.new(em.outputs[0],mix.inputs[2]); g.l.new(mix.outputs[0],out.inputs['Surface'])
    ob.data.materials.append(m); ob.visible_shadow=False; ob.visible_glossy=False; ob.visible_diffuse=False
if A.cirrus>0: cirrus(amount=A.cirrus)

# ---------------- sky + atmosphere ----------------
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; wt=w.node_tree; wt.nodes.clear(); wg=G(wt)
sky=wg.node('ShaderNodeTexSky',sky_type='MULTIPLE_SCATTERING',sun_elevation=math.radians(A.sun_el),sun_rotation=math.radians(A.sun_rot),altitude=1500.0,
            sun_size=math.radians(0.6),sun_intensity=1.0,air_density=1.0,aerosol_density=1.6,ozone_density=1.0)
bg=wg.node('ShaderNodeBackground'); wg.l.new(sky.outputs[0],bg.inputs['Color']); bg.inputs['Strength'].default_value=1.0
wo=wg.node('ShaderNodeOutputWorld'); wg.l.new(bg.outputs[0],wo.inputs['Surface'])
# ---------------- aerial perspective (all materials) ----------------
# Camera-ray-only transmittance T=exp(-k*L*exp(-zmid/H)); in-scatter colour = the physical sky radiance toward the horizon in the view direction.
def add_aerial_perspective(k,Hs=1500.0):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt=m.node_tree; outs=[n for n in nt.nodes if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output]
        if not outs: continue
        o=outs[0]; sock=o.inputs['Surface']
        if not sock.links: continue
        src=sock.links[0].from_socket; g=G(nt)
        lp=g.node('ShaderNodeLightPath'); geo=g.node('ShaderNodeNewGeometry')
        z=g.sep(geo.outputs['Position'])[2]; zm=g.math('MULTIPLY',z,0.5)
        dens=g.math('MULTIPLY',g.math('POWER',2.718281828,g.math('MULTIPLY',g.math('MAXIMUM',zm,-300.0),-1.0/Hs)),k)
        T=g.math('POWER',2.718281828,g.math('MULTIPLY',g.math('MULTIPLY',lp.outputs['Ray Length'],dens),-1.0))
        fac=g.math('MULTIPLY',g.math('SUBTRACT',1.0,T),lp.outputs['Is Camera Ray'])
        inc=geo.outputs['Incoming']; v=g.node('ShaderNodeVectorMath',operation='SCALE'); nt.links.new(inc,v.inputs[0]); v.inputs['Scale'].default_value=-1.0
        sx,sy,sz=g.sep(v.outputs[0]); d=g.comb(sx,sy,g.math('ADD',g.math('MULTIPLY',g.math('MAXIMUM',sz,0.0),0.35),0.02))
        nrm=g.node('ShaderNodeVectorMath',operation='NORMALIZE'); nt.links.new(d,nrm.inputs[0])
        sk=g.node('ShaderNodeTexSky',sky_type='MULTIPLE_SCATTERING',sun_elevation=math.radians(A.sun_el),sun_rotation=math.radians(A.sun_rot),altitude=1500.0,sun_size=math.radians(0.6),sun_intensity=1.0,aerosol_density=1.6)
        sk.inputs[0].hide=False; nt.links.new(nrm.outputs[0],sk.inputs[0])
        em=g.node('ShaderNodeEmission'); nt.links.new(sk.outputs[0],em.inputs['Color']); em.inputs['Strength'].default_value=A.fog_tint
        mix=g.node('ShaderNodeMixShader'); nt.links.new(fac,mix.inputs['Fac']); nt.links.new(src,mix.inputs[1]); nt.links.new(em.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],sock)
if A.haze>0: add_aerial_perspective(A.haze/6000.0)

# ---------------- camera ----------------
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam
cd.lens=A.lens; cd.sensor_width=36; cd.clip_start=0.3; cd.clip_end=60000
cam.location=(A.camx,A.camy,ground_z(A.camx,A.camy)+A.camh); cam.rotation_euler=(math.radians(90+A.pitch),0,math.radians(-A.yaw))

# ---------------- render settings ----------------
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=A.spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; import devices; DEV=devices.select(sc,A.device); print('DEVICE',DEV)
cy.max_bounces=6; cy.diffuse_bounces=3; cy.glossy_bounces=2; cy.volume_bounces=1; cy.transmission_bounces=4; cy.volume_step_rate=1.5; cy.volume_max_steps=256
cy.use_adaptive_sampling=True; cy.adaptive_threshold=0.02
sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=A.exp
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'
import hd; HDC=hd.load_cfg(A.hdcfg) if A.variant else None; sc.view_layers[0].use_pass_z=bool(A.depth)
os.makedirs(os.path.dirname(A.out) or '.',exist_ok=True); sc.render.filepath=A.out
if A.save: bpy.ops.wm.save_as_mainfile(filepath=A.save)
if A.path:
    import json; sc.render.use_persistent_data=True      # keep BVH/scene between frames (big win for sequences)
    P=json.load(open(A.path))['poses']; N=len(P)
    idx=[]
    for tok in A.frames.split(','):
        if '-' in tok: lo,hi=tok.split('-'); idx+=list(range(int(lo),int(hi)+1))
        elif tok: idx.append(int(tok))
    idx=idx or list(range(N)); os.makedirs(A.outdir,exist_ok=True); log=open(os.path.join(A.outdir,'frames_log.jsonl'),'a')
    for k in idx:
        fp=os.path.join(A.outdir,f'frame_{k:04d}.png')
        if os.path.exists(fp) and (not A.depth or os.path.exists(os.path.join(A.outdir,f'depth_{k:04d}.png'))): print('skip',k); continue   # resumable
        p=P[k]; gzv=float(ground_z(p['x'],p['y']))
        cam.location=(p['x'],p['y'],p['z'] if 'z' in p else gzv+p['h']); cam.rotation_euler=(math.radians(90+p['pitch']),0,math.radians(-p['yaw'])); cd.lens=p['lens']
        if A.variant: hd.adjust(cam,p,A.variant,HDC)
        sc.render.filepath=fp; t0=time.time(); bpy.ops.render.render(write_still=True); dt=time.time()-t0
        if A.depth: hd.save_depth(sc,os.path.join(A.outdir,f'depth_{k:04d}.png'),A.variant or 'h1080')
        log.write(json.dumps({'frame':k,'seconds':round(dt,1),'variant':A.variant,'lens_used':round(cd.lens,3),'shift_y':cd.shift_y,'res':A.res,'spp':A.spp,'cam':p})+'\n'); log.flush(); print('FRAME',k,round(dt,1),'s')
else:
    t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER_SECONDS',round(time.time()-t,1))
    