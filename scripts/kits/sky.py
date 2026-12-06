"""K4 — sky kit (Eternity family): procedural volumetric cloud deck with gaps, and a descending column of light."""
import math, bpy
def _ss(g,x,e0,e1):
    """smoothstep with socket-valued edges (MapRange SMOOTHSTEP)."""
    mr=g.node('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); mr.clamp=True
    for i,v in ((0,x),(1,e0),(2,e1)):
        if isinstance(v,(int,float)): mr.inputs[i].default_value=v
        else: g.l.new(v,mr.inputs[i])
    mr.inputs[3].default_value=0.0; mr.inputs[4].default_value=1.0; return mr.outputs[0]
from core.scene import G
from core import scene as S
def cloud_deck(name,cx,cy,z0,thick,size,density=0.04,coverage=0.52,scale=1/900.0,seed=0.0,color=(0.95,0.95,0.97,1),shadows=True,hole=None):
    """Horizontal broken cloud layer in a box size x size x thick: density = coverage-thresholded fBm (world coords), flat-ish base,
    billowing tops; optional `hole`=(x,y,r) clears a round opening (the sky opening above the light)."""
    bpy.ops.mesh.primitive_cube_add(size=2.0,location=(cx,cy,z0+thick/2)); ob=bpy.context.active_object; ob.name=name; ob.scale=(size/2,size/2,thick/2)
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt); out=g.node('ShaderNodeOutputMaterial')
    tc=g.node('ShaderNodeTexCoord'); P=tc.outputs['Object']; W=g.node('ShaderNodeNewGeometry').outputs['Position']
    wx,wy,wz=g.sep(W); h=g.math('MULTIPLY',g.math('ADD',g.sep(P)[2],1.0),0.5)
    big=g.noise(g.mapping(W,(scale,scale,scale*2.5),loc=(seed,2*seed,0)),1,6,0.55,0.5).outputs['Factor']
    det=g.noise(g.mapping(W,(scale*6,scale*6,scale*9),loc=(3,seed,1)),1,6,0.6,0.8).outputs['Factor']
    n=g.math('ADD',big,g.math('MULTIPLY',g.math('SUBTRACT',det,0.5),0.35))
    top=g.math('SUBTRACT',1.0,_ss(g,h,g.math('MULTIPLY',g.math('SUBTRACT',n,coverage-0.25),1.6),g.math('ADD',g.math('MULTIPLY',g.math('SUBTRACT',n,coverage-0.25),1.6),0.25)))
    cov=g.smooth(n,coverage,coverage+0.12)
    dens=g.math('MULTIPLY',g.math('MULTIPLY',cov,top),g.smooth(h,0.0,0.12))
    if hole:
        hx,hy,hr=hole; d=g.math('POWER',g.math('ADD',g.math('POWER',g.math('SUBTRACT',wx,hx),2.0),g.math('POWER',g.math('SUBTRACT',wy,hy),2.0)),0.5)
        dens=g.math('MULTIPLY',dens,g.smooth(g.math('SUBTRACT',d,g.math('MULTIPLY',det,hr*0.5)),hr*0.6,hr*1.1))
    pv=g.node('ShaderNodeVolumePrincipled'); g.set(pv,Color=color,Density=g.math('MULTIPLY',dens,density),Anisotropy=0.55)
    pv.inputs['Absorption Color'].default_value=(0.0,0.0,0.0,1)
    g.l.new(pv.outputs[0],out.inputs['Volume']); ob.data.materials.append(m); ob.visible_shadow=shadows; m['no_aerial']=1
    return ob
def light_column(name,x,y,z0,height,width,strength,col=(1.0,0.90,0.70,1),density=0.25):
    """A column of light (emissive, low-scattering volume) descending from the opening in the clouds."""
    ob=S.volume_column(name,x,y,z0,height,width,density,color=(1.0,0.97,0.9,1),absorb=(0.02,0.02,0.02,1),shear=0.0,emit=(col,strength,1.0),base=0.02,seed=61)
    return ob
