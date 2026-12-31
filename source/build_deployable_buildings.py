"""Original fictional Vanguard expansion vehicles. Art assets only, exterior geometry.
Reusable atlas, moving assemblies, BLEND, GLB and lightweight viewer buffers.
"""
import os,sys,math,bpy,numpy as np,struct,base64,json
from mathutils import Vector
from math import sin,cos,pi
here=os.path.dirname(__file__)
# Shared approved art pipeline and geometry helpers, no old model rebuild.
exec(open(os.path.join(here,'build_helicopter.py')).read().split('# Continuous angular airframe')[0])
role=sys.argv[sys.argv.index('--role')+1]
name='vanguard-'+role
motion=[];tracked=[];track_config=None
def mark():return set(bpy.data.objects)
def moving(old,n,p,axis,clip,rate=1,mode='spin',travel=0):
 parts=sorted([o for o in set(bpy.data.objects)-old if o.type=='MESH'],key=lambda o:o.name)
 assert parts,n
 motion.append(dict(parts=parts,name=n,pivot=p,axis=axis,clip=clip,rate=rate,mode=mode,travel=travel))
def delta(x,y,z,s,size=.3):
 pts=[(-size,.66*size),(size,.66*size),(0,-size)]
 for a,b in zip(pts,pts[1:]+pts[:1]):line('Cream faction delta',(x+a[0],y,z+a[1]),(x+b[0],y,z+b[1]),size*.11,14)
def sidepanel(x,y,z,dx,dz,s,k=1):
 B('Beveled service panel',(x,y,z),(dx,.065,dz),k,.045)
 for xx in (x-dx*.36,x+dx*.36):
  for zz in (z-dz*.32,z+dz*.32):C('Flush fastener',(xx,y+s*.042,zz),.027,.017,2,'Y',8,.003)
def vent(x,y,z,s,dx=.46,dz=.32):
 B('Recessed ventilation',(x,y,z),(dx,.08,dz),7,.025)
 for i in range(5):B('Vent louver',(x,y+s*.049,z-dz*.36+i*dz*.18),(dx*.80,.022,.023),2,.004)
def stripe_panel(x,y,z,s,w=.68,h=.35):
 pts=[(x-w/2,y,z-h/2),(x+w/2-.23,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2+.23,y,z+h/2)]
 prism('Burnt orange identification',pts,(0,s*.012,0),4,.005)
def windshield(rs,segments=(0,),sides=True):
 verts=sum([ring(*r) for r in rs],[])
 for j in segments:
  for i in ((2,3,4) if sides else (3,)):
   ps=[verts[j*8+i],verts[j*8+(i+1)%8],verts[(j+1)*8+(i+1)%8],verts[(j+1)*8+i]]
   n=(ps[1]-ps[0]).cross(ps[2]-ps[0]).normalized();c=sum(ps,Vector())/4
   if n.dot(Vector((0,c.y,1)))<0:n=-n
   plate('Canopy gasket',ps,n,7,.94,.022);plate('Smoked glass',ps,n,12,.82,.045)
def cab(x,yw,z0,z1,length):
 # A steep forward windshield and short sloped bonnet, centered.
 rs=[(x-length/2,yw*.77,z0,z0+.44),(x-length*.28,yw,z0,z1-.45),(x+length*.02,yw,z0,z1),(x+length*.47,yw,z0,z1)]
 shell('Armored operator cab',rs,1,.05);windshield(rs,(1,))
 # Front lamps, bumper and side doors.
 for s in (-1,1):
  B('Cab front light',(x-length/2-.025,s*yw*.48,z0+.25),(.08,.27,.12),14,.025)
  B('Cab side door',(x+length*.21,s*yw*1.012,z0+.53),(.47,.07,.69),5,.035)
  B('Cab side window',(x+length*.18,s*yw*1.02,z1-.33),(.47,.045,.36),12,.035)
  B('Mirror arm',(x-length*.13,s*(yw+.13),z1-.38),(.10,.31,.06),2,.014)
  B('Cab side mirror',(x-length*.13,s*(yw+.25),z1-.38),(.12,.10,.24),7,.025)
 B('Armored bumper',(x-length/2-.09,0,z0+.08),(.20,yw*1.87,.22),7,.045)
def wheelset(xs,y,r,z,tirew=.43):
 for s in (-1,1):
  for j,x in enumerate(xs):
   p=(x,s*y,z);old=mark();C('Tire',p,r,tirew,3,'Y',28,.035)
   for k in range(20):
    a=2*pi*k/20;B('Tire tread',(x+cos(a)*(r-.017),s*y,z+sin(a)*(r-.017)),(.12,tirew*.94,.065),3,.008,(0,pi/2-a,0))
   C('Metal rim',(x,s*(y+tirew*.52),z),r*.64,.045,2,'Y',24)
   C('Armored hub',(x,s*(y+tirew*.59),z),r*.34,.06,5,'Y',16)
   for k in range(6):
    a=k*pi/3;C('Rim lug',(x+r*.48*cos(a),s*(y+tirew*.61),z+r*.48*sin(a)),r*.06,.023,2,'Y',8,.002)
   moving(old,'Wheel_%s_%02d'%('L' if s<0 else 'R',j),p,(0,1,0),'Drive',-1/r)
def tracks(L,R,Z,Y,w=.58,road=.44):
 global track_config
 Nlinks=round((4*L+2*pi*R)/.23);pitch=(4*L+2*pi*R)/Nlinks
 track_config=dict(L=L,R=R,Z=Z,Y=Y,links=Nlinks,pitch=pitch,perimeter=4*L+2*pi*R)
 for s in (-1,1):
  for i,x in enumerate(np.linspace(-L,L,7)):
   p=(float(x),s*Y,Z if i in (0,6) else Z-.07);old=mark();r=R*.79 if i in (0,6) else road
   C('Road wheel',p,r,w*.71,3,'Y',24);C('Road rim',(p[0],s*(Y+w*.42),p[2]),r*.79,.055,2,'Y',20);C('Road hub',(p[0],s*(Y+w*.49),p[2]),r*.40,.065,5,'Y',16)
   for k in range(6):a=k*pi/3;C('Wheel bolt',(p[0]+r*.57*cos(a),s*(Y+w*.52),p[2]+r*.57*sin(a)),.03,.024,2,'Y',8,.002)
   moving(old,'Road_%s_%02d'%('L' if s<0 else 'R',i),p,(0,1,0),'Drive',-1/r)
 old=mark();B('Track shoe',(0,0,0),(pitch*.97,w,.105),7,.012);B('Raised track pad',(0,0,0),(pitch*.54,w+.018,.129),2,.008)
 return [o for o in set(bpy.data.objects)-old if o.type=='MESH']
