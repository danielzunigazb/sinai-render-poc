"""K1 — garden kit (Creation family): deterministic procedural valley with a meandering river, rounded hills and far mountains
(no spiky ridgelines: low-pass fractal only, rounded by a soft max), lush meadow material, water, lush tree crowns."""
import math, numpy as np, bpy
from core import scene as S
from kits.judean_limestone import fractal
from core.scene import G
import assets as AS
def river_x(y): return 40*np.sin(y/180.0)+18*np.sin(y/67.0+1.0)
def _valley(X,Y,seed,step):
    d=np.abs(X-river_x(Y)); ch=-1.4*np.clip(1-(d/8.0)**2,0,1)                                    # channel below water level 0
    bank=0.55*np.clip((d-7)/25,0,1)**0.7+0.8*np.clip((d-60)/150,0,1)                                                           # meadow ~1.3 m above water
    hills=70*np.clip((d-140)/600,0,1)**1.6
    f=fractal(X.shape,step,60,1500,3.2,seed)*np.clip((d-30)/200,0,1)*9
    return ch+bank+hills+f
def build_terrain(seed=11,near=700,near_step=2.0,far=14000,far_step=70.0):
    us=np.arange(-near,near+near_step,near_step,dtype=np.float32); vs=np.arange(-near,near*1.6+near_step,near_step,dtype=np.float32)
    X,Y=np.meshgrid(us,vs); H=_valley(X,Y,seed,near_step).astype(np.float32)
    uf=np.arange(-far,far+far_step,far_step,dtype=np.float32); vf=np.arange(-far*0.5,far*1.3+far_step,far_step,dtype=np.float32)
    Xf,Yf=np.meshgrid(uf,vf); r=np.hypot(Xf*0.8,np.maximum(Yf,0)*0.55+np.minimum(Yf,0)*1.2)
    base=_valley(Xf,Yf,seed,far_step)
    m=fractal(Xf.shape,far_step,800,9000,3.4,seed+1); mts=np.clip((r-2500)/7000,0,1)**1.3*(700+380*m)
    dome=2300*np.exp(-(((Xf-1500)/2600)**2+((Yf-11500)/2300)**2))                                  # the high snowy dome at the head of the valley (Hermon-like)
    Hf=(base+np.maximum(mts,0)+dome).astype(np.float32)
    return (us,vs,H),(uf,vf,Hf)
def meadow_mat(snow=1700.0):
    m=bpy.data.materials.new('meadow'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    g=G(nt); out=g.node('ShaderNodeOutputMaterial'); geo=g.node('ShaderNodeNewGeometry'); P=geo.outputs['Position']; N=geo.outputs['Normal']
    px,py,pz=g.sep(P); nz=g.sep(N)[2]
    n1=g.noise(g.mapping(P,(0.02,0.02,0.02)),1,6,0.6).outputs['Factor']
    grass=g.ramp(n1,[(0.3,(0.09,0.17,0.03,1)),(0.55,(0.17,0.29,0.06,1)),(0.8,(0.32,0.40,0.11,1))])
    fine=g.noise(g.mapping(P,(0.8,0.8,0.8)),1,4,0.6).outputs['Factor']
    grass=g.mixc(g.math('MULTIPLY',fine,0.25),grass,(0.06,0.11,0.02,1))
    fl=g.voro(g.mapping(P,(1.6,1.6,1.6)),1.0,'F1'); fm=g.math('MULTIPLY',g.math('SUBTRACT',1.0,g.smooth(fl.outputs['Distance'],0.0,0.09)),
                                                                  g.smooth(g.noise(g.mapping(P,(0.03,0.03,0.03),loc=(3,7,0)),1,3,0.5).outputs['Factor'],0.60,0.68))
    grass=g.mixc(fm,grass,g.ramp(g.noise(g.mapping(P,(0.5,0.5,0.5),loc=(1,1,1)),1,2,0.5).outputs['Factor'],[(0.4,(0.85,0.75,0.25,1)),(0.6,(0.85,0.85,0.80,1))]))
    rock=g.ramp(g.noise(g.mapping(P,(0.1,0.1,0.1)),1,5,0.6).outputs['Factor'],[(0.3,(0.20,0.19,0.17,1)),(0.7,(0.38,0.36,0.32,1))])
    steep=g.math('SUBTRACT',1.0,g.smooth(nz,0.62,0.85)); col=g.mixc(steep,grass,rock)
    mud=g.math('SUBTRACT',1.0,g.smooth(pz,0.05,0.35)); col=g.mixc(mud,col,(0.10,0.08,0.05,1))
    sn=g.smooth(g.math('ADD',pz,g.math('MULTIPLY',g.noise(g.mapping(P,(0.004,0.004,0.004)),1,4,0.6).outputs['Factor'],300)),snow,snow+250)
    col=g.mixc(g.math('MULTIPLY',sn,g.smooth(nz,0.45,0.7)),col,(0.85,0.87,0.90,1))
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.35,Distance=0.05,Height=g.noise(g.mapping(P,(3,3,3)),1,4,0.6).outputs['Factor'])
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=col,Roughness=0.85); g.l.new(bump.outputs[0],b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value=0.3
    g.l.new(b.outputs[0],out.inputs['Surface']); return m
def water_mat():
    m=bpy.data.materials.new('river'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(0.015,0.035,0.035,1); b.inputs['Roughness'].default_value=0.03; b.inputs['Specular IOR Level'].default_value=0.6
    nt=m.node_tree; tx=nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value=0.6; tx.inputs['Detail'].default_value=6
    mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Scale'].default_value=(1.0,0.25,1.0); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],tx.inputs[0])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.12; bp.inputs['Distance'].default_value=0.02; nt.links.new(tx.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
