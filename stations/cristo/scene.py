"""Station 7 — Cristo: the cross and the empty tomb (John 19:17-20, 41-42; 20:1 "when it was yet dark").
Family: Jerusalem through time, epoch 4 (c. AD 30). Same DEM/frame. Golgotha: a rocky knoll outside the western wall; the garden
with the rock-hewn tomb, its stone rolled away; beyond, the walled city (now spread over the western hill) with lamplit windows and
Herod's temple on the summit. First light: sun just below the eastern horizon, behind the empty crosses (production renders 7 at night)."""
import os, sys, math, numpy as np, bmesh, bpy
from mathutils import Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path.insert(0,os.path.join(ROOT,'scripts'))
from core import scene as S
from kits import jerusalem as J, judean_limestone as K3
import assets as AS
sys.path.insert(0,os.path.join(ROOT,'stations')); from sion.scene import CITY, inside
from templo.scene import MOUNT, in_mount
WEST=[(-40,-120),(-80,-330),(-330,-300),(-370,-60),(-320,110),(-80,60),(-55,100)]      # the upper city on the western hill (Josephus' first wall)
GOLG=(-415.0,110.0); TOMB=(-447.0,60.0)
def in_west(x,y): return inside(x,y,WEST+[WEST[0]])
def city_ad30(sc,gz,rng,A,lamp_strength=6.0,n_low=360,n_up=520,hole=lambda x,y:False):
    """The first-century city: walls (incl. the western hill), houses (windows emissive), Herod's temple. Shared by stations 7-8."""
    m_wall=J.ashlar_mat('city_wall',(0.60,0.55,0.47,1),course=0.8,block=1.6,weather=0.6)
    m_fine=J.ashlar_mat('herod_ashlar',(0.80,0.76,0.66,1),course=1.0,block=3.0,weather=0.2)
    m_lamp=J.emissive_mat('lamp_window',(1.0,0.62,0.30,1),lamp_strength)
    mats=dict(wall=J.plaster_mat('house_stone',(0.64,0.59,0.50,1)),roof=J.plaster_mat('roof_clay',(0.48,0.41,0.33,1)),dark=m_lamp)
    J.town(sc,gz,lambda r:(r.uniform(-60,190),r.uniform(-520,-110)),n_low,rng,mats,keep=lambda x,y: inside(x,y) and not hole(x,y))
    J.town(sc,gz,lambda r:(r.uniform(-370,-40),r.uniform(-330,100)),n_up,rng,mats,keep=lambda x,y: in_west(x,y) and not hole(x,y))
    bm=bmesh.new(); bmt=bmesh.new()
    for poly in (CITY,MOUNT,WEST): J.wall(bm,gz,poly,9.0,3.0,tower_every=40,tower=(8,8,6),bmt=bmt)
    J.link_bm(sc,'walls',bm,m_wall); J.link_bm(sc,'towers',bmt,m_wall)
    # Herod's temple: enlarged platform with porticoes, the sanctuary (100 cubits high, white and gold) facing east
    px,py,pw,pd=10.0,10.0,140.0,170.0; zs=[gz(px+dx,py+dy) for dx in np.linspace(-pw/2,pw/2,7) for dy in np.linspace(-pd/2,pd/2,7)]; zp=max(zs)+1.0
    tb=bmesh.new(); J.box(tb,(px,py,zp-15),(pw,pd,30))
    for (x,y,sx,sy) in ((px,py+pd/2-4.4,pw-0.8,8),(px,py-pd/2+4.4,pw-0.8,8),(px-pw/2+4.4,py,8,pd-17.6),(px+pw/2-4.4,py,8,pd-17.6)): J.box(tb,(x,y,zp+5),(sx,sy,10))   # inset 0.4 m: coplanar faces render black in Cycles
    J.box(tb,(px-10,py,zp+3),(70,50,6)); J.box(tb,(px-15,py,zp+20),(40,14,40)); J.box(tb,(px+8,py,zp+25),(8,30,50)); J.box(tb,(px-40,py+pd/2+12,zp+10),(40,30,40))  # courts, sanctuary, porch, Antonia
    J.link_bm(sc,'herod_temple',tb,m_fine)
    return dict(zp=zp,px=px,py=py,m_fine=m_fine)