def trackpose(d,s,t):
 L,R,Z,Y,P=t['L'],t['R'],t['Z'],t['Y'],t['perimeter'];d%=P
 if d<2*L:return (-L+d,s*Y,Z-R),0.
 d-=2*L
 if d<pi*R:a=-pi/2+d/R;return (L+R*cos(a),s*Y,Z+R*sin(a)),-d/R
 d-=pi*R
 if d<2*L:return (L-d,s*Y,Z+R),-pi
 d-=2*L;a=pi/2+d/R
 return (-L+R*cos(a),s*Y,Z+R*sin(a)),-pi-d/R
def dish(x,z,r):
 # visible exterior scanning dish with curved parabolic surface facing up/front
 C('Dish bearing',(x,0,z),.23,.14,7)
 old=mark();p=(x,0,z+.19);B('Dish gimbal',p,(.36,.40,.26),5,.035)
 vs=[];seg=24
 for rr in (0,.25,.5,.75,1):
  for j in range(seg):
   a=2*pi*j/seg;vs.append((x+rr*r*cos(a),rr*r*sin(a),z+.34+rr*rr*r*.28+rr*r*cos(a)*.32))
 faces=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(4) for j in range(seg)]
 o=mesh('Concave communication dish',vs,faces,M[14],0);sol=o.modifiers.new('Dish skin','SOLIDIFY');sol.thickness=.035;fix_normals(o)
 line('Dish support',(x,0,z+.36),(x-.19,0,z+.80),.042,2);ell('Feed cap',(x-.19,0,z+.8),(.09,.09,.11),M[7])
 moving(old,'DishYaw',p,(0,0,1),'DishScan',.7)
def aerial(x,y,z,h=.8):
 C('Antenna seat',(x,y,z),.085,.14,7);line('Whip aerial',(x,y,z+.08),(x,y,z+h),.018,2);C('Aerial cap',(x,y,z+h),.033,.06,4)
