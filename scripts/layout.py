"""Scene layout: places all assets deterministically. Frame: +X right, +Y forward (compass 208 deg), +Z up."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
import assets as AS

EW=np.array([math.sin(math.radians(62)),math.cos(math.radians(62))])      # unit vector pointing compass-WEST in the frame
NS=np.array([math.sin(math.radians(152)),math.cos(math.radians(152))])    # compass-NORTH
CUBIT=0.4572
CAMY=-260.0                         # camera ground position (frame y)
COURT_C=np.array([-104.0,5.0])      # centre of the tabernacle court (frame coords)

def court_to_world(x,y,gz):
    p=COURT_C+EW*x+NS*y; return Vector((p[0],p[1],gz(p[0],p[1])))

def slope_nz(gz,x,y,d=3.0):
    dx=(gz(x+d,y)-gz(x-d,y))/(2*d); dy=(gz(x,y+d)-gz(x,y-d))/(2*d); return 1/math.sqrt(1+dx*dx+dy*dy)

def scatter_objects(sc,coll,mesh,xs,ys,zs,rng,scale,tilt=0.15,sink=0.0,name='o'):
    for i,(x,y,z,s) in enumerate(zip(xs,ys,zs,scale)):
        ob=bpy.data.objects.new(f'{name}{i}',mesh); ob.location=(x,y,z-sink*s); ob.rotation_euler=(rng.normal()*tilt,rng.normal()*tilt,rng.uniform(0,6.283)); ob.scale=(s,s,s); coll.objects.link(ob)

def build_all(sc,gz,quality=1.0):
    rng=np.random.default_rng(2024)
    coll=lambda n: (lambda c:(sc.collection.children.link(c),c)[1])(bpy.data.collections.new(n))
    # ---------- materials
    m_bould=AS.granite_boulder_mat()
    m_bark=AS.principled('bark',(0.10,0.07,0.05,1),0.9)
    m_leaf=AS.leaf_mat('leaf_grey_green',[(0.12,0.15,0.07,1),(0.20,0.22,0.11,1)],0.3)
    m_leaf2=AS.leaf_mat('leaf_olive',[(0.10,0.13,0.05,1),(0.17,0.19,0.07,1)],0.3)
    m_grass=AS.leaf_mat('grass_dry',[(0.42,0.30,0.14,1),(0.62,0.47,0.22,1)],0.5)
    m_acacia=AS.leaf_mat('acacia_leaf',[(0.15,0.17,0.06,1),(0.24,0.25,0.09,1)],0.45)
    m_tent=AS.leaf_mat('goat_hair',[(0.020,0.016,0.014,1),(0.085,0.060,0.042,1)],0.0)
    m_linen=AS.fabric_mat('linen',(0.78,0.74,0.66,1),0.9,weave=1200,var=0.05,sheen=0.5,transl=0.25)
    m_skin=AS.fabric_mat('tabernacle_skins',(0.17,0.05,0.035,1),0.85,weave=300,var=0.25)
    m_wood=AS.principled('acacia_wood',(0.16,0.10,0.06,1),0.8)
    m_bronze=AS.principled('bronze',(0.62,0.30,0.14,1),0.38,Metallic=1.0)
    m_blue=AS.fabric_mat('blue',(0.07,0.10,0.30,1),0.9,weave=900,var=0.1); m_purple=AS.fabric_mat('purple',(0.20,0.05,0.22,1),0.9,weave=900,var=0.1); m_scar=AS.fabric_mat('scarlet',(0.45,0.04,0.03,1),0.9,weave=900,var=0.1)
    # ---------- boulders
    cb=coll('boulders'); var=[AS.new_obj(f'boulder{i}',AS.make_boulder(100+i,4),[m_bould]) for i in range(6)]
    for v in var: v.shade_smooth() if hasattr(v,'shade_smooth') else None
    cob=[AS.new_obj(f'cobble{i}',AS.make_boulder(200+i,2),[m_bould]) for i in range(4)]
    # far talus / wall-foot blocks (visible at scale)
    n=int(2600*quality); xs=rng.uniform(-1500,1500,n*3); ys=rng.uniform(250,1700,n*3); keep=[]
    for x,y in zip(xs,ys):
        z=gz(x,y); nz=slope_nz(gz,x,y,6.0)
        if 8<z<420 and 0.5<nz<0.93: keep.append((x,y,z))
        if len(keep)>=n: break
    for i,(x,y,z) in enumerate(keep):
        s=3+rng.pareto(2.2)*3; s=min(s,16); ob=bpy.data.objects.new(f'tb{i}',var[i%6]); ob.location=(x,y,z-0.3*s); ob.rotation_euler=(rng.normal()*.2,rng.normal()*.2,rng.uniform(0,6.28)); ob.scale=(s,s*rng.uniform(.8,1.2),s*rng.uniform(.6,.9)); cb.objects.link(ob)
    # plain boulders (mid + foreground)
    for (n0,ymin,ymax,smin,smax,mes) in ((int(260*quality),4,150,0.35,2.6,var),(int(420*quality),40,420,0.4,3.2,var),(int(3500*quality),2.5,75,0.06,0.28,cob)):
        for i in range(n0):
            x=rng.uniform(-ymax*0.9-30,ymax*0.9+60) if ymax<200 else rng.uniform(-420,420); y=CAMY+rng.uniform(ymin,ymax)
            if np.hypot(x-COURT_C[0],y-COURT_C[1])<48: continue
            s=smin+(smax-smin)*rng.random()**2.4; z=gz(x,y); ob=bpy.data.objects.new('pb',mes[rng.integers(len(mes))]); ob.location=(x,y,z-0.32*s)
            ob.rotation_euler=(rng.normal()*.15,rng.normal()*.15,rng.uniform(0,6.28)); ob.scale=(s,s*rng.uniform(.8,1.25),s*rng.uniform(.55,.9)); cb.objects.link(ob)
    # ---------- hero foreground: granite blocks + scrub framing the lower corners
    for (x,y,sz) in [(-84,-138,2.6),(-78,-135,1.3),(-90,-142,1.8),(-74,-131,0.9),(-70,-146,0.7),(-96,-130,3.2),(-62,-124,0.8),(-40,-128,0.6)]:
        z=gz(x,y); ob=bpy.data.objects.new('hero_rock',var[int(abs(x*7+y))%6]); ob.location=(x,y,z-0.3*sz); ob.rotation_euler=(rng.normal()*.1,rng.normal()*.1,rng.uniform(0,6.28)); ob.scale=(sz,sz*rng.uniform(.85,1.2),sz*rng.uniform(.6,.85)); cb.objects.link(ob)
    # ---------- scrub
    cs=coll('scrub')
    bushes=[]
    for i in range(5):
        w,l=AS.make_bush(300+i,1.0,nstem=24+i*3); bushes.append((AS.new_obj(f'bw{i}',w,[m_bark]),AS.new_obj(f'bl{i}',l,[m_leaf if i%2 else m_leaf2])))
    retem=[]
    for i in range(3):
        w,l=AS.make_bush(400+i,1.0,nstem=60,leafy=True); retem.append((AS.new_obj(f'rw{i}',w,[m_bark]),AS.new_obj(f'rl{i}',l,[m_leaf2])))
    grass=[AS.new_obj(f'gr{i}',AS.make_grass(500+i,0.6,70),[m_grass]) for i in range(4)]
    ncl=int(240*quality); k=0
    for c in range(ncl):
        cy=CAMY+rng.uniform(4,560); cx=rng.uniform(-1,1)*((cy-CAMY)*0.9+60)
        if np.hypot(cx-COURT_C[0],cy-COURT_C[1])<45: continue
        if slope_nz(gz,cx,cy)<0.9 or gz(cx,cy)>14: continue
        cnt=int(rng.integers(3,16)*max(0.25,1-(cy-CAMY)/700)*quality)+1; rad=rng.uniform(6,28)
        for j in range(cnt):
            x=cx+rng.normal()*rad; y=cy+rng.normal()*rad
            if y<CAMY+3 or np.hypot(x-COURT_C[0],y-COURT_C[1])<42: continue
            kind=rng.random(); s=rng.uniform(0.6,1.9)*(1.4 if cy-CAMY>150 else 1.0); z=gz(x,y)
            pool=bushes if kind<0.55 else (retem if kind<0.8 else None)
            if pool is not None:
                w,l=pool[rng.integers(len(pool))]; rz=rng.uniform(0,6.28)
                for me in (w,l):
                    ob=bpy.data.objects.new('b',me); ob.location=(x,y,z-0.03); ob.rotation_euler=(0,0,rz); ob.scale=(s*rng.uniform(.8,1.3),s*rng.uniform(.8,1.3),s); cs.objects.link(ob)
            else:
                ob=bpy.data.objects.new('g',grass[rng.integers(4)]); ob.location=(x,y,z-0.02); ob.rotation_euler=(0,0,rng.uniform(0,6.28)); sg=s*rng.uniform(.6,1.4); ob.scale=(sg,sg,sg); cs.objects.link(ob)
    # hero scrub in the lower-right corner
    for (x,y,s_,k_) in [(-40,-134,1.7,0),(-34,-131,1.3,1),(-45,-130,1.5,2),(-28,-137,1.1,3),(-52,-132,1.4,1),(-22,-129,1.9,0),(-58,-136,1.2,4)]:
        w,l_=bushes[k_%5]; z=gz(x,y); rz=rng.uniform(0,6.28)
        for me in (w,l_):
            ob=bpy.data.objects.new('hb',me); ob.location=(x,y,z-0.03); ob.rotation_euler=(0,0,rz); ob.scale=(s_,s_,s_); cs.objects.link(ob)
    for (x,y,s_) in [(-37,-137,1.4),(-31,-139,1.1),(-47,-134,1.3),(-25,-133,1.0),(-55,-139,1.2),(-43,-140,1.1)]:
        ob=bpy.data.objects.new('hg',grass[int(abs(x))%4]); ob.location=(x,y,gz(x,y)-0.02); ob.rotation_euler=(0,0,rng.uniform(0,6.28)); ob.scale=(s_,s_,s_); cs.objects.link(ob)
    # ---------- foreground placed by casting rays through the lower part of the frame from real path poses (so it is actually visible)
    import json, os
    if os.path.exists('data/camera_path_sinai.json'):
        P=json.load(open('data/camera_path_sinai.json'))['poses']; fr=np.random.default_rng(77)
        for k in range(30,len(P),14):
            p=P[k]; yaw=math.radians(p['yaw']); pit=math.radians(p['pitch']); cam=np.array([p['x'],p['y'],p['z']])
            f=np.array([math.sin(yaw)*math.cos(pit),math.cos(yaw)*math.cos(pit),math.sin(pit)]); r=np.array([math.cos(yaw),-math.sin(yaw),0.0]); u=np.cross(r,f)
            for _ in range(9):
                sx=fr.uniform(0.04,0.96); sy=fr.uniform(0.74,0.97)
                d=f+r*((sx-0.5)*36.0/p['lens'])+u*(-(sy-0.5)*(36.0*9/16)/p['lens'])
                d/=np.linalg.norm(d); hit=None
                for t in np.arange(6.0,160.0,1.0):
                    q=cam+d*t
                    if q[2]<gz(q[0],q[1]): hit=(q[0],q[1],t); break
                if hit is None or hit[2]<9 or np.hypot(hit[0]-COURT_C[0],hit[1]-COURT_C[1])<30: continue
                x,y,dist=hit; z=gz(x,y); kind=fr.random()
                if kind<0.55:
                    sz=float(np.clip(0.06*dist*fr.uniform(0.35,1.0),0.25,3.2)); ob=bpy.data.objects.new('fg_rock',var[int(fr.integers(6))]); ob.location=(x,y,z-0.3*sz)
                    ob.rotation_euler=(fr.normal()*.1,fr.normal()*.1,fr.uniform(0,6.28)); ob.scale=(sz,sz*fr.uniform(.85,1.2),sz*fr.uniform(.6,.85)); cb.objects.link(ob)
                elif kind<0.85:
                    s_=float(np.clip(0.035*dist*fr.uniform(0.6,1.2),0.7,2.2)); w,l_=bushes[int(fr.integers(5))]
                    for me in (w,l_):
                        ob=bpy.data.objects.new('fg_bush',me); ob.location=(x,y,z-0.03); ob.rotation_euler=(0,0,fr.uniform(0,6.28)); ob.scale=(s_,s_,s_); cs.objects.link(ob)
                else:
                    s_=float(np.clip(0.04*dist,0.8,2.4)); ob=bpy.data.objects.new('fg_grass',grass[int(fr.integers(4))]); ob.location=(x,y,z-0.02); ob.rotation_euler=(0,0,fr.uniform(0,6.28)); ob.scale=(s_,s_,s_); cs.objects.link(ob)
    # near-field grass tufts (foreground richness)
    for i in range(int(900*quality)):
        x=rng.uniform(-60,70); y=CAMY+rng.uniform(3,70); z=gz(x,y); ob=bpy.data.objects.new('gn',grass[rng.integers(4)]); ob.location=(x,y,z-0.02); ob.rotation_euler=(0,0,rng.uniform(0,6.28)); sg=rng.uniform(.5,1.2); ob.scale=(sg,sg,sg); cs.objects.link(ob)
    # acacia trees (umbrella thorn)
    ca=coll('acacia'); ac=[]
    for i in range(2):
        w,l=AS.make_acacia(600+i,5.5); ac.append((AS.new_obj(f'aw{i}',w,[m_bark]),AS.new_obj(f'al{i}',l,[m_acacia])))
    for i,(x,y,s) in enumerate([(-34,CAMY+62,1.0),(-95,CAMY+150,1.25),(130,CAMY+120,0.9),(-175,CAMY+330,1.3),(185,CAMY+210,1.1),(-60,CAMY+360,1.4),(300,CAMY+330,1.2)]):
        w,l=ac[i%2]; z=gz(x,y); rz=rng.uniform(0,6.28)
        for me in (w,l):
            ob=bpy.data.objects.new('ac',me); ob.location=(x,y,z-0.1); ob.rotation_euler=(0,0,rz); ob.scale=(s,s,s); ca.objects.link(ob)
    # ---------- tabernacle court
    ct=coll('tabernacle'); L=100*CUBIT; W=50*CUBIT; Hh=5*CUBIT; ang=math.atan2(EW[1],EW[0])
    zc=float(np.mean([gz(*(COURT_C+EW*a+NS*b)) for a in (-L/2,L/2) for b in (-W/2,W/2)]))
    def gzc(x,y): p=COURT_C+EW*x+NS*y; return gz(p[0],p[1])
    def W3(x,y,z): p=COURT_C+EW*x+NS*y; return (p[0],p[1],z)
    # posts + hangings (bmesh in world coords)
    bmH=bmesh.new(); bmP=bmesh.new(); bmB=bmesh.new()
    def side(p0,p1,n):
        pts=[p0+(p1-p0)*i/n for i in range(n+1)]
        # hangings: pleated linen between posts, sagging slightly
        seg=18; prev=None
        for i in range(n):
            a=pts[i]; b=pts[i+1]
            col=[]
            for s in range(seg+1):
                t=s/seg; q=a+(b-a)*t; sag=0.06*math.sin(math.pi*t); d=(b-a)/np.linalg.norm(b-a); nrm=np.array([-d[1],d[0]])
                fold=0.025*math.sin(t*math.pi*6)
                qq=q+nrm*(fold+0.0); g=gzc(qq[0],qq[1]) if False else None
                p=COURT_C+EW*qq[0]+NS*qq[1]; gz0=gz(p[0],p[1])
                col.append((bmH.verts.new((p[0],p[1],gz0+0.12-0.0)),bmH.verts.new((p[0],p[1],gz0+Hh-sag))))
            for s in range(seg): bmH.faces.new((col[s][0],col[s+1][0],col[s+1][1],col[s][1]))
        for q in pts:
            p=COURT_C+EW*q[0]+NS*q[1]; g0=gz(p[0],p[1])
            for k in range(8):
                a0=2*math.pi*k/8; a1=2*math.pi*(k+1)/8; r=0.055
                v=[bmP.verts.new((p[0]+r*math.cos(a),p[1]+r*math.sin(a),zz)) for (a,zz) in ((a0,g0),(a1,g0),(a1,g0+Hh+0.22),(a0,g0+Hh+0.22))]; bmP.faces.new(v)
            # silver-capped rod / bronze socket
    gate_half=10*CUBIT
    side(np.array([-L/2,-W/2]),np.array([L/2,-W/2]),20); side(np.array([-L/2,W/2]),np.array([L/2,W/2]),20); side(np.array([L/2,-W/2]),np.array([L/2,W/2]),10)
    side(np.array([-L/2,-W/2]),np.array([-L/2,-gate_half]),2); side(np.array([-L/2,gate_half]),np.array([-L/2,W/2]),2)
    me_h=AS.new_obj('court_linen',bmH,[m_linen]); me_p=AS.new_obj('court_posts',bmP,[m_wood]); AS.link(sc,'court_linen',me_h,coll=ct); AS.link(sc,'court_posts',me_p,coll=ct)
    # gate screen: blue / purple / scarlet bands (20 cubits wide, 5 high)
    bmG=[bmesh.new() for _ in range(3)]
    for k in range(3):
        for s in range(12):
            y0=-gate_half+(2*gate_half)*(k*12+s)/36; y1=-gate_half+(2*gate_half)*(k*12+s+1)/36
            pa=COURT_C+EW*(-L/2)+NS*y0; pb=COURT_C+EW*(-L/2)+NS*y1; ga=gz(*pa); gb=gz(*pb); f=0.03*math.sin(s*2.1+k)
            vs=[bmG[k].verts.new((pa[0],pa[1],ga+0.12)),bmG[k].verts.new((pb[0],pb[1],gb+0.12)),bmG[k].verts.new((pb[0],pb[1],gb+Hh)),bmG[k].verts.new((pa[0],pa[1],ga+Hh))]; bmG[k].faces.new(vs)
    for k,mm in enumerate((m_blue,m_purple,m_scar)): AS.link(sc,f'gate{k}',AS.new_obj(f'gate{k}',bmG[k],[mm]),coll=ct)
    # the Tent: 30 x 10 cubits, 10 high; skins pleated over the boards
    bmT=bmesh.new(); TL=30*CUBIT; TW=10*CUBIT; TH=10*CUBIT; x0=L/2-TL-2.5
    sect=[(-TW/2-0.30,0.55),(-TW/2-0.18,TH*0.55),(-TW/2+0.12,TH*0.95),(-TW*0.25,TH+0.28),(0,TH+0.34),(TW*0.25,TH+0.28),(TW/2-0.12,TH*0.95),(TW/2+0.18,TH*0.55),(TW/2+0.30,0.55)]
    nseg=int(TL/0.6); rows=[]
    zt=gzc(x0+TL/2,0)
    for i in range(nseg+1):
        x=x0+TL*i/nseg; drape=-0.10*abs(math.sin(i*math.pi/2.0))
        rows.append([bmT.verts.new((*W3(x,y,0)[:2],zt+z+(drape if z>TH*0.9 else 0))) for (y,z) in sect])
    for i in range(nseg):
        for j in range(len(sect)-1): bmT.faces.new((rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]))
    AS.link(sc,'tent',AS.new_obj('tent',bmT,[m_skin]),coll=ct)
    # tent entrance curtain (east face)
    bmE=bmesh.new(); xs_=x0-0.02
    q=[bmE.verts.new((*W3(xs_,y,0)[:2],zt+z)) for (y,z) in ((-TW/2,0.55),(TW/2,0.55),(TW/2,TH),(-TW/2,TH))]; bmE.faces.new(q)
    AS.link(sc,'tent_front',AS.new_obj('tent_front',bmE,[m_purple]),coll=ct)
    # bronze altar with four horns + laver
    bmA=bmesh.new(); ax=-L/2+9.5; aw=5*CUBIT; ah=3*CUBIT
    cen=W3(ax,0,0); gA=gzc(ax,0)
    bmesh.ops.create_cube(bmA,size=1.0); 
    for v in bmA.verts: v.co=Vector((v.co.x*aw,v.co.y*aw,v.co.z*ah+ah/2))
    for sx in (-1,1):
        for sy in (-1,1):
            r=bmesh.ops.create_cone(bmA,cap_ends=True,segments=8,radius1=0.12,radius2=0.02,depth=0.34,matrix=Matrix.Translation((sx*aw/2,sy*aw/2,ah+0.14)))
    me_a=AS.new_obj('altar',bmA,[m_bronze]); ob=AS.link(sc,'altar',me_a,loc=(cen[0],cen[1],gA),rot=(0,0,ang),coll=ct)
    bmL=bmesh.new(); bmesh.ops.create_cone(bmL,cap_ends=True,segments=24,radius1=0.7,radius2=0.8,depth=0.9,matrix=Matrix.Translation((0,0,0.45))); lc=W3(-L/2+22,0,0)
    AS.link(sc,'laver',AS.new_obj('laver',bmL,[m_bronze]),loc=(lc[0],lc[1],gzc(-L/2+22,0)),coll=ct)
    # ---------- Israelite encampment (goat-hair tents), laid out in rows around the court
    ctn=coll('camp'); tents=[AS.new_obj(f'tent{i}',AS.make_goat_tent(700+i),[m_tent]) for i in range(5)]
    cnt=0
    for ri in range(-75,75):
        for ci in range(-75,75):
            lx=ci*12.5+rng.normal()*1.8; ly=ri*9.5+rng.normal()*1.5
            if abs(lx)<62 and abs(ly)<38: continue          # sacred space around the Tabernacle
            p=COURT_C+EW*lx+NS*ly
            if p[1]<CAMY+190: continue
            d=math.hypot(lx,ly)
            if rng.random()>math.exp(-(d/520.0)**2)*0.97: continue
            z=gz(p[0],p[1])
            if z>10 or slope_nz(gz,p[0],p[1],4)<0.975: continue
            # camp 'streets' & clan blocks
            if (ci%10)==0 or (ri%8)==0: continue
            ob=bpy.data.objects.new('t',tents[rng.integers(5)]); ob.location=(p[0],p[1],z-0.05); ob.rotation_euler=(0,0,ang+rng.normal()*0.1+(math.pi/2 if rng.random()<0.15 else 0)); s=rng.uniform(.62,.82); ob.scale=(s,s,s*0.9); ctn.objects.link(ob); cnt+=1
    print('tents',cnt)
