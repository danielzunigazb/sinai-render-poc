"""Small helpers for building Cycles node graphs from Python."""
import bpy
class G:
    def __init__(s,nt): s.nt=nt; s.n=nt.nodes; s.l=nt.links
    def node(s,t,loc=(0,0),**kw):
        x=s.n.new(t); x.location=loc
        for k,v in kw.items(): setattr(x,k,v)
        return x
    def link(s,a,b):
        s.l.new(a,b)
    def inp(s,node,name,val):
        sock=node.inputs[name]
        if isinstance(val,bpy.types.NodeSocket): s.l.new(val,sock)
        else: sock.default_value=val
    def set(s,node,**vals):
        for k,v in vals.items(): s.inp(node,k.replace('_',' '),v)
        return node
    def noise(s,vec=None,scale=1,detail=4,rough=0.5,dist=0.0,**kw):
        n=s.node('ShaderNodeTexNoise',noise_dimensions='3D',**kw); s.set(n,Scale=scale,Detail=detail,Roughness=rough,Distortion=dist)
        if vec is not None: s.l.new(vec,n.inputs['Vector'])
        return n
    def voro(s,vec,scale,feature='F1',rnd=1.0):
        n=s.node('ShaderNodeTexVoronoi',voronoi_dimensions='3D',feature=feature); s.set(n,Scale=scale,Randomness=rnd); s.l.new(vec,n.inputs['Vector']); return n
    def mapping(s,vec,scale=(1,1,1),loc=(0,0,0),rot=(0,0,0)):
        m=s.node('ShaderNodeMapping'); m.inputs['Scale'].default_value=scale; m.inputs['Location'].default_value=loc; m.inputs['Rotation'].default_value=rot; s.l.new(vec,m.inputs['Vector']); return m.outputs[0]
    def ramp(s,fac,stops,interp='LINEAR'):
        r=s.node('ShaderNodeValToRGB'); r.color_ramp.interpolation=interp
        e=r.color_ramp.elements
        while len(e)>len(stops): e.remove(e[-1])
        while len(e)<len(stops): e.new(0.5)
        for el,(p,c) in zip(e,stops): el.position=p; el.color=c
        s.l.new(fac,r.inputs['Fac']); return r.outputs['Color']
    def mixc(s,fac,a,b):
        m=s.node('ShaderNodeMix',data_type='RGBA')
        for nm,v in (('Factor_Float',fac),('A_Color',a),('B_Color',b)):
            sock=next(i for i in m.inputs if i.identifier==nm)
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,sock)
            else: sock.default_value=v
        return next(o for o in m.outputs if o.identifier=='Result_Color')
    def mixf(s,fac,a,b):
        m=s.node('ShaderNodeMix',data_type='FLOAT')
        for nm,v in (('Factor_Float',fac),('A_Float',a),('B_Float',b)):
            sock=next(i for i in m.inputs if i.identifier==nm)
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,sock)
            else: sock.default_value=v
        return next(o for o in m.outputs if o.identifier=='Result_Float')
    def math(s,op,a,b=None,clamp=False):
        m=s.node('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,m.inputs[i])
            else: m.inputs[i].default_value=v
        return m.outputs[0]
    def sep(s,vec):
        n=s.node('ShaderNodeSeparateXYZ'); s.l.new(vec,n.inputs[0]); return n.outputs
    def smooth(s,x,lo,hi):
        t=s.math('SUBTRACT',x,lo); t=s.math('DIVIDE',t,hi-lo,clamp=True)
        t2=s.math('MULTIPLY',t,t); return s.math('MULTIPLY',t2,s.math('SUBTRACT',3.0,s.math('MULTIPLY',t,2.0)))
    def comb(s,a,b,c):
        n=s.node('ShaderNodeCombineXYZ')
        for i,v in enumerate((a,b,c)):
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