def rear_open_shell(n,rs,k=1,b=.04):
 # Same angular shell, with an open aft face for a real visible access opening.
 vs=sum([ring(*r) for r in rs],[])
 faces=[tuple(range(7,-1,-1))]+[(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(len(rs)-1) for i in range(8)]
 o=mesh(n,vs,faces,M[k],b);fix_normals(o)
 so=o.modifiers.new('Armored shell thickness','SOLIDIFY');so.thickness=.045;so.offset=-1
 return o,vs
def ramp(x,w,z,h,clip='RampOpen'):
 old=mark();B('Rear access ramp',(x,0,z+h/2),(.14,w,h),5,.035)
 for s in (-1,1):B('Ramp orange edge',(x+.079,s*w*.42,z+h/2),(.014,.064,h*.84),4,.005)
 for k in range(5):B('Ramp rib',(x-.077,0,z+h*(k+1)/6),(.025,w*.88,.06),2,.005)
 # Final stop is calibrated once merged, from the actual mesh and wheel contact plane.
 moving(old,'RearRamp',(x,0,z),(0,1,0),clip,0,'hinge',pi*.75)
def truck(big):
 n=5 if big else 3;length=9.6 if big else 5.9;w=1.36 if big else 1.02;r=.68 if big else .54;z=r+.38
 xs=list(np.linspace(-length*.35,length*.36,n))
 wheelset(xs,w,r,r,.50 if big else .37)
 B('Chassis',(-.02,0,z),(length*.95,w*1.8,.44),7,.06)
 cab(-length*.35,w*.90,z+.17,z+1.85 if big else z+1.48,length*.29)
 f=-length*.16;end=length*.48;mid=(f+end)/2;roof=z+(2.18 if big else 1.65);height=roof-(z+.11)
 rear_open_shell('Armored communication shelter',[(f,w*.90,z+.12,roof-.18),(f+.24,w,z+.10,roof),(end-.20,w,z+.10,roof),(end,w*.88,z+.12,roof-.12)],1,.055)
 for s in (-1,1):
  for x in np.linspace(f+.30,end-.30,5 if big else 3):
   sidepanel(float(x),s*w,roof-.95,.77 if big else .55,.66,s)
  B('Orange identification belt',(mid,s*(w+.055),roof-.78),(end-f-.2,.028,.22),4,.012);delta(mid,s*(w+.077),roof-.52,s,.35 if big else .25)
  vent(end-.43,s*(w+.045),roof-.38,s,.42,.28)
  for x in xs:B('Mudguard',(x,s*w,z+.02),(r*1.74,.64,.20),5,.055)
 # Frame with an unobstructed center and a recessed cargo compartment.
 floor=z+.12;doorw=w*1.30;doorh=roof-floor-.14
 B('Cargo floor',(end-.67,0,floor-.07),(1.40,doorw,.14),7,.025)
 B('Recessed cargo bulkhead',(end-1.27,0,floor+doorh/2),(.10,doorw,doorh),7,.03)
 for sign in (-1,1):
  B('Rear door pillar',(end+.035,sign*(doorw/2+.065),floor+doorh/2),(.16,.13,doorh),7,.025)
 B('Rear door header',(end+.035,0,floor+doorh+.055),(.16,doorw+.26,.12),7,.022)
 ramp(end+.13,doorw,floor,doorh)
 for s in (-1,1):B('Rear marker',(end+.08,s*w*.72,z+.38),(.05,.18,.11),13,.012)
 B('Roof service hatch',(f+.50,0,roof+.035),(.74,.78,.10),5,.055)
 for x in np.linspace(f+.3,end-.25,4 if big else 2):aerial(float(x),w*.63,roof,.88 if big else .65)
 dish(end-.65,roof,.95 if big else .54)
 if big:
  ell('Comms radome',(f+.65,-w*.46,roof+.22),(.27,.27,.25),M[5]);B('Side step',(mid,-w-.16,z-.16),(.72,.33,.09),2,.025)
def skyguard():
 wheelset([-1.85,0,1.85],1.29,.62,.63,.45)
 shell('Low armored vehicle',[(-3.13,.76,.72,1.46),(-2.70,1.39,.68,1.94),(-1.72,1.43,.68,2.09),(2.58,1.43,.72,2.04),(3.10,1.03,.75,1.76)],1,.045)
 for s in (-1,1):
  for x in (-1.9,-.6,.7,1.9):sidepanel(x,s*1.44,1.58,.91,.33,s)
  stripe_panel(.25,s*1.49,1.83,s);delta(-.6,s*1.49,1.82,s,.22)
  B('Nose headlight',(-2.98,s*.81,1.38),(.09,.32,.11),14,.025)
 C('Turret bearing',(.25,0,2.1),.68,.22,7)
 old=mark()
 shell('Angular anti-air tower',[(-1.15,.66,2.16,2.84),(-.78,.96,2.13,3.04),(.98,.94,2.15,3.01),(1.32,.68,2.22,2.85)],1,.045)
 for s in (-1,1):
  # One closed sculpted exterior mesh per fictional emitter, rather than a cylinder
  # attached to a box. A flattened chamfered octagon tapers continuously into the turret.
  profile=[(-.70,-1),(.70,-1),(1,-.60),(1,.60),(.70,1),(-.70,1),(-1,.60),(-1,-.60)]
  # Root-to-tip length 1.83 (previous combined silhouette 2.73): approximately two thirds.
  sections=[(-.31,.245,.21,2.88),(-.49,.300,.245,2.90),
            (-.81,.312,.250,2.91),(-1.04,.285,.220,2.94),
            (-1.28,.232,.172,2.96),(-1.48,.207,.158,2.97),
            (-1.89,.207,.158,2.97),(-2.055,.231,.177,2.97),
            (-2.14,.213,.162,2.97),(-2.14,.141,.098,2.97),
            (-2.113,.125,.086,2.97)]
  vertices=[(x,s*.59+u*w,z+v*h) for x,w,h,z in sections for u,v in profile]
  faces=[tuple(range(7,-1,-1))]
  material_ids=[7]
  for j in range(len(sections)-1):
   for k in range(8):
    faces.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    # Burnt-orange inlaid shoulder spans just the upper/outer facets, no separate glued trim.
    side_face=2 if s>0 else 6
    material_ids.append(4 if j==2 and k in (3,4,5,side_face) else
                        5 if j in (0,1,2,3,7) else
                        2 if j in (4,5,6) and k in (3,4,5) else 7)
  faces.append(tuple(range((len(sections)-1)*8,len(sections)*8)));material_ids.append(6)
  o=mesh('Continuous octagonal oval emitter '+('L' if s<0 else 'R'),vertices,faces,M[7],.014)
  o.data.materials.clear()
  for m in M:o.data.materials.append(m)
  for face,k in zip(o.data.polygons,material_ids):face.material_index=k
  fix_normals(o)
 B('Radar mast',(.47,0,3.16),(.20,.20,.43),5,.025);B('Radar panel',(.47,0,3.48),(.18,.62,.48),7,.035,(0,-.22,0));B('Sensor inset',(.36,0,3.48),(.035,.49,.35),12,.01,(0,-.22,0))
 moving(old,'TurretYaw',(.25,0,2.1),(0,0,1),'TurretTurn',.65)
def artillery():
 global shoes
 shoes=tracks(2.76,.60,.69,1.46,.60,.44)
 shell('Tracked armor',[(-3.42,1.04,.60,1.55),(-2.88,1.62,.65,1.89),(2.80,1.62,.72,1.89),(3.42,1.30,.72,1.70)],1,.055)
 cab(-2.12,1.03,1.42,2.53,1.73);B('Rear deck',(1.18,0,1.94),(3.92,2.45,.21),5,.045)
 for s in (-1,1):
  for x in (-2.5,-1.35,-.2,.95,2.1):sidepanel(x,s*1.64,1.49,1.03,.53,s)
  stripe_panel(.15,s*1.70,1.55,s,1.0,.38);delta(-.64,s*1.70,1.54,s,.24)
 C('Launcher rotating base',(.90,0,2.10),.94,.26,7)
 old=mark();B('Elevating launcher support',(1.04,0,2.46),(1.34,1.24,.66),5,.06)
 for s in (-1,1):C('Visual pivot',(1.25,s*.69,2.54),.25,.18,2,'Y',20)
 B('Closed fictional launcher block',(.76,0,3.13),(3.30,1.90,.86),7,.08,(0,.19,0))
 for s in (-1,1):
  B('Launcher armored skin',(.76,s*.97,3.13),(3.10,.10,.72),1,.045,(0,.19,0));B('Orange stripe',(.76,s*1.03,3.00),(2.24,.022,.09),4,.01,(0,.19,0))
 B('Closed launcher face',(-.91,0,3.45),(.12,1.77,.68),5,.04,(0,.19,0))
 moving(old,'LauncherYaw',(.90,0,2.06),(0,0,1),'TurretTurn',.53)
def harvester():
 global shoes
 shoes=tracks(2.65,.62,.71,1.38,.60,.43)
 shell('Industrial chassis',[(-3.43,1.03,.68,1.42),(-2.93,1.52,.68,1.66),(2.94,1.52,.68,1.65),(3.40,1.24,.68,1.46)],1,.055)
 cab(-2.34,1.00,1.35,2.73,1.70)
 for s in (-1,1):
  for x in (-2.40,-1.26,.02,1.23,2.4):sidepanel(x,s*1.49,1.40,.89,.34,s)
  B('Drill mast rail',(-.15,s*.55,2.65),(.30,.27,2.66),1,.055)
  B('Mast orange warning',(-.23,s*.71,3.39),(.31,.035,.68),4,.015);B('Mast illumination',(-.22,s*.70,2.04),(.13,.027,.24),6,.01)
 B('Mast crown',(-.15,0,4.14),(.76,1.38,.48),1,.060);B('Motor cowling',(-.15,0,3.78),(.52,.63,.43),5,.045)
 old=mark();p=(-.16,0,3.20)
 C('Auger central shaft',(-.16,0,2.30),.14,2.18,2,'Z',20)
 # Visual helix geometry, deliberately just a stylized mining auger.
 vs=[];faces=[];N=96
 for j in range(N+1):
  a=2*pi*3.8*j/N;z=1.15+2.25*j/N
  for r in (.135,.37):vs.append((p[0]+r*cos(a),r*sin(a),z))
 for j in range(N):faces.append((j*2,j*2+1,(j+1)*2+1,(j+1)*2))
 o=mesh('Spiral mining auger',vs,faces,M[2],0);so=o.modifiers.new('Auger visual thickness','SOLIDIFY');so.thickness=.055
 moving(old,'DrillHead',p,(0,0,1),'Drill',2.4,'spin',-.47)
 # Stowage hopper with visible mineral facets and drone landing deck.
 shell('Armored rear mineral hopper',[(.62,.83,1.57,2.67),(.95,1.14,1.63,3.10),(2.87,1.28,1.62,3.10),(3.18,1.16,1.65,2.92)],1,.07)
 for s in (-1,1):
  B('Hopper window',(1.94,s*1.27,2.67),(1.77,.055,.46),7,.05)
  for i in range(8):
   xx=1.18+i*.22;zz=2.57+.12*sin(i*2);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.15,location=(xx,s*1.303,zz));o=bpy.context.object;o.scale=(.75, .32,1.0);finish(o,'Visible amber mineral',M[10],0)
  delta(1.95,s*1.31,2.15,s,.29);stripe_panel(2.64,s*1.31,2.1,s,.48,.36)
 B('Drone cargo docking pad',(1.99,0,3.14),(2.05,2.22,.12),7,.06)
 for s in (-1,1):
  B('Dock corner guide',(1.99+s*.83,0,3.21),(.075,1.74,.023),4,.004);B('Dock end guide',(1.99,s*.85,3.21),(1.74,.06,.023),4,.004)
 B('Dock center marker',(1.99,0,3.215),(.37,.042,.025),4,.002);B('Dock center marker',(1.99,0,3.215),(.042,.37,.025),4,.002)
