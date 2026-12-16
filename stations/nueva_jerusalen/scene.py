"""Station 10 — La Nueva Jerusalén (Rev 21:10-23 "the city lieth foursquare... the wall of it was of jasper... the twelve gates were
twelve pearls... the street of the city was pure gold, as it were transparent glass... the glory of God did lighten it"; Rev 22:1-2
"a pure river of water of life, clear as crystal... on either side of the river, was there the tree of life"; Rev 4:6 "a sea of glass").
Family: Eternity (K4). No terrain DEM: an endless sea of glass, the square wall with three pearl gates on the near side, the golden
city rising in tiers to the central light, the crystal river leaving the middle gate toward the camera, trees of life along it."""
import os, sys, math, numpy as np, bmesh, bpy
from mathutils import Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
from core import scene as S
from kits import jerusalem as J, judean_limestone as K3, sky as K4
import assets as AS
def mat(name,col,metal=0.0,rough=0.3,trans=0.0,emit=None,ior=1.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=col; b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=ior
    if emit: b.inputs['Emission Color'].default_value=emit[0]; b.inputs['Emission Strength'].default_value=emit[1]
    return m

def import_sculta_gate(x, y):
    """Place the gate authored at z=0 and facing -Y; Blender converts GLB axes on import."""
    path = os.path.join(HERE, 'sculta', 'puerta.glb')
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    imported = set(bpy.context.scene.objects) - before
    if sum(obj.type == 'MESH' for obj in imported) != 3:
        raise RuntimeError(f'Sculta gate must contain three mesh parts: {path}')
    for obj in imported:
        if obj.parent not in imported:
            obj.location.x += x
            obj.location.y += y

def build(sc,A):
    A=dict(A); rng=np.random.default_rng(3)
    gz=lambda x,y: 0.0
    m_sea=mat('sea_of_glass',(0.03,0.04,0.05,1),0.0,float(A.get('sea_roughness',0.01)),0.0)
    m_jasper=mat('jasper',(0.62,0.74,0.66,1),0.0,0.18,0.35,emit=((0.70,0.85,0.75,1),float(A.get('jasper_glow',0.35))))
    m_pearl=mat('pearl',(0.95,0.93,0.90,1),0.0,0.25,0.0,emit=((1.0,0.97,0.92,1),float(A.get('pearl_glow',2.0))))
    m_gold=mat('gold_glass',(0.92,0.58,0.18,1),float(A.get('gold_metallic',1.0)),float(A.get('gold_roughness',0.18)),0.0,emit=((1.0,0.68,0.30,1),float(A.get('gold_glow',0.8))))
    m_river=mat('water_of_life',(0.70,0.90,1.0,1),0.0,0.02,0.0,emit=((0.75,0.92,1.0,1),float(A.get('river_glow',1.2))))
    sb=bmesh.new(); J.box(sb,(0,2000,-0.5),(40000,40000,1.0)); J.link_bm(sc,'sea',sb,m_sea)
    # the wall: square, 1800 m side, near face at y=600; gates (pearl) at x=-600,0,600 on the near face, others on the sides
    S0=600.0; L=1800.0; H=float(A.get('wall_h',80)); T=14.0; cx,cy=0.0,S0+L/2
    wb=bmesh.new(); gb=bmesh.new(); gw=60.0; gh=58.0
    def face(p0,p1,gates):
        (x0,y0),(x1,y1)=p0,p1; n=int(math.hypot(x1-x0,y1-y0)/10); a=math.atan2(y1-y0,x1-x0)
        for i in range(n):
            t=(i+0.5)/n; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t; seg=math.hypot(x1-x0,y1-y0)/n
            gd=min([math.hypot(x-gx,y-gy) for gx,gy in gates] or [1e9])
            if gd<gw/2: J.box(wb,(x,y,gh+(H-gh)/2),(seg+0.05,T,H-gh),a)
            else: J.box(wb,(x,y,H/2),(seg+0.05,T,H),a)
        for gx,gy in gates:
            if gx == cx and gy == S0:
                continue  # only the centre gate uses the Sculta model
            for s in (-1,1): J.box(gb,(gx+math.cos(a)*s*(gw/2+5),gy+math.sin(a)*s*(gw/2+5),(H+14)/2),(10,T+6,H+14),a)
            J.box(gb,(gx,gy,gh+3),(gw+2,T+4,6),a)
    c=[(cx-L/2,S0),(cx+L/2,S0),(cx+L/2,S0+L),(cx-L/2,S0+L)]
    for k in range(4):
        p0,p1=c[k],c[(k+1)%4]; gates=[(p0[0]+(p1[0]-p0[0])*f,p0[1]+(p1[1]-p0[1])*f) for f in (1/6,1/2,5/6)]; face(p0,p1,gates)
    J.link_bm(sc,'jasper_wall',wb,m_jasper); J.link_bm(sc,'pearl_gates',gb,m_pearl)
    import_sculta_gate(cx, S0)
    # the city of gold: tiers of towers rising to the centre; the street of gold through the middle gate
    tb=bmesh.new()
    for i in range(int(A.get('towers',1400))):
        x=cx+rng.uniform(-L/2+40,L/2-40); y=cy+rng.uniform(-L/2+40,L/2-40)
        if abs(x-cx)<40 and y<cy: continue
        r=max(abs(x-cx),abs(y-cy))/(L/2); h=40+(1-r)**2.2*float(A.get('peak',600))*rng.uniform(0.6,1.0)
        w=rng.uniform(18,40); J.box(tb,(x,y,h/2),(w,w*rng.uniform(0.7,1.3),h))
    J.link_bm(sc,'city_gold',tb,m_gold)
    st=bmesh.new(); J.box(st,(cx,(S0+cy)/2,0.3),(70,cy-S0,0.6)); J.link_bm(sc,'street',st,m_gold)
    # the river of the water of life from the throne, through the middle gate, across the sea toward the camera
    rb=bmesh.new(); J.box(rb,(cx,(cy-200+(-400))/2,0.12),(26,(cy-200)-(-400),0.25)); J.link_bm(sc,'river',rb,m_river)
    # trees of life on either side (Rev 22:2), lush crowns with fruit
    m_bark=AS.principled('bark_l',(0.12,0.09,0.06,1),0.9); crown=K3.crown_mat('crown_life',(0.05,0.13,0.03,1),(0.18,0.32,0.07,1))
    leaf=AS.leaf_mat('leaf_life',[(0.06,0.15,0.03,1),(0.20,0.34,0.08,1)],0.4); trees=[]
    for i in range(3):
        w,l,cr=K3.make_olive(4000+i,rng.uniform(7,9)); trees.append([AS.new_obj(f'lw{i}',w,[m_bark]),AS.new_obj(f'll{i}',l,[leaf]),AS.new_obj(f'lc{i}',cr,[crown])])
    fr=AS.principled('fruit_life',(0.85,0.30,0.05,1),0.4,**{}) ; fb=bmesh.new()
    for _ in range(160):
        a=rng.uniform(0,6.3); r=rng.uniform(1.5,3.5); bmesh.ops.create_uvsphere(fb,u_segments=6,v_segments=4,radius=0.12,matrix=Matrix.Translation((r*math.cos(a),r*math.sin(a),rng.uniform(4,7))))
    fme=AS.new_obj('fruit_l',fb,[fr]); col=bpy.data.collections.new('trees'); sc.collection.children.link(col)
    for y in np.arange(-380,S0-30,16.0):
        for s in (-1,1):
            x=cx+s*rng.uniform(22,30); k=rng.integers(3); sz=rng.uniform(1.0,1.3); rz=rng.uniform(0,6.3)
            for me in trees[k]+[fme]: ob=bpy.data.objects.new('t',me); ob.location=(x,y,0); ob.rotation_euler=(0,0,rz); ob.scale=(sz,sz,sz); col.objects.link(ob)
    # the glory of God lightens it: a great light over the centre, a luminous volume around the summit of the city
    J.point_light(sc,'glory',(cx,cy,float(A.get('peak',600))+250),float(A.get('glory',8.0e8)),(1.0,0.92,0.78),size=120.0)
    lb=bmesh.new(); bmesh.ops.create_uvsphere(lb,u_segments=32,v_segments=16,radius=45.0,matrix=Matrix.Translation((cx,cy,float(A.get('peak',600))+40)))
    J.link_bm(sc,'the_light',lb,J.emissive_mat('the_light',(1.0,0.93,0.80,1),float(A.get('light',60.0))))
    S.world(sc,A); S.aerial_perspective(A)
    return dict(gz=gz,A=A)
