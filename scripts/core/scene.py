"""COREL Cinematic — reusable scene infrastructure shared by every environment (all families).
Refactored from sinai_v1/scripts/scene_build.py (frozen) into functions: heightfield terrain, ground sampling, physical sky,
aerial perspective baked into materials, volumetric columns (smoke / cloud pillars), camera posing, render settings, frame output.
Conventions (all environments): +X right, +Y forward (env-specific compass), +Z up, metres, degrees."""
import bpy, numpy as np, math, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..'))   # repo scripts/ (nodes.G, assets, layout)
from nodes import G

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene

# ------------------------------------------------------------------ terrain
def heightfield_mesh(sc,name,us,vs,H,zoff=0.0):
    ny,nx=H.shape; X,Y=np.meshgrid(us,vs); V=np.stack([X,Y,H+zoff],-1).reshape(-1,3).astype(np.float32)
    idx=np.arange(ny*nx).reshape(ny,nx); F=np.stack([idx[:-1,:-1].ravel(),idx[:-1,1:].ravel(),idx[1:,1:].ravel(),idx[1:,:-1].ravel()],1)
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start',np.arange(len(F))*4); me.polygons.foreach_set('loop_total',np.full(len(F),4)); me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); return ob
def load_npz(path):
    d=np.load(path); return d['us'],d['vs'],d['H']
def ground_sampler(us,vs,H):
    def gz(x,y):
        i=np.clip((np.asarray(x)-us[0])/(us[1]-us[0]),0,len(us)-1.001); j=np.clip((np.asarray(y)-vs[0])/(vs[1]-vs[0]),0,len(vs)-1.001)
        i0=i.astype(int); j0=j.astype(int); fx=i-i0; fy=j-j0
        return float(H[j0,i0]*(1-fx)*(1-fy)+H[j0,i0+1]*fx*(1-fy)+H[j0+1,i0]*(1-fx)*fy+H[j0+1,i0+1]*fx*fy)
    return gz

# ------------------------------------------------------------------ sky + aerial perspective
def sky_node(g,A):
    return g.node('ShaderNodeTexSky',sky_type='MULTIPLE_SCATTERING',sun_elevation=math.radians(A['sun_el']),sun_rotation=math.radians(A['sun_rot']),
                  altitude=A.get('altitude',1500.0),sun_size=math.radians(A.get('sun_size',0.6)),sun_intensity=1.0,air_density=A.get('air',1.0),aerosol_density=A.get('aerosol',1.6),ozone_density=1.0)
def world(sc,A):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; wt=w.node_tree; wt.nodes.clear(); wg=G(wt)
    sky=sky_node(wg,A); bg=wg.node('ShaderNodeBackground'); wg.l.new(sky.outputs[0],bg.inputs['Color']); bg.inputs['Strength'].default_value=1.0
    wo=wg.node('ShaderNodeOutputWorld'); wg.l.new(bg.outputs[0],wo.inputs['Surface'])
def aerial_perspective(A):
    """Camera-ray-only transmittance T=exp(-k L exp(-zmid/Hs)); in-scatter = physical sky radiance toward the horizon. (sinai_v1 lesson: a world volume costs >4 min/frame)"""
    k=A['haze']/6000.0; Hs=A.get('haze_h',1500.0)
    if k<=0: return
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('no_aerial'): continue
        nt=m.node_tree; outs=[n for n in nt.nodes if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output]
        if not outs or not outs[0].inputs['Surface'].links: continue
        sock=outs[0].inputs['Surface']; src=sock.links[0].from_socket; g=G(nt)
        lp=g.node('ShaderNodeLightPath'); geo=g.node('ShaderNodeNewGeometry')
        zm=g.math('MULTIPLY',g.math('SUBTRACT',g.sep(geo.outputs['Position'])[2],A.get('haze_z0',0.0)),0.5)
        dens=g.math('MULTIPLY',g.math('POWER',2.718281828,g.math('MULTIPLY',g.math('MAXIMUM',zm,-300.0),-1.0/Hs)),k)
        T=g.math('POWER',2.718281828,g.math('MULTIPLY',g.math('MULTIPLY',lp.outputs['Ray Length'],dens),-1.0))
        fac=g.math('MULTIPLY',g.math('SUBTRACT',1.0,T),lp.outputs['Is Camera Ray'])
        v=g.node('ShaderNodeVectorMath',operation='SCALE'); nt.links.new(geo.outputs['Incoming'],v.inputs[0]); v.inputs['Scale'].default_value=-1.0
        sx,sy,sz=g.sep(v.outputs[0]); d=g.comb(sx,sy,g.math('ADD',g.math('MULTIPLY',g.math('MAXIMUM',sz,0.0),0.35),0.02))
        nrm=g.node('ShaderNodeVectorMath',operation='NORMALIZE'); nt.links.new(d,nrm.inputs[0])
        sk=sky_node(g,A); sk.inputs[0].hide=False; nt.links.new(nrm.outputs[0],sk.inputs[0])
        em=g.node('ShaderNodeEmission'); nt.links.new(sk.outputs[0],em.inputs['Color']); em.inputs['Strength'].default_value=A.get('fog_tint',0.9)
        mix=g.node('ShaderNodeMixShader'); nt.links.new(fac,mix.inputs['Fac']); nt.links.new(src,mix.inputs[1]); nt.links.new(em.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],sock)