def duct(cx,cy,z,r):
 # independent rotor inside annular housing
 verts=[]
 for zz in (z-.14,z+.14):
  for rr in (r,r*.78):
   for j in range(24):a=j*2*pi/24;verts.append((cx+rr*cos(a),cy+rr*sin(a),zz))
 faces=[]
 for j in range(24):
  k=(j+1)%24;faces += [(j,k,48+k,48+j),(24+j,72+j,72+k,24+k),(48+j,48+k,72+k,72+j),(j,24+j,24+k,k)]
 o=mesh('Ducted fan guard',verts,faces,M[5],.012);fix_normals(o)
 C('Fan center stationary base',(cx,cy,z-.12),r*.22,.15,7)
 old=mark();C('Fan hub',(cx,cy,z),r*.19,.14,2)
 for j in range(6):
  a=2*pi*j/6;B('Rotor blade',(cx+r*.45*cos(a),cy+r*.45*sin(a),z),(r*.59,r*.19,.055),7,.012,(0,0,a+.27))
 moving(old,'Fan_%d'%len(motion),(cx,cy,z),(0,0,1),'RotorSpin',4 if cx*cy>0 else -4)
def drone():
 shell('Compact cargo airframe',[(-.74,.44,.49,.85),(-.48,.57,.45,.98),(.48,.57,.45,.98),(.75,.42,.49,.83)],1,.055)
 for s in (-1,1):
  for x in (-.64,.64):
   B('Fan support arm',(x*.85,s*.54,.69),(.35,.68,.21),5,.035,(0,0,s*.3))
   duct(x,s*.89,.73,.37)
  B('Drone orange side strip',(0,s*.59,.78),(.73,.04,.14),4,.012)
  B('Drone front light',(-.75,s*.20,.65),(.035,.15,.08),14,.008)
 old=mark();B('Removable cargo container',(0,0,.24),(1.02,.92,.44),1,.055)
 for s in (-1,1):
  B('Cargo window',(0,s*.469,.25),(.80,.035,.28),7,.025)
  for i in range(4):bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.10,location=(-.29+i*.19,s*.488,.26));finish(bpy.context.object,'Amber cargo mineral',M[10],0)
 B('Container front status',(-.52,0,.24),(.02,.56,.11),4,.012)
 moving(old,'CargoContainer',(0,0,.24),(0,0,1),'CargoRelease',0,'slide',-.48)
def dropship():
 rs=[(-5.4,.46,1.12,1.72),(-4.85,.88,.92,2.18),(-3.75,1.22,.82,3.08),(-2.62,1.50,.78,3.65),(-1.50,1.61,.80,3.78),(2.32,1.58,.82,3.65),(3.60,1.27,1.13,3.12)]
 rear_open_shell('Armored troop transport airframe',rs,1,.060);windshield(rs,(1,2))
 # Raised tail support preserves the tail silhouette while clearing the deployment path.
 shell('Raised tail boom',[(3.55,.62,3.00,3.28),(4.10,.53,2.79,3.05),(4.92,.40,2.58,2.91)],1,.045)
 B('Troop bay floor',(2.92,0,1.12),(1.45,1.84,.12),7,.025)
 B('Recessed troop bay bulkhead',(2.2,0,2.02),(.12,1.94,1.82),7,.035)
 for sign in (-1,1):B('Ramp side frame',(3.61,sign*.969,2.04),(.13,.14,1.84),5,.024)
 B('Ramp upper frame',(3.61,0,2.985),(.13,2.05,.14),5,.025)
 for s in (-1,1):
  for x in (-1.9,-.75,.4,1.55,2.65):sidepanel(x,s*1.58,2.16,.83,.66,s)
  stripe_panel(1.53,s*1.63,2.67,s,1.1,.42);delta(.25,s*1.64,2.64,s,.34)
  wing=[(-1.8,s*1.38,3.45),(.93,s*1.38,3.44),(.62,s*4.50,3.39),(-.69,s*4.50,3.41)]
  prism('Broad transport wing',wing,(0,0,-.34),1,.045)
  B('Rotor nacelle',(-.04,s*4.44,3.56),(1.42,1.04,2.18),5,.12)
  B('Orange nacelle band',(-.04,s*4.97,3.66),(1.18,.025,.32),4,.025)
  p=(-.04,s*4.44,4.84);C('Rotor mount',(p[0],p[1],4.64),.25,.38,2)
  old=mark();C('Main rotor hub',p,.28,.19,2)
  for j in range(4):
   a=pi/4+pi*j/2;u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0));a0=Vector(p)
   def pp(r,w,z=0):return a0+u*r+v*w+Vector((0,0,z))
   prism('Long graphite rotor blade',[pp(.22,-.12),pp(.64,-.20),pp(2.72,-.16),pp(2.81,.10),pp(.65,.24)],(0,0,.075),7,.015)
   prism('Orange blade tip',[pp(2.43,-.16,.078),pp(2.72,-.16,.078),pp(2.81,.10,.078),pp(2.50,.11,.078)],(0,0,.012),4,.004)
  moving(old,'Rotor_'+('L' if s<0 else 'R'),p,(0,0,1),'RotorSpin',1.8*s)
  prism('Tailplane',[(3.35,s*.40,2.65),(4.82,s*.40,2.66),(4.60,s*2.15,2.69),(3.83,s*2.15,2.68)],(0,0,-.15),1,.035)
  line('Landing strut',(1.64,s*1.02,1.02),(1.85,s*1.45,.42),.095,2);C('Landing wheel',(1.85,s*1.45,.42),.38,.28,3,'Y',28,.04);C('Wheel rim',(1.85,s*1.61,.42),.22,.08,2,'Y',20)
 prism('Tall tail fin',[(3.45,-.08,2.60),(4.58,-.08,4.18),(5.10,-.08,4.18),(4.9,-.08,2.57)],(0,.16,0),1,.04)
 line('Front gear',(-3.86,0,1.0),(-4.0,0,.33),.095,2);C('Front wheel',(-4.0,0,.33),.31,.29,3,'Y',28,.035)
 ramp(3.70,1.78,1.18,1.84)
