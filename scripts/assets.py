"""Procedural assets (no external files): granite boulders, Sinai scrub, acacia, tabernacle court, goat-hair tents. Deterministic (seeded)."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix, noise
from nodes import G

def new_obj(name,bm,mats=()):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    return me
def link(sc,name,me,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),coll=None):
    ob=bpy.data.objects.new(name,me); ob.location=loc; ob.rotation_euler=rot; ob.scale=scale; (coll or sc.collection).objects.link(ob); return ob

# ------------------------------------------------------------ materials
def principled(name,col,rough=0.8,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=col; b.inputs['Roughness'].default_value=rough
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m
def granite_boulder_mat():
    m=bpy.data.materials.new('boulder'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt)
    out=g.node('ShaderNodeOutputMaterial'); geo=g.node('ShaderNodeNewGeometry'); P=geo.outputs['Position']; nz=g.sep(geo.outputs['Normal'])[2]
    n1=g.noise(g.mapping(P,(0.9,0.9,0.9)),1,6,0.6,0.5).outputs['Factor']; n2=g.noise(g.mapping(P,(5,5,5)),1,5,0.65).outputs['Factor']
    base=g.ramp(n1,[(0.3,(0.27,0.115,0.075,1)),(0.5,(0.40,0.20,0.13,1)),(0.7,(0.58,0.36,0.26,1))])
    sp=g.ramp(n2,[(0.45,(0,0,0,1)),(0.75,(1,1,1,1))])      # mineral speckle (feldspar/quartz/biotite)
    col=g.mixc(g.math('MULTIPLY',g.sep(sp)[0],0.35),base,(0.82,0.70,0.60,1))
    st=g.noise(g.mapping(P,(0.5,0.5,0.07)),1,5,0.6).outputs['Factor']
    var=g.math('MULTIPLY',g.sep(g.ramp(st,[(0.5,(0,0,0,1)),(0.7,(1,1,1,1))]))[0],0.7)
    col=g.mixc(var,col,(0.06,0.033,0.025,1))
    dust=g.math('MULTIPLY',g.smooth(nz,0.55,0.95),0.65); col=g.mixc(dust,col,(0.66,0.50,0.35,1))
    h=g.math('ADD',n2,g.noise(g.mapping(P,(22,22,22)),1,3).outputs['Factor'])
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.6,Distance=0.03,Height=h)
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=col,Roughness=0.88); g.l.new(bump.outputs[0],b.inputs['Normal']); g.l.new(b.outputs[0],out.inputs['Surface']); return m
def leaf_mat(name,cols,transl=0.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt)
    out=g.node('ShaderNodeOutputMaterial'); oi=g.node('ShaderNodeObjectInfo'); rnd=oi.outputs['Random']
    col=g.ramp(rnd,[(0.0,cols[0]),(1.0,cols[1])])
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=col,Roughness=0.6); b.inputs['Specular IOR Level'].default_value=0.2
    t=g.node('ShaderNodeBsdfTranslucent'); g.l.new(col,t.inputs['Color'])
    mix=g.node('ShaderNodeMixShader'); mix.inputs['Fac'].default_value=transl; g.l.new(b.outputs[0],mix.inputs[1]); g.l.new(t.outputs[0],mix.inputs[2]); g.l.new(mix.outputs[0],out.inputs['Surface']); return m
def fabric_mat(name,col,rough=0.95,weave=900.0,var=0.15,sheen=0.0,transl=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=G(nt)
    out=g.node('ShaderNodeOutputMaterial'); tc=g.node('ShaderNodeTexCoord'); P=tc.outputs['Object']
    n=g.noise(g.mapping(P,(0.6,0.6,0.6)),1,5,0.6).outputs['Factor']
    c=g.mixc(g.math('MULTIPLY',g.math('SUBTRACT',n,0.5),var*2),col,(col[0]*1.6,col[1]*1.6,col[2]*1.6,1))
    wv=g.node('ShaderNodeTexBrick'); wv.inputs['Scale'].default_value=0
    h=g.noise(g.mapping(P,(weave,weave*0.3,weave)),1,1,0.5).outputs['Factor']
    bump=g.node('ShaderNodeBump'); g.set(bump,Strength=0.35,Distance=0.002,Height=h)
    b=g.node('ShaderNodeBsdfPrincipled'); g.set(b,Base_Color=c,Roughness=rough); g.l.new(bump.outputs[0],b.inputs['Normal'])
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if transl>0:
        t=g.node('ShaderNodeBsdfTranslucent'); g.l.new(c,t.inputs['Color']); mix=g.node('ShaderNodeMixShader'); mix.inputs['Fac'].default_value=transl
        g.l.new(b.outputs[0],mix.inputs[1]); g.l.new(t.outputs[0],mix.inputs[2]); g.l.new(mix.outputs[0],out.inputs['Surface'])
    else: g.l.new(b.outputs[0],out.inputs['Surface'])
    return m

# ------------------------------------------------------------ boulders
def make_boulder(seed,subdiv=4):
    rng=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=subdiv,radius=1.0)
    planes=[]
    for _ in range(rng.integers(7,13)):
        v=rng.normal(size=3); v/=np.linalg.norm(v); planes.append((Vector(v),rng.uniform(0.55,0.82)))
    asp=Vector((rng.uniform(0.9,1.5),rng.uniform(0.8,1.3),rng.uniform(0.55,0.95)))
    for v in bm.verts:
        p=v.co.copy()
        for n,d in planes:
            t=p.dot(n)-d
            if t>0: p-=n*t*0.92
        p=p*(1+0.10*noise.fractal(p*1.7+Vector((seed,0,0)),0.6,2.0,4)) 
        v.co=Vector((p.x*asp.x,p.y*asp.y,p.z*asp.z))
    bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=0.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=0.35,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    # sink the base so boulders sit in the ground
    bm.normal_update()
    return bm

# ------------------------------------------------------------ scrub
def _tube(bm,pts,r0,r1,sides=4):
    rings=[]
    for i,p in enumerate(pts):
        t=i/(len(pts)-1); r=r0+(r1-r0)*t
        tan=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); a=tan.cross(Vector((0.3,0.7,0.2))).normalized(); b=tan.cross(a).normalized()
        rings.append([bm.verts.new(p+(a*math.cos(2*math.pi*k/sides)+b*math.sin(2*math.pi*k/sides))*r) for k in range(sides)])
    for i in range(len(rings)-1):
        for k in range(sides): bm.faces.new((rings[i][k],rings[i][(k+1)%sides],rings[i+1][(k+1)%sides],rings[i+1][k]))
def _leaf(bm,c,dirv,size,up=Vector((0,0,1)),w=0.45):
    d=dirv.normalized(); s=d.cross(up if abs(d.dot(up))<0.9 else Vector((1,0,0))).normalized()
    v=[bm.verts.new(c),bm.verts.new(c+d*size*0.5+s*size*w*0.5),bm.verts.new(c+d*size),bm.verts.new(c+d*size*0.5-s*size*w*0.5)]
    bm.faces.new(v)
def make_bush(seed,height=1.0,nstem=26,leafy=True):
    rng=np.random.default_rng(seed); wood=bmesh.new(); leaf=bmesh.new()
    for _ in range(nstem):
        a=rng.uniform(0,2*math.pi); spread=rng.uniform(0.15,0.75); d=Vector((math.cos(a)*spread,math.sin(a)*spread,1.0)).normalized()
        L=height*rng.uniform(0.55,1.1); pts=[Vector((0,0,0))]; p=Vector((0,0,0)); dd=d.copy()
        for k in range(5):
            dd=(dd+Vector(rng.normal(size=3))*0.22+Vector((0,0,-0.04))).normalized(); p=p+dd*L/5; pts.append(p.copy())
        _tube(wood,pts,0.006*height,0.0015*height,3)
        if leafy:
            for k in range(2,6):
                for _ in range(rng.integers(4,8)):
                    base=pts[k]+Vector(rng.normal(size=3))*0.02*height; dv=Vector(rng.normal(size=3))+Vector((0,0,0.3))
                    _leaf(leaf,base,dv,rng.uniform(0.05,0.10)*height)
    return wood,leaf
def make_grass(seed,height=0.5,blades=60):
    rng=np.random.default_rng(seed); bm=bmesh.new()
    for _ in range(blades):
        a=rng.uniform(0,2*math.pi); r=rng.uniform(0,0.05*height); base=Vector((math.cos(a)*r,math.sin(a)*r,0)); lean=Vector((math.cos(a),math.sin(a),0))*rng.uniform(0.15,0.6)
        L=height*rng.uniform(0.5,1.1); pts=[base+Vector((0,0,0)),base+lean*0.15*L+Vector((0,0,0.35*L)),base+lean*0.5*L+Vector((0,0,0.7*L)),base+lean*0.95*L+Vector((0,0,0.9*L))]
        w=0.006*height+0.002
        s=Vector((-math.sin(a),math.cos(a),0)); vs=[]
        for i,p in enumerate(pts):
            t=i/3; ww=w*(1-t)**0.8
            vs.append((bm.verts.new(p-s*ww),bm.verts.new(p+s*ww)))
        for i in range(3): bm.faces.new((vs[i][0],vs[i][1],vs[i+1][1],vs[i+1][0]))
    return bm
def make_acacia(seed,h=5.5):
    rng=np.random.default_rng(seed); wood=bmesh.new(); leaf=bmesh.new()
    # forked trunk
    trunk=[Vector((0,0,0)),Vector((0.15,0.05,h*0.3)),Vector((0.1,0.1,h*0.55))]
    _tube(wood,trunk,0.22,0.12,6)
    tips=[]
    for k in range(rng.integers(3,5)):
        a=rng.uniform(0,2*math.pi); pts=[trunk[-1],trunk[-1]+Vector((math.cos(a)*h*0.15,math.sin(a)*h*0.15,h*0.12)),trunk[-1]+Vector((math.cos(a)*h*0.45,math.sin(a)*h*0.45,h*0.22))]
        _tube(wood,pts,0.10,0.04,5); tips.append(pts[-1])
        for j in range(3):
            a2=a+rng.normal()*0.6; sp=[pts[-1],pts[-1]+Vector((math.cos(a2)*h*0.18,math.sin(a2)*h*0.18,h*0.04)),pts[-1]+Vector((math.cos(a2)*h*0.38,math.sin(a2)*h*0.38,h*0.07))]
            _tube(wood,sp,0.03,0.01,4); tips.append(sp[-1]); tips.append(sp[1])
    # flat umbrella canopy: leaf clusters on an oblate shell above the tips
    for _ in range(5200):
        t=tips[rng.integers(len(tips))]; off=Vector((rng.normal(),rng.normal(),abs(rng.normal())*0.35))*Vector((h*0.20,h*0.20,h*0.09))
        _leaf(leaf,t+off+Vector((0,0,h*0.05)),Vector(rng.normal(size=3))+Vector((0,0,0.2)),rng.uniform(0.10,0.18),w=0.5)
    return wood,leaf

# ------------------------------------------------------------ tents
def make_goat_tent(seed):
    rng=np.random.default_rng(seed); bm=bmesh.new(); L=rng.uniform(4.5,7.5); W=rng.uniform(2.6,3.8); Hm=rng.uniform(1.9,2.5); Hs=Hm*0.45
    # rectangular goat-hair tent: low walls, ridge poles at 2 points, sagging roof
    def V(x,y,z): return bm.verts.new((x,y,z))
    ring=[V(-L/2,-W/2,0),V(L/2,-W/2,0),V(L/2,W/2,0),V(-L/2,W/2,0)]
    eave=[V(-L/2,-W/2,Hs*0.9),V(L/2,-W/2,Hs*0.9),V(L/2,W/2,Hs*0.9),V(-L/2,W/2,Hs*0.9)]
    ridge=[V(-L*0.32,0,Hm),V(-L*0.05,0,Hm*0.78),V(L*0.28,0,Hm)]; ridge2=[V(L/2,0,Hs*1.15),V(-L/2,0,Hs*1.15)]
    for i in range(4):
        j=(i+1)%4; bm.faces.new((ring[i],ring[j],eave[j],eave[i]))
    bm.faces.new((eave[0],eave[1],ridge[2],ridge[1],ridge[0])) if False else None
    # roof as two sloped sheets
    f=bm.faces.new; 
    f((eave[0],eave[1],ridge[2],ridge[1],ridge[0]))
    f((eave[3],ridge[0],ridge[1],ridge[2],eave[2]))
    f((eave[0],ridge[0],eave[3])); f((eave[1],eave[2],ridge[2]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    return bm