# ------------------------------------------------------------------ volumetric column (sacrifice smoke, Sinai smoke, pillar of cloud)
def volume_column(name,x,y,z0,height,width,density,color=(0.40,0.34,0.30,1),absorb=(0.30,0.22,0.17,1),shear=0.30,emit=None,seed=0.0,base=0.10):
    bpy.ops.mesh.primitive_cube_add(size=2.0,location=(x,y,z0+height/2)); ob=bpy.context.active_object; ob.name=name; ob.scale=(width,width,height/2)
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial')
    tc=g.node('ShaderNodeTexCoord'); x0,y0,z=g.sep(tc.outputs['Object']); h=g.math('MULTIPLY',g.math('ADD',z,1.0),0.5)
    xs=g.math('SUBTRACT',x0,g.math('MULTIPLY',g.math('MULTIPLY',h,h),shear)); P=g.comb(xs,y0,z)
    r=g.math('POWER',g.math('ADD',g.math('MULTIPLY',xs,xs),g.math('MULTIPLY',y0,y0)),0.5)
    warp=g.noise(g.mapping(P,(1.8,1.8,1.2),loc=(5+seed,3,0)),1,5,0.6,0.6).outputs['Factor']
    r2=g.math('ADD',r,g.math('MULTIPLY',g.math('SUBTRACT',warp,0.5),0.8))
    R=g.math('ADD',0.15,g.math('MULTIPLY',g.math('POWER',h,0.7),0.34))
    body=g.smooth(g.math('SUBTRACT',R,r2),0.0,0.35)
    vf=g.math('MULTIPLY',g.smooth(h,0.0,base),g.math('SUBTRACT',1.0,g.smooth(h,0.70,1.0)))
    det=g.noise(g.mapping(P,(2.6,2.6,2.0),loc=(1,7+seed,2)),1,9,0.66,1.8).outputs['Factor']; detm=g.smooth(det,0.38,0.70)
    dens=g.math('MULTIPLY',g.math('MULTIPLY',body,vf),g.math('ADD',g.math('MULTIPLY',detm,1.3),0.05))
    pv=g.node('ShaderNodeVolumePrincipled'); g.set(pv,Color=color,Density=g.math('MULTIPLY',dens,density),Anisotropy=0.35)
    pv.inputs['Absorption Color'].default_value=absorb
    if emit:   # fire glow at the base of the column (Ex 19:18 'descended upon it in fire'; altar fire)
        lowf=g.math('MULTIPLY',g.math('SUBTRACT',1.0,g.smooth(h,0.0,emit[2])),dens)
        g.set(pv,Emission_Strength=g.math('MULTIPLY',lowf,emit[1])); pv.inputs['Emission Color'].default_value=emit[0]
    g.l.new(pv.outputs[0],out.inputs['Volume']); ob.data.materials.append(m); ob.visible_shadow=False; m['no_aerial']=1
    return ob

# ------------------------------------------------------------------ camera + render
def camera(sc):
    cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam
    cd.sensor_width=36; cd.clip_start=0.2; cd.clip_end=60000; return cam
def set_pose(sc,cam,pose,gz):
    """pose: x,y,h (above ground) or z (absolute), yaw, pitch, lens, roll(optional), exp(optional)."""
    z=pose['z'] if 'z' in pose else gz(pose['x'],pose['y'])+pose['h']
    cam.location=(pose['x'],pose['y'],z); cam.rotation_euler=(math.radians(90+pose['pitch']),math.radians(pose.get('roll',0.0)),math.radians(-pose['yaw']))
    cam.data.lens=pose['lens']
    if 'exp' in pose: sc.view_settings.exposure=pose['exp']
def render_settings(sc,res,spp,exp,threshold=0.02,depth=True):
    RX,RY=res; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
    cy.max_bounces=6; cy.diffuse_bounces=3; cy.glossy_bounces=2; cy.volume_bounces=1; cy.transmission_bounces=4; cy.volume_step_rate=1.5; cy.volume_max_steps=256
    cy.use_adaptive_sampling=True; cy.adaptive_threshold=threshold; cy.seed=0; cy.use_animated_seed=False
    sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=exp
    sc.view_layers[0].use_pass_z=depth
def render_frame(sc,png,depth_path=None):
    """Render once; save the display-referred PNG (16-bit) and, optionally, the depth pass as float16 .npz (metres; sky=inf)."""
    bpy.ops.render.render(write_still=False); img=bpy.data.images['Render Result']
    s=sc.render.image_settings; s.media_type='IMAGE'; s.file_format='PNG'; s.color_depth='16'; s.color_mode='RGB'; img.save_render(png,scene=sc)
    if depth_path:
        import OpenEXR, numpy as np
        tmp=png+'.tmp.exr'; s.media_type='MULTI_LAYER_IMAGE'; s.file_format='OPEN_EXR_MULTILAYER'; s.color_depth='16'; img.save_render(tmp,scene=sc)
        s.media_type='IMAGE'; s.file_format='PNG'; s.color_depth='16'
        with OpenEXR.File(tmp) as f:
            Z=[np.asarray(c.pixels,np.float32) for p in f.parts for k,c in p.channels.items() if k.endswith('Depth.Z')][0]
        np.savez_compressed(depth_path,Z=np.minimum(Z,6.0e4).astype(np.float16)); os.remove(tmp)