shoes=[]

def stage(old,n,p,axis,mode,travel,start=0,end=1,clip='Deploy'):
 moving(old,n,list(p),list(axis),clip,1,mode,travel)
 motion[-1].update(stageStart=start,stageEnd=end)
def baseplate(dx,dy):
 B('Low armored transport pallet',(0,0,.26),(dx,dy,.52),5,.12)
 B('Graphite recessed chassis',(0,0,.12),(dx*.91,dy*.92,.22),7,.045)
 for s in (-1,1):
  for x in (-dx*.35,0,dx*.35):
   B('Orange edge clasp',(x,s*dy*.50,.31),(.26,.07,.29),4,.025)
def legs(dx,dy,travel=.75):
 for x in (-dx*.34,dx*.34):
  for s in (-1,1):
   p=(x,s*(dy*.50-.12),.44)
   B('Hinge mounting cheek',p,(.42,.29,.26),5,.055)
   old=mark()
   B('Sliding stabilizer arm',(x,p[1]-s*.16,p[2]-.06),(.28,.50,.30),7,.045)
   B('Stabilizer foot',(x,p[1]-s*.09,p[2]-.28),(.56,.39,.16),5,.035)
   B('Orange shoulder panel',(x,p[1]-s*.16,p[2]+.11),(.18,.30,.045),4,.014)
   stage(old,'Outrigger_%s_%s'%(x,s),p,(0,s*.60,-.78),'slide',1,0,.32)
def lab():
 baseplate(4.35,2.1);legs(4.35,2.1)
 B('Armored lower laboratory core',(0,0,.83),(4.1,1.90,.64),1,.10)
 for s in (-1,1):
  B('Lower side belt',(0,s*1.0,.77),(3.8,.075,.18),4,.022)
  for x in (-1.46,1.46):
   B('Foot locker',(x,s*1.01,.92),(.72,.15,.38),5,.045)
 # Nested tall rigid upper shell rises on internal rails to create a taller cabin.
 for x in (-1.80,1.80):
  for y in (-.81,.81):B('Fixed telescoping pillar',(x,y,1.10),(.18,.18,1.22),7,.028)
 old=mark()
 B('Upper lab shell',(0,0,1.24),(4.13,1.88,.75),1,.12)
 B('Upper armored roof',(0,0,1.64),(4.32,2.03,.22),5,.075)
 for s in (-1,1):
  for x in (-1.25,0,1.25):
   B('Black glazing surround',(x,s*.955,1.27),(1.04,.10,.46),7,.045)
   B('Blue smoked lab window',(x,s*1.016,1.27),(.86,.06,.33),12,.035)
  for x in (-1.91,1.91):B('Orange corner trim',(x,s*.99,1.58),(.23,.075,.24),4,.025)
  for x in (-1.8,1.8):B('Sliding wall post',(x,s*.79,.94),(.17,.17,1.08),5,.025)
 B('Front armored door',(-2.10,0,1.14),(.11,.76,.76),7,.055)
 B('Front door highlight',(-2.17,0,1.47),(.04,.66,.08),6,.01)
 B('Roof HVAC',(.90,0,1.83),(.78,.93,.22),7,.055)
 for i in range(5):B('Roof air vent',(.66+i*.12,0,1.952),(.045,.72,.035),2,.008)
 C('Research beacon',(-.4,0,1.86),.25,.25,5)
 C('Research beacon rim',(-.4,0,2.01),.21,.06,6)
 stage(old,'TelescopingLabRoof',(0,0,0),(0,0,1),'slide',.76,.26,.78)
 old=mark()
 for side in (-1,1):
  B('Nested telescopic wall',(0,side*.84,1.10),(3.92,.16,.71),1,.035)
  for xx in (-1.6,1.6):B('Telescopic wall rail',(xx,side*.93,1.13),(.13,.06,.65),5,.015)
 for xx in (-1.94,1.94):B('Nested end wall',(xx,0,1.10),(.16,1.58,.71),1,.035)
 stage(old,'IntermediateWall',(0,0,0),(0,0,1),'slide',.44,.26,.78)
def hub():
 baseplate(4.6,2.35)
 B('Heavy central landing deck',(0,0,.59),(4.40,2.15,.22),7,.075)
 # pad wings stow vertically and hinge to a horizontal deck.
 for s in (-1,1):
  p=(0,s*1.08,.69)
  old=mark()
  B('Folded landing wing',(0,p[1],1.51),(4.35,.20,1.64),5,.075)
  B('Landing wing grip surface',(0,p[1]-s*.112,1.51),(4.09,.035,1.46),7,.035)
  for x in (-1.76,-.8,.8,1.76):
   B('Landing edge lamps',(x,p[1]-s*.143,2.23),(.24,.045,.095),6,.01)
  B('Orange pad stripe',(0,p[1]-s*.14,1.86),(2.65,.025,.11),4,.008)
  stage(old,'LandingWing_'+str(s),p,(1,0,0),'hinge',-s*pi/2,.12,.75)
 for x in (-2.0,2.0):
  B('End landing edge',(x,0,.73),(.32,1.92,.09),4,.023)
 B('H landing left',(-.36,0,.72),(.16,1.44,.023),14,.003)
 B('H landing right',(.36,0,.72),(.16,1.44,.023),14,.003)
 B('H landing center',(0,0,.72),(.67,.15,.023),14,.003)
 for x in (-1.90,1.90):
  for side in (-1,1):
   B('Landing foundation rail',(x,side*.87,.49),(.37,.22,.44),5,.045)
   B('Orange corner caution stripe',(x,side*.91,.72),(.27,.16,.025),4,.008)
 # side tower stays outside clear flight deck
 B('Tower base',(-2.62,0,.64),(.73,1.90,1.12),1,.09)
 old=mark();B('Control cabin',(-2.62,0,1.33),(.92,1.62,.65),5,.10)
 for s in (-1,1):B('Tower observation glazing',(-2.61,s*.83,1.37),(.68,.065,.30),12,.035)
 B('Tower forward glass',(-3.10,0,1.39),(.07,1.25,.31),12,.04)
 B('Tower orange roof',(-2.62,0,1.69),(.94,1.72,.13),4,.04)
 C('Tower radio beacon',(-2.65,.55,1.85),.11,.25,6)
 stage(old,'ControlTower',(0,0,0),(0,0,1),'slide',.83,.65,1)