def build(sc,A):
    A={**A,'focus':(-420.0,60.0),'radius':650.0}
    keep=lambda x,y: inside(x,y) or in_mount(x,y) or in_west(x,y) or math.hypot(x-GOLG[0],y-GOLG[1])<28 or (-500<x<-440 and 55<y<85)
    gz0,nz,rng,M=J.landscape(sc,A,keepout=keep,trees=260,shrubs=6000,stones=2000,season='spring',grass_box=(-500,-440,45,100,9000))
    gz=gz0
    city_ad30(sc,gz,rng,A,float(A.get('lamps',6.0)))
    # Golgotha: a bare rocky knoll; three empty crosses
    m_rock=K3.limestone_mat('golgotha_rock',(0.30,0.28,0.25,1)); kn=AS.new_obj('knoll',AS.make_boulder(77,3),[m_rock])
    ob=bpy.data.objects.new('knoll',kn); zg=gz(*GOLG); vz=max(v.co.z for v in kn.vertices); ob.location=(GOLG[0],GOLG[1],zg+7.0-13*vz); ob.scale=(24,20,13); ob.rotation_euler=(0,0,0.4); sc.collection.objects.link(ob)
    m_wood=AS.principled('cross_wood',(0.16,0.11,0.07,1),0.85); cb=bmesh.new(); top=zg+6.4
    for k,(dy,h) in enumerate(((-7.0,3.8),(0.0,4.6),(7.0,3.8))):
        x,y=GOLG[0]+(0.8 if k!=1 else 0),GOLG[1]+dy*0.55; J.box(cb,(x,y,top-1+h/2),(0.28,0.28,h+1)); J.box(cb,(x,y,top+h-0.85),(0.24,2.2,0.24))
    J.link_bm(sc,'crosses',cb,m_wood)
    # the garden tomb: a rock face with a hewn door; the rolling stone moved aside (Mark 16:4); faint light of the first morning inside
    tx,ty=TOMB; zt=gz(tx,ty); rf=AS.new_obj('rockface',AS.make_boulder(78,3),[m_rock]); o=bpy.data.objects.new('rockface',rf)
    o.location=(tx+6,ty,zt-1.0); o.scale=(7,14,6.5); o.rotation_euler=(0,0,0.15); sc.collection.objects.link(o)
    dk=bmesh.new(); J.box(dk,(tx-0.3,ty,zt+1.0),(3.2,1.3,2.0)); J.link_bm(sc,'tomb_door',dk,AS.principled('tomb_dark',(0.01,0.009,0.008,1),0.95))
    st=bmesh.new(); bmesh.ops.create_cone(st,cap_ends=True,segments=36,radius1=1.25,radius2=1.25,depth=0.45,matrix=Matrix.Translation((tx-1.3,ty+2.6,zt+1.2))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(0.25,4,'X'))
    J.link_bm(sc,'rolling_stone',st,K3.limestone_mat('stone_disc',(0.52,0.49,0.43,1)))
    J.point_light(sc,'tomb_glow',(tx+0.8,ty,zt+1.2),float(A.get('tomb_glow',40.0)),(1.0,0.85,0.65),size=0.5)
    # garden: olive trees framing the foreground
    rng2=np.random.default_rng(31); m_bark=AS.principled('ob2',(0.13,0.11,0.09,1),0.9); m_cr=K3.crown_mat('oc2'); m_lf=AS.leaf_mat('ol2',[(0.16,0.18,0.12,1),(0.30,0.32,0.22,1)],0.25)
    def sight(x,y):          # keep the view from the camera path to the crosses and to the tomb clear
        for (ax,ay),(bx,by) in (((-485,72),GOLG),((-460,73),GOLG),((-485,72),TOMB)):
            dx,dy=bx-ax,by-ay; t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
            if t<0.97 and math.hypot(x-(ax+t*dx),y-(ay+t*dy))<6+10*t: return True
        return False
    ol=[]
    for i in range(3):
        w,l,cr=K3.make_olive(2200+i,rng2.uniform(4.5,6.0)); ol.append([AS.new_obj(f'gw{i}',w,[m_bark]),AS.new_obj(f'gl{i}',l,[m_lf]),AS.new_obj(f'gc{i}',cr,[m_cr])])
    for i in range(60):
        x=rng2.uniform(-560,-440); y=rng2.uniform(0,160)
        if (abs(y-73)<14 and x<-425) or sight(x,y) or math.hypot(x-tx,y-ty)<12 or math.hypot(x-GOLG[0],y-GOLG[1])<30: continue
        s=rng2.uniform(0.9,1.3); rz=rng2.uniform(0,6.3)
        for me in ol[i%3]:
            ob=bpy.data.objects.new('g',me); ob.location=(x,y,gz(x,y)-0.15); ob.rotation_euler=(0,0,rz); ob.scale=(s,s,s); sc.collection.objects.link(ob)
    J.finish(sc,A)
    return dict(gz=gz,A=A,anchors=dict(golgotha=list(GOLG),tomb=list(TOMB)))