def turret(advanced):
 r=1.36 if advanced else 1.05
 C('Octagonal armored platform',(0,0,.28),r,.54,5,'Z',8,.07)
 C('Octagonal upper plate',(0,0,.56),r*.78,.18,1,'Z',8,.04)
 for j in range(8):
  a=j*pi/4;B('Orange armored base clasp',(r*.78*cos(a),r*.78*sin(a),.33),(.30,.16,.29),4,.023,(0,0,a+pi/2))
 # diagonal fixed hinge & radially sliding steel outriggers, no mesh scaling.
 for j in range(4):
  a=pi/4+j*pi/2;u=Vector((cos(a),sin(a),0));p=u*(r*.64)+Vector((0,0,.26))
  B('Outrigger socket',p,(.48,.37,.31),7,.045,(0,0,a))
  old=mark()
  B('Stowed stabilizer',p,(.55,.28,.18),2,.035,(0,0,a))
  B('Ground contact foot',p+u*.20+Vector((0,0,-.17)),(.42,.43,.16),5,.045,(0,0,a))
  stage(old,'StabilizerSlide_'+str(j),p,(u.x,u.y,-.64/(r*.68)),'slide',r*.68,0,.43)
 # telescoping column and emitter assembly (fictional visual game prop)
 C('Fixed pedestal socket',(0,0,.72),r*.42,.29,7,'Z',12,.035)
 old=mark()
 C('Telescopic turret neck',(0,0,.59),r*.32,1.12,2,'Z',12,.035)
 C('Rotating collar',(0,0,1.04),r*.55,.19,7,'Z',12,.035)
 B('Faceted emitter head',(-.26,0,1.38),(1.52 if advanced else 1.28,1.03 if advanced else .79,.63),1,.13)
 B('Dark inset emitter face',(-1.04 if advanced else -.92,0,1.38),(.08,.70 if advanced else .54,.39),7,.055)
 B('Amber fictive emitter',(-1.10 if advanced else -.97,0,1.39),(.035,.43 if advanced else .34,.105),6,.012)
 for s in (-1,1):
  B('Chamfered side armor',(.07,s*(.57 if advanced else .43),1.39),(.65,.18,.51),5,.065)
  B('Orange panel',(-.20,s*(.68 if advanced else .54),1.40),(.26,.04,.32),4,.022)
  if advanced:B('Sensor housing',(.18,s*.49,1.75),(.34,.26,.25),7,.045)
 C('Upper scanning dome',(.28,0,1.82),.25 if advanced else .17,.15,5)
 C('Scanning lamp',(.28,0,1.91),.19 if advanced else .12,.045,6)
 stage(old,'TurretLift',(0,0,0),(0,0,1),'slide',.73 if advanced else .57,.40,1)
def cargo():
 wheelset([-2.4,-.85,.85,2.35],1.12,.60,.60,.45)
 B('Heavy transport chassis',(0,0,.99),(7.7,2.15,.48),7,.075)
 cab(-2.65,1.05,1.17,2.74,2.15)
 B('Flatbed deck',(1.03,0,1.29),(5.10,2.30,.26),5,.075)
 for s in (-1,1):
  B('Side tie-down rail',(1.03,s*1.08,1.45),(4.97,.16,.18),7,.035)
  for x in (-1.10,.05,1.19,2.33,3.35):B('Orange twist-lock housing',(x,s*1.12,1.50),(.24,.18,.12),4,.02)
 for s in (-1,1):B('Rear brake marker',(3.61,s*.90,1.19),(.07,.22,.11),13,.02)
 # Foldable rear loading bridge, separate from cargo modules.
 old=mark();p=(3.58,0,1.39)
 B('Rear loading bridge',(3.60,0,2.08),(.20,1.78,1.38),7,.05)
 for i in range(5):B('Loading bridge tread',(3.47,0,1.52+i*.25),(.045,1.56,.07),2,.012)
 stage(old,'CargoLoadingBridge',p,(0,1,0),'hinge',2.45,0,1,'LoadBridge')
if role=='mobile-tech-lab':lab()
elif role=='heli-hub':hub()
elif role=='standard-turret':turret(False)
elif role=='advanced-turret':turret(True)
elif role=='cargo-truck':cargo()
else:raise ValueError(role)
# Every structure has its own permanently integrated mobile chassis, not a separate cargo truck.
# The same rigid parts are visible in both modes. Initial gameplay spawn is deployed.
if role!='cargo-truck':
 for o in bpy.data.objects:
  if o.type=='MESH':o.location.z+=.70
 for g in motion:g['pivot'][2]+=.70
 layout={
  'mobile-tech-lab':(-2.87,1.01,[-2.65,-.72,1.46],.43,5.63),
  'heli-hub':(-3.55,1.09,[-3.26,-1.55,.25,1.82],.47,6.65),
  'standard-turret':(-1.51,.80,[-1.42,.65],.36,3.37),
  'advanced-turret':(-1.85,.99,[-1.75,-.10,.99],.41,4.12)
 }
 cx,yy,xx,rad,length=layout[role];ctr=(cx-1.0+max(xx)+rad+.18)/2
 B('Integrated mobile subframe',(ctr,0,.66),(length,yy*1.80,.32),7,.055)
 for side in (-1,1):
  for j,x in enumerate(xx):
   p=(x,side*yy,rad);old=mark()
   C('Dense rubber transport tire',p,rad,.35 if rad>.40 else .29,3,'Y',16,.025)
   C('Armored wheel rim',(x,side*(yy+.18),rad),rad*.74,.055,5,'Y',12,.014)
   C('Wheel hub',(x,side*(yy+.22),rad),rad*.33,.045,2,'Y',10,.009)
   moving(old,'MobileWheel_%s_%s'%(side,j),p,(0,1,0),'Drive',-1/rad)
 # front cabin remains physically attached, also acts as a local operating/control pod.
 if 'turret' in role:
  # Low autonomous armored nose, no separate driver cab; distinct from transport trucks.
  shell('Autonomous vehicle wedge',[(cx-.62,yy*.61,.72,.99),(cx-.40,yy*.84,.72,1.26),(cx+.36,yy*.90,.72,1.40),(cx+.68,yy*.86,.72,1.32)],1,.055)
  B('Armored nose sensor',(cx-.56,0,1.03),(.13,yy*1.12,.15),7,.035)
  for side in (-1,1):
   B('Amber driving lamp',(cx-.63,side*yy*.42,.92),(.04,.22,.11),6,.015)
   B('Angled glacis tile',(cx-.36,side*yy*.60,1.21),(.73,.32,.13),4,.028,(0,-.27,0))
 else:
  cab(cx,yy*.82,.78,1.67,1.17 if role=='mobile-tech-lab' else 1.38)
 # Deployable side armor shrouds make deployed form read as a grounded installation.
 for side in (-1,1):
  old=mark()
  xmid=(min(xx)+max(xx))/2; span=max(xx)-min(xx)+.82
  # Packed transport: armor sits alongside the upper sill; deployed: it slides down over the wheels.
  B('Sliding structure side skirt',(xmid,side*(yy+.28),1.08),(span,.16,.51),5,.055)
  for x in xx:
   B('Segmented armored skirt tile',(x,side*(yy+.38),1.10),(.59,.105,.38),1,.043)
   B('Vanguard identity tab',(x,side*(yy+.44),1.18),(.16,.025,.13),4,.012)
  stage(old,'WheelShroud_'+str(side),(0,0,0),(0,0,-1),'slide',.68,.22,.63)
 # Ground deployment: front armored shutter slides down over transport-only controls.
 old=mark(); xxfront=cx-.58
 B('Retractable front armor shutter',(xxfront,0,1.68 if 'turret' not in role else 1.44),(.14,yy*1.38,.46 if 'turret' not in role else .34),5,.055)
 for side in (-1,1):
  B('Front shutter armor tile',(xxfront-.085,side*yy*.36,1.68 if 'turret' not in role else 1.44),(.075,.40,.29),1,.032)
 stage(old,'FrontShutter',(0,0,0),(0,0,-1),'slide',.43,.36,.83)
 for side in (-1,1):
  B('Transport identity strip',(cx,side*yy*.85,1.03),(.51,.045,.12),4,.011)
 # add a deployable aerial affixed to the cab or local operator module
 old=mark();pivot=(cx+.22,0,1.75 if 'turret' not in role else 1.44)
 B('Stored aerial', (pivot[0]+.31,0,pivot[2]),(.65,.075,.075),7,.012)
 stage(old,'CommsAerial',pivot,(0,1,0),'hinge',-1.32,.82,1)
# Efficient mesh merge with one shared atlas.
allmoving={o for g in motion for o in g['parts']}|set(shoes)
body=merge(sorted([o for o in bpy.data.objects if o.type=='MESH' and o not in allmoving],key=lambda o:o.name),'Airframe')
for g in motion:g['obj']=merge(g.pop('parts'),g['name'],g['pivot'])
shoe=merge(shoes,'TrackTemplate') if shoes else None
bpy.context.view_layer.update()
# Calibrate the fully open stop from the real merged ramp vertices and landing contact.
# The same angle is used for Blender, GLB and the viewer.
ground=min((o.matrix_world@v.co).z for o in [body]+[g['obj'] for g in motion if g['clip']!='RampOpen'] for v in o.data.vertices)
for g in motion:
 if g['clip']!='RampOpen':continue
 obj=g['obj'];pivot=Vector(g['pivot']);vs=[obj.matrix_world@v.co-pivot for v in obj.data.vertices]
 def toe(angle):return min(pivot.z-v.x*sin(angle)+v.z*cos(angle) for v in vs)
 lo,hi=pi/2,pi-.01
 assert toe(lo)>ground and toe(hi)<ground,(name,ground,toe(hi))
 for i in range(50):
  mid=(lo+hi)/2
  if toe(mid)>ground:lo=mid
  else:hi=mid
 g['travel']=(lo+hi)/2
 print('RAMP CONTACT',name,'ground',ground,'toe',toe(g['travel']),'angle',math.degrees(g['travel']),flush=True)
 assert abs(toe(g['travel'])-ground)<.00001
buf=bytearray()
def pack(obj):
 start=len(buf)//16;me=obj.data;me.calc_loop_triangles();uv=me.uv_layers.active.data;tr=obj.matrix_world
 for t in me.loop_triangles:
  for li in t.loops:
   p=tr@me.vertices[me.loops[li].vertex_index].co;n=me.corner_normals[li].vector;u,w=uv[li].uv
   col=np.clip(colors[min(N-1,int(w*N)),min(N-1,int(u*N)),:3],0,1)
   buf.extend(struct.pack('<hhhbbbBBBHH',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in col),round(u*65535),round(w*65535)))
 return dict(start=start,count=len(buf)//16-start)
bodyrange=pack(body)
for g in motion:g.update(pack(g['obj']))
if shoe:
 track_config.update(pack(shoe))
 for s in (-1,1):
  for j in range(track_config['links']):
   o=bpy.data.objects.new('Track_%s_%02d'%('L' if s<0 else 'R',j),shoe.data);bpy.context.collection.objects.link(o);o.location,a=trackpose(j*track_config['pitch'],s,track_config);o.rotation_euler.y=a;tracked.append((o,s,j))
 bpy.data.objects.remove(shoe,do_unlink=True)
meta=dict(body=bodyrange,groups=[{k:v for k,v in g.items() if k!='obj'} for g in motion],track=track_config)
out=os.path.join(ROOT,'models',name)
open(out+'.js','w').write('window.VV_MESHES=window.VV_MESHES||{};window.VV_MESHES['+json.dumps(name)+']='+json.dumps(base64.b64encode(buf).decode())+';window.VV_ARTICULATIONS=window.VV_ARTICULATIONS||{};window.VV_ARTICULATIONS['+json.dumps(name)+']='+json.dumps(meta)+';')
atlas.unpack(method='REMOVE');atlas.scale(384,384);atlas.filepath_raw='/tmp/building-atlas-'+role+'.png';atlas.file_format='PNG';atlas.save();atlas.pack()
open(out+'-atlas.png','wb').write(bytes(atlas.packed_file.data))
# Named clips in Blender; explicit exported GLB channels prevent slow repeated NLA sampling.
scene=bpy.context.scene;scene.frame_start=0;scene.frame_end=48;scene.render.fps=24
def key(obj,clip,rows):
 obj.rotation_mode='XYZ'
 for f,loc,rot in rows:
  obj.location=loc;obj.rotation_euler=rot;obj.keyframe_insert('location',frame=f,group=obj.name);obj.keyframe_insert('rotation_euler',frame=f,group=obj.name)
 a=obj.animation_data.action;a.name=obj.name+' '+clip
 for fc in a.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 obj.animation_data.action=None;t=obj.animation_data.nla_tracks.new();t.name=clip;t.strips.new(clip,0,a)
 return t
def rows_for(g):
 pivot=Vector(g['pivot']);axis=Vector(g['axis']);rows=[]
 for f in range(49):
  t=max(0,min(1,(f/48-g.get("stageStart",0))/(g.get("stageEnd",1)-g.get("stageStart",0))));t=t*t*(3-2*t);loc=pivot.copy();angle=0
  if g['mode']=='hinge':angle=g['travel']*t
  elif g['mode']=='slide':loc+=axis*g['travel']*t
  elif g['clip']=='Drive':angle=-2*pi*t
  elif g['clip']=='Drill':angle=4*pi*t;loc+=axis*g['travel']*sin(pi*t)
  else:angle=2*pi*t*(1 if g['rate']>0 else -1)
  rows.append((f,loc,axis*angle))
 return rows
# Animation values reused to append to static glTF.
animations={}
for g in motion:
 rows=rows_for(g);key(g['obj'],g['clip'],rows);animations[g['name']]=(g['clip'],rows)
for o,s,j in tracked:
 rows=[];prev=None
 for f in range(49):
  loc,a=trackpose((j+14*f/48)*track_config['pitch'],s,track_config)
  if prev is not None:
   while a-prev>pi:a-=2*pi
   while a-prev<-pi:a+=2*pi
  prev=a;rows.append((f,Vector(loc),Vector((0,a,0))))
 key(o,'Drive',rows);animations[o.name]=('Drive',rows)
scene.frame_set(48 if role!='cargo-truck' else 0)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',export_animations=False,export_apply=False)
# Add animation channels to GLB binary. Conversion Blender (X,Y,Z) -> glTF (X,Z,-Y).
from mathutils import Euler,Quaternion,Matrix
p=out+'.glb';raw=open(p,'rb').read();n=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+n]);bn=struct.unpack_from('<I',raw,20+n)[0];binary=bytearray(raw[28+n:28+n+bn]);basis=Matrix(((1,0,0),(0,0,1),(0,-1,0)))
def acc(rows,typ,limits=False):
 ar=[float(x) for row in rows for x in row];start=len(binary);binary.extend(struct.pack('<'+'f'*len(ar),*ar));v=len(gltf['bufferViews']);gltf['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(ar)*4))
 a=len(gltf['accessors']);d=dict(bufferView=v,componentType=5126,count=len(rows),type=typ)
 if limits:d.update(min=[rows[0][0]],max=[rows[-1][0]])
 gltf['accessors'].append(d);return a
time=acc([[j/24] for j in range(49)],'SCALAR',True);clips={}
for i,node in enumerate(gltf['nodes']):
 if node.get('name') not in animations:continue
 clip,rows=animations[node['name']];a=clips.setdefault(clip,dict(name=clip,channels=[],samplers=[]));locs=[];qs=[];prev=None
 for f,loc,rot in rows:
  locs.append(basis@loc);q=(basis@Euler(rot,'XYZ').to_matrix()@basis.inverted()).to_quaternion()
  if prev is not None and q.dot(prev)<0:q.negate()
  prev=q.copy();qs.append((q.x,q.y,q.z,q.w))
 for path,vals,typ in [('translation',locs,'VEC3'),('rotation',qs,'VEC4')]:
  if all(sum(abs(x-y) for x,y in zip(vals[0],v))<.00001 for v in vals):continue
  si=len(a['samplers']);a['samplers'].append(dict(input=time,output=acc(vals,typ),interpolation='LINEAR'));a['channels'].append(dict(sampler=si,target=dict(node=i,path=path)))
# Reverse channels explicitly for Pack animation; node defaults are deployed.
if 'Deploy' in clips:
 from copy import deepcopy
 reverse=deepcopy(clips['Deploy']);reverse['name']='Pack'
 for sampler in reverse['samplers']:
  accessor=gltf['accessors'][sampler['output']];v=gltf['bufferViews'][accessor['bufferView']]
  count=accessor['count'];width={'VEC3':12,'VEC4':16}[accessor['type']];start=v['byteOffset'];data=[bytes(binary[start+i*width:start+(i+1)*width]) for i in range(count)]
  off=len(binary);binary.extend(b''.join(reversed(data)));v2=len(gltf['bufferViews']);gltf['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=count*width))
  a2=len(gltf['accessors']);gltf['accessors'].append(dict(accessor,bufferView=v2));sampler['output']=a2
 clips['Pack']=reverse
gltf['animations']=[a for a in clips.values() if a['channels']];gltf['buffers'][0]['byteLength']=len(binary)
j=json.dumps(gltf,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4);binary.extend(b'\0'*((-len(binary))%4))
open(p,'wb').write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
print('EXPORTED',name,len(buf)//48,'unique triangles',[(a['name'],len(a['channels'])) for a in gltf['animations']],flush=True)
# Neutral orthographic preview set, use actual same geometry from four angles.
scene.frame_set(48 if role!='cargo-truck' else 0);scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.render.resolution_x=480;scene.render.resolution_y=360;scene.render.resolution_percentage=100
if not scene.world:scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.105,.105,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
pts=[o.matrix_world@Vector(v) for o in bpy.data.objects if o.type=='MESH' for v in o.bound_box];lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)));target=(lo+hi)/2;scale=max(hi.x-lo.x,hi.y-lo.y,(hi.z-lo.z)*1.4)*1.25
for loc,power in [((-8,-10,14),3600),((4,9,10),2700),((8,-8,13),2600)]:
 bpy.ops.object.light_add(type='AREA',location=target+Vector(loc));l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=9;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
for v,ang in [('preview',(-9,-12,7)),('rear',(14,0,0)),('top',(0,0,14))]:
 cam.location=target+Vector(ang);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=44 if v=='rts' else scale;scene.render.filepath=os.path.join(ROOT,'previews',name+'-'+v+'.png');bpy.ops.render.render(write_still=True)
if role!='cargo-truck':
 scene.frame_set(0);cam.location=target+Vector((-9,-12,7));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;scene.render.filepath=os.path.join(ROOT,'previews',name+'-packed.png');bpy.ops.render.render(write_still=True)
if any(g['clip']=='RampOpen' for g in motion):
 scene.frame_set(48)
 cam.location=target+Vector((12,-14,6));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale*1.15
 scene.render.filepath=os.path.join(ROOT,'previews',name+'-ramp.png');bpy.ops.render.render(write_still=True)
 scene.frame_set(0)
print('FINISHED',name,flush=True)

