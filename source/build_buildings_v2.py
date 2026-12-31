"""Vanguard mobile infrastructure V2. Original mechanical game-art assets.
Coordinates metres, front -X, Z up. Geometry authored in deployed pose.
Each rigid assembly uses the same sampled transform for Blender, GLB and viewer.
"""
import os,sys,math,json,struct,base64,gzip,bpy,numpy as np
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi
from contextlib import contextmanager
here=os.path.dirname(__file__)
exec(open(os.path.join(here,'build_helicopter.py')).read().split('# Continuous angular airframe')[0])
role=sys.argv[sys.argv.index('--role')+1];name='vanguard-'+role
I=Matrix.Identity(4)
def V(p):return Vector(p)
def T(v):return Matrix.Translation(V(v))
def R(p,a,theta):return T(p)@Matrix.Rotation(theta,4,a)@T(-V(p))
def smooth(t,a=0,b=1):
 t=max(0,min(1,(t-a)/(b-a)));return t*t*(3-2*t)
def st(delta,a=0,b=1):return lambda t:T(V(delta)*(1-smooth(t,a,b)))
def rh(p,axis,theta,a=0,b=1):return lambda t:R(p,axis,theta*(1-smooth(t,a,b)))
def compose(*fs):return lambda t:__import__('functools').reduce(lambda a,b:a@b(t),fs,I.copy())
groups=[];used=set()
@contextmanager
def assembly(n,p,fn,clip='Deploy',**kw):
 before=set(bpy.data.objects);yield
 objs=sorted([o for o in set(bpy.data.objects)-before if o.type=='MESH' and o not in used],key=lambda o:o.name)
 assert objs,n;used.update(objs);groups.append(dict(name=n,pivot=V(p),fn=fn,clip=clip,parts=objs,**kw))
def bolt(p,axis='Y',r=.035):return C('Recessed flush fastener',p,r,.018,2,axis,8,.002)
def tile(n,pts,normal,k=1,thick=.065,accent=False):
 pts=[V(x) for x in pts];nn=V(normal).normalized();c=sum(pts,V((0,0,0)))/len(pts)
 # Black recessed seam, raised inset field and thin contrast edge, actual shape not generic cube
 prism(n+' dark gasket',pts,nn*.018,7,.009)
 pts2=[c+(q-c)*.94+nn*.02 for q in pts]
 prism(n+' shaped ceramic',pts2,nn*thick,k,.022)
 if accent:
  p=[pts2[0].lerp(pts2[1],.11),pts2[0].lerp(pts2[1],.28),pts2[-1].lerp(pts2[-2],.28),pts2[-1].lerp(pts2[-2],.11)]
  prism('Oxide identification strip',[q+nn*(thick+.006) for q in p],nn*.012,4,.004)
 for q in (pts2[0],pts2[2]):
  p=q.lerp(c,.13)+nn*(thick+.028)
  axis='X' if abs(nn.x)>abs(nn.y) and abs(nn.x)>abs(nn.z) else 'Y' if abs(nn.y)>abs(nn.z) else 'Z'
  bolt(p,axis,.028)
def rectpanel(x,y,z,dx,dz,s,k=1,accent=False):
 p=[(x-dx/2,y,z-dz/2),(x+dx/2,y,z-dz/2),(x+dx/2,y,z+dz/2),(x-dx/2,y,z+dz/2)]
 tile('Flank armor tile',p,(0,s,0),k,.045,accent)
def vent(x,y,z,s,dx=.55,dz=.30):
 B('Vent gasket',(x,y,z),(dx,.08,dz),7,.025)
 for i in range(5):B('Vent louver',(x,y+s*.049,z-dz*.36+i*dz*.18),(dx*.80,.022,.023),2,.004)
def badge(x,y,z,s,sz=.27,plane='side'):
 # cream angular faction delta
 if plane=='side':
  a=(x-sz,y,z+sz*.50);b=(x,y,z-sz*.52);c=(x+sz,y,z+sz*.50)
 else:a=(x,y-sz,z+sz*.50);b=(x,y,z-sz*.52);c=(x,y+sz,z+sz*.50)
 line('Vanguard delta A',a,b,sz*.105,14);line('Vanguard delta B',b,c,sz*.105,14)
def lamp(x,y,z,side='Y',w=.23,h=.075,k=6):
 if side=='Y':
  B('Lamp inset',(x,y,z),(w+.07,.08,h+.07),7,.018);B('Amber lamp',(x,y+(.052 if y>0 else -.052),z),(w,.022,h),k,.010)
 elif side=='X':
  B('Lamp inset',(x,y,z),(.08,w+.07,h+.07),7,.018);B('Amber lamp',(x-.052,y,z),(.022,w,h),k,.010)
def antenna(x,y,z,h=.56):
 C('Antenna seat',(x,y,z),.075,.12,7,'Z',10)
 line('Aerial',(x,y,z+.04),(x,y,z+h),.018,2);C('Aerial tip',(x,y,z+h),.033,.06,4,'Z',8)
def radial_box(n,p,r,w,d,a,k=1,b=.04):
 return B(n,p,(d,w,r),k,b,(0,0,a))
def wheel(x,y,r,w,j):
 p=(x,y,r);s=1 if y>0 else -1
 with assembly('Wheel_%s_%02d'%('L' if y<0 else 'R',j),p,lambda t:R(p,'Y',-2*pi*t),'Drive',rate=-1/r):
  C('All terrain tire',p,r,w,3,'Y',24,.038)
  C('Outer sidewall inset',(x,y+s*(w*.51),r),r*.81,.04,3,'Y',20,.012)
  C('Forged wheel rim',(x,y+s*(w*.56),r),r*.64,.046,5,'Y',20,.009)
  C('Hub cover',(x,y+s*(w*.61),r),r*.30,.065,2,'Y',12,.012)
  for a in range(12):
   q=2*pi*a/12
   B('Tire lug',(x+cos(q)*(r-.017),y,r+sin(q)*(r-.017)),(.135,w*.94,.068),3,.009,(0,pi/2-q,0))
  for a in range(5):
   q=2*pi*a/5;bolt((x+r*.48*cos(q),y+s*(w*.66),r+r*.48*sin(q)),'Y',.028)
def wheels(xs,y,r,w):
 for s in (-1,1):
  for j,x in enumerate(xs):wheel(x,s*y,r,w,j)
def chassis(x0,x1,y,z=.74):
 B('Armored backbone',((x0+x1)/2,0,z),(x1-x0,y*1.65,.27),7,.07)
 for s in (-1,1):
  B('Longitudinal structural rail',((x0+x1)/2,s*y*.70,z-.12),(x1-x0-.22,.19,.30),5,.036)
def vehicle_cab(cx,length,w,z0,z1,coach=False):
 # faceted continuous cab; proper wrap-around windshield integrated into body
 rs=[(cx-length*.5,w*.77,z0,z0+.67),(cx-length*.33,w*.91,z0,z1-.44),
     (cx-length*.12,w,z0,z1-.06),(cx+length*.43,w,z0,z1),(cx+length*.5,w*.92,z0,z1-.10)]
 _,vs=shell('One-piece armored transport cab',rs,1,.045)
 for j in (1,2):
  for i in (2,3,4):
   pts=[vs[j*8+i],vs[j*8+(i+1)%8],vs[(j+1)*8+(i+1)%8],vs[(j+1)*8+i]]
   n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized();c=sum(pts,V((0,0,0)))/4
   if n.dot(V((-1,c.y,1)))<0:n=-n
   plate('Windshield black rubber surround',pts,n,7,.95,.026);plate('Tinted panoramic windshield',pts,n,12,.83,.048)
 # front grille and solid bumper on nose face
 front=cx-length*.50-.025
 B('Front armored bumper',(front,0,z0+.13),(.23,w*1.58,.27),5,.055)
 B('Radiator frame',(front-.017,0,z0+.36),(.12,w*.90,.31),7,.035)
 for i in range(5):B('Front grille louver',(front-.09,0,z0+.25+i*.045),(.032,w*.78,.024),2,.006)
 for s in (-1,1):
  lamp(front-.081,s*w*.61,z0+.43,'X',.26,.105)
  B('Orange nose shoulder',(front+.20,s*w*.77,z0+.61),(.27,.12,.19),4,.028,(0,-.25,0))
  B('Cab side door',(cx+length*.22,s*(w+.025),z0+.50),(.56,.07,.84),5,.04)
  B('Door window surround',(cx+length*.21,s*(w+.068),z1-.43),(.52,.065,.40),7,.025)
  B('Armored door window',(cx+length*.21,s*(w+.109),z1-.43),(.43,.025,.32),12,.024)
  B('Door grip',(cx+length*.40,s*(w+.10),z0+.66),(.12,.05,.06),2,.009)
  # vehicle mirrors compact for folding
  B('Integrated mirror',(cx-length*.14,s*(w+.12),z1-.42),(.18,.19,.30),7,.04)
  B('Cab step',(cx+length*.19,s*(w+.10),z0-.10),(.62,.27,.11),2,.025)
  rectpanel(cx+length*.23,s*(w+.03),z0+.38,.54,.42,s,1,True)
def deck_mark(a,b,width,k,z):
 a=V((a[0],a[1],z));b=V((b[0],b[1],z));d=b-a;u=V((-d.y,d.x,0)).normalized()*width/2
 prism('Painted landing marking',[a-u,a+u,b+u,b-u],(0,0,.008),k,.002)
def pad_segment(x0,x1,y0,y1,z=1.42):
 # central and wing deck share exactly same top elevation
 B('Load-bearing deck slab',((x0+x1)/2,(y0+y1)/2,z-.14),(x1-x0-.024,y1-y0-.024,.28),7,.040)
 for a in np.linspace(x0,x1,max(2,int((x1-x0)/1.50)+1)):
  if x0+.08<a<x1-.08:B('Expansion joint',(a,(y0+y1)/2,z+.006),(.025,y1-y0-.07,.014),2,.002)
 for x in (x0+.22,x1-.22):
  for y in (y0+.23,y1-.23):B('Recessed deck fastening',(x,y,z+.008),(.15,.15,.014),5,.012)
 # deck seam side edges and underneath truss
 for y in (y0+.13,y1-.13):
  B('Deck underside girder',((x0+x1)/2,y,z-.32),(x1-x0-.10,.14,.12),2,.018)
 for x in np.linspace(x0+.24,x1-.24,max(2,int((x1-x0)/1.32))):
  B('Deck transverse brace',(float(x),(y0+y1)/2,z-.31),(.14,y1-y0-.10,.13),5,.016)
def skirt_face(x0,x1,y0,y1,z0,z1,s,axis='Y'):
 # faceted ground skirt follows edge, bottom slightly flared.
 for i in range(max(1,math.ceil((x1-x0)/1.23))):
  n=max(1,math.ceil((x1-x0)/1.23));a=x0+(x1-x0)*i/n;b=x0+(x1-x0)*(i+1)/n
  pts=[(a,s*y1,z0),(b,s*y1,z0),(b,s*y0,z1),(a,s*y0,z1)]
  prism('Structural skirt panel',pts,(0,-s*.13,0),5,.025)
  tile('Skirt',pts,(0,s,.15),1,.045,(i%3==0))
  if i%2==0:lamp((a+b)/2,s*(y1+.05),z0+.21)
def tower_cabin(x,y,z,w=1.31):
 # viewing gallery a true geometric shell with distinct slanted blue glazing all around.
 rings=[]
 for zz,dx,dy in [(z-.54,.88,w*.78),(z-.37,1.10,w*.91),(z+.38,1.25,w),(z+.58,1.20,w*.94)]:
  pts=[(-dx*.73,-dy),(.73*dx,-dy),(dx,-dy*.73),(dx,dy*.73),(dx*.73,dy),(-dx*.73,dy),(-dx,dy*.73),(-dx,-dy*.73)]
  rings.append([V((x+a,y+b,zz)) for a,b in pts])
 vs=sum(rings,[]);faces=[tuple(range(7,-1,-1))]+[(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(3) for i in range(8)]+[tuple(range(24,32))]
 o=mesh('Octagonal traffic control gallery',vs,faces,M[1],.045);fix_normals(o)
 for i in range(8):
  pts=[rings[1][i],rings[1][(i+1)%8],rings[2][(i+1)%8],rings[2][i]]
  n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized();c=sum(pts,V((0,0,0)))/4
  if n.dot(V((c.x-x,c.y-y,0)))<0:n=-n
  plate('Gallery window gasket',pts,n,7,.93,.035);plate('Traffic tower blue window',pts,n,12,.82,.055)
 B('Armored roof cap',(x,y,z+.62),(2.32,w*1.77,.16),5,.075)
 C('Radar mount',(x,y,z+.80),.18,.23,7,'Z',12)
 B('Radar scanner',(x,y,z+1.00),(.22,1.08,.22),5,.048)
 for i in range(5):B('Radar dark array',(x-.13,y-.40+i*.20,z+1.0),(.03,.13,.12),7,.008)
 for s in (-1,1):antenna(x+.60,y+s*.70,z+.66,.48)
def supports(x,y,z,fn,n):
 # fixed parent foot box and telescoping lower leg; slide upward in transport
 with assembly(n+'Housing',(x,y,z),fn):
  B('Hydraulic leg housing',(x,y,z-.24),(.32,.33,.50),5,.040)
  B('Orange jack cover',(x,y,z-.23),(.22,.35,.17),4,.017)
 with assembly(n+'Foot',(x,y,z),compose(fn,st((0,0,z-.30),.65,.96))):
  B('Telescopic steel jack',(x,y,(z+.13)/2),(.18,.18,z-.13),2,.022)
  B('Ground loading shoe',(x,y,.11),(.56,.53,.20),7,.035)
  B('Foot wear plate',(x,y,.19),(.43,.42,.045),5,.022)
def hub():
 # tractor and semi-trailer remain distinct mechanically; actual deck is flat, large, articulated.
 x0,x1=-3.30,5.25;cx=-4.85
 chassis(-6.48,-3.18,1.12,.73);chassis(-3.64,5.32,1.12,.83)
 wheels([-5.91,-3.89],1.02,.52,.45);wheels([2.70,3.68,4.66],1.02,.49,.43)
 vehicle_cab(cx,3.0,1.10,.77,2.64)
 B('Fifth-wheel coupling',(-3.40,0,1.00),(.94,1.50,.27),2,.055)
 pad_segment(x0,x1,-1.23,1.23)
 # A two-leaf pack on each side, vertical when stowed and flat when deployed.
 # Outer leaf rotates around physical second hinge. Child movement includes its parent.
 for s in (-1,1):
  p=(0,s*1.23,1.42);q=(0,s*2.96,1.49)
  parent=rh(p,'X',s*pi/2,.12,.53)
  outer=compose(parent,rh(q,'X',s*pi,.43,.75))
  for idx,(ya,yb,fn) in enumerate([(1.23,2.96,parent),(2.96,4.69,outer)]):
   ylo,yhi=sorted([s*ya,s*yb])
   with assembly('LandingLeaf_%s_%s'%(s,idx),(0,s*ya,1.42),fn):
    pad_segment(x0,x1,ylo,yhi)
    # physical hinge barrels and end ribs, not decoration unattached
    for xx in np.linspace(x0+.30,x1-.30,6):C('Deck hinge knuckle',(xx,s*ya,1.43),.10,.32,2,'X',12,.012)
    if idx==1:
     for xx in np.linspace(x0+.35,x1-.35,6):
      B('Landing corner light',(float(xx),s*(yb-.13),1.455),(.24,.09,.04),6,.012)
     deck_mark((x0+.65,s*(yb-.31)),(x1-.65,s*(yb-.31)),.075,4,1.44)
    # marking lines follow panels, not duplicated
    if idx==0:
     deck_mark((-.8,s*ya),( -.8,s*yb),.11,14,1.434)
   # end fascia per leaf hinges flat against deck underside when packed
   for end,x in [('front',x0),('back',x1)]:
    sign=-1 if end=='front' else 1
    ff=compose(fn,rh((x,0,1.33),'Y',-sign*pi/2,.76,.98))
    with assembly('EndFascia_%s_%s_%s'%(s,idx,end),(x,0,1.33),ff):
     pts=[(x+sign*.17,ylo+.015,.07),(x+sign*.17,yhi-.015,.07),(x,yhi-.015,1.32),(x,ylo+.015,1.32)]
     prism('Fold down end foundation',pts,(-sign*.10,0,0),5,.030);tile('End face armor',pts,(sign,0,.14),1,.05,True)
   if idx==1:
    ff=compose(fn,rh((0,s*yb,1.33),'X',-s*pi/2,.73,.98))
    with assembly('OuterFoundation_%s'%s,(0,s*yb,1.33),ff):
     skirt_face(x0,x1,yb,yb+.17,.075,1.32,s)
    for x in (x0+.55,.70,x1-.55):supports(x,s*(yb-.35),1.17,fn,'DeckJack_%s_%s'%(s,x))
 # Ends central bays also fold down, no exposed trailer wheels in final.
 for end,x in [('front',x0),('back',x1)]:
  sign=-1 if end=='front' else 1
  with assembly('CenterEnd_'+end,(x,0,1.33),rh((x,0,1.33),'Y',-sign*pi/2,.76,.98)):
   pts=[(x+sign*.17,-1.23,.075),(x+sign*.17,1.23,.075),(x,1.23,1.32),(x,-1.23,1.32)]
   prism('Center end foundation',pts,(-sign*.10,0,0),5,.03);tile('End face armor',pts,(sign,0,.14),1,.05,True)
 for s in (-1,1):
  # end fascia covered by deck, outer leaves form solid base perimeter
  B('Trailer side rail',(.975,s*1.12,1.08),(8.42,.15,.24),5,.028)
 # landing H centred and robust octagonal marking spanning deck leaves
 for xx in (-.44,1.10):
  deck_mark((xx,-.92),(xx,.92),.20,14,1.44)
 deck_mark((-.44,0),(1.10,0),.19,14,1.44)
 # tower: original truck fully incorporated, front and flank armor closes down around chassis
 tx=-4.82;roof=2.76
 # nested structural rails behind cab that remain connected to control gallery at all times
 for y in (-.67,.67):
  B('Tower fixed guide',(tx+.33,y,2.45),(.28,.28,1.20),7,.04)
 # upper stem and control tower telescope up from the tractor roof.
 with assembly('TowerLift',(tx,0,roof),st((0,0,-1.78),.29,.79)):
  B('Nested tower column',(tx,0,3.17),(1.18,1.32,2.00),5,.075)
  for s in (-1,1):
   rectpanel(tx,s*.67,3.42,.92,1.22,s,1,True)
   B('Lift rail',(tx+.46,s*.62,3.12),(.15,.15,1.68),2,.022)
  tower_cabin(tx,0,4.62,1.17)
 # Front cover rotates down from roof; rounded windshield completely behind armor.
 fp=(-6.43,0,roof)
 with assembly('TowerFrontFacade',fp,rh(fp,'Y',-pi/2,.42,.80)):
  pts=[(-6.71,-1.33,.08),(-6.71,1.33,.08),(-6.43,1.14,roof),(-6.43,-1.14,roof)]
  prism('Tower front foundation',pts,(.15,0,0),5,.040)
  tile('Front tower armor',pts,(-1,0,.1),1,.085,False)
  badge(-6.64,0,1.84,-1,.35,'front')
  B('Tower access hatch',(-6.73,0,.72),(.09,.70,.90),7,.035)
  B('Tower access door trim',(-6.79,0,.72),(.025,.56,.77),5,.015)
 for s in (-1,1):
  # telescope side cladding down and slightly outward; cargo-style rocker fascia hides axles
  with assembly('TowerSideFacade_'+str(s),(tx,s*1.34,1.39),st((0,-s*.14,1.04),.41,.84)):
   pts=[(-6.66,s*1.40,.08),(-3.28,s*1.40,.08),(-3.48,s*1.27,2.47),(-6.45,s*1.27,2.47)]
   prism('Tower flank foundation',pts,(0,-s*.13,0),5,.035)
   for xx in (-5.85,-4.78,-3.72):rectpanel(xx,s*1.42,1.16,.94,1.85,s,1,xx==-4.78)
   vent(-3.75,s*1.46,.65,s,.56,.36)
 # broad connection at tractor rear to deck, ground enclosed.
 B('Tower connection sill',(-3.38,0,.69),(.18,2.70,1.17),5,.055)
def lab():
 # Integral long touring coach, not a tractor and trailer.
 x0,x1=-4.45,4.42;w=1.26;z0=.82
 chassis(x0,x1,w,.72);wheels([-3.10,2.38,3.50],1.05,.48,.41)
 # shaped driver cab distinct from military truck, attached to full coach body
 vehicle_cab(-3.44,2.03,1.18,.76,2.93,True)
 # hollow front/rear bulkheads, roof, floor. Slide-out rooms nest inside, not through solid box.
 shell('Coach rear bulkhead',[(3.76,1.23,.82,2.88),(4.30,1.25,.84,2.91),(4.44,1.08,.93,2.66)],1,.055)
 B('Coach lab floor',(.42,0,.90),(7.22,2.41,.23),5,.055)
 B('Continuous touring roof',(.35,0,2.98),(7.86,2.48,.20),1,.085)
 B('Inner center corridor spine',(.42,0,1.92),(6.72,.11,1.82),7,.025)
 for s in (-1,1):
  B('Coach upper window rail',(.35,s*1.20,2.72),(7.75,.12,.16),5,.036)
  B('Coach bottom rocker rail',(.36,s*1.19,.88),(7.70,.14,.22),5,.04)
  # integrated slide rails extend from body under both side rooms
  for x in (-2.30,-.45,1.44,3.20):
   B('Fixed rectangular extension guide',(x,s*.62,1.10),(.19,1.20,.20),7,.035)
  # expanded room physically nests inside core. Each is a full rigid room with roof, floor and inset windows.
  a,b=-2.56,3.66;yi,yo=s*1.27,s*2.57;yc=(yi+yo)/2
  fn=st((0,-s*1.30,0),.12,.68)
  with assembly('LabSlideRoom_'+str(s),(.60,s*1.27,1.00),fn):
   B('Room floor',(.55,yc,1.08),(b-a,1.30,.24),5,.055)
   B('Room roof',(.55,yc,2.74),(b-a,1.30,.20),1,.060)
   B('Room inner bulkhead',(.55,yi,1.91),(b-a,.12,1.62),7,.035)
   for xx in (a+.08,b-.08):B('Room end wall',(xx,yc,1.93),(.18,1.30,1.64),1,.075)
   # lower armor belt and upper frame; glazed front, inner workstations visible as subtle display panels
   B('Window sill',(.55,yo,1.48),(b-a,.16,.22),5,.045)
   B('Armored lower flank',(.55,yo,1.23),(b-a,.16,.28),1,.050)
   B('Room upper fascia',(.55,yo,2.54),(b-a,.16,.19),5,.035)
   for j in range(5):
    x=a+.62+j*1.24
    B('Panoramic window recessed gasket',(x,yo,2.02),(1.18,.12,.86),7,.055)
    B('Smoked laboratory glass',(x,yo+s*.073,2.02),(1.02,.035,.71),12,.045)
    # reflection stripe and monitor silhouette contained on glass, not large excessive lights
    B('Glazing reflected horizon',(x,yo+s*.096,2.28),(.83,.009,.035),2,.006)
    B('Subdued cyan console strip',(x-.25,yo+s*.096,1.84),(.36,.009,.055),12,.008)
    rectpanel(x,yo+s*.10,1.24,1.08,.23,s,1,j in (0,4))
    if j in (0,4):B('Orange corner framing',(x+(-.46 if j==0 else .46),yo+s*.075,2.02),(.13,.12,.98),4,.022)
   for xx in (-2.30,-.45,1.44,3.20):
    B('Moving rail outer stage',(xx,s*1.93,1.05),(.15,1.36,.15),2,.027)
    B('Rail orange latch',(xx,s*2.43,1.00),(.22,.18,.12),4,.018)
   # structural detail / service hatches on roof
   for xx in (-1.72,1.9):
    B('Roof ventilation module',(xx,yc,2.89),(.67,.74,.15),5,.04)
    for j in range(5):B('Roof grille',(xx-.23+j*.115,yc,2.98),(.035,.57,.018),7,.004)
  # support jacks carry weight outboard, stay retracted inside room floor in packed mode
  for x in (-2.16,-.25,1.67,3.28):supports(x,s*2.34,1.01,fn,'LabJack_%s_%s'%(s,x))
  # Lower wall skirt sits on outside edge and folds up to hide wheels only when deployed.
  with assembly('LabLowerSkirt_'+str(s),(.55,s*2.55,.97),compose(fn,st((0,0,.64),.68,.98))):
   for j in range(5):
    x=a+.64+j*1.24
    B('Sliding under-room plinth',(x,s*2.48,.53),(1.19,.16,.81),5,.045)
    rectpanel(x,s*2.57,.54,1.06,.61,s,1,j%2==0)
 # lab forward door facade stored above coach windshield; deploy drops and disguises cab.
 fp=(-4.48,0,2.90)
 with assembly('LabEntryFacade',fp,rh(fp,'Y',-pi/2,.31,.77)):
  B('Entrance portal frame',(-4.57,0,1.77),(.23,2.46,2.36),5,.075)
  B('Central inset doorway',(-4.71,0,1.41),(.10,1.18,1.72),7,.045)
  for s in (-1,1):
   B('Door leaf',(-4.77,s*.25,1.41),(.08,.47,1.52),1,.035)
   B('Vertical door grip',(-4.83,s*.078,1.38),(.03,.035,.34),2,.009)
   B('Portal orange accent',(-4.74,s*.92,1.78),(.065,.19,1.86),4,.024)
  B('Portal crown',(-4.75,0,2.57),(.14,1.47,.40),1,.055)
  badge(-4.84,0,2.60,-1,.33,'front');lamp(-4.88,0,2.25,'X',.53,.08)
 # stair tread assembly folds up against portal bottom into vehicle front, then extends onto ground
 p=(-4.75,0,.68)
 with assembly('EntryStairs',p,compose(rh(fp,'Y',-pi/2,.31,.77),rh(p,'Y',-pi*.48,.78,1))):
  for j in range(4):
   B('Steel stair tread',(-5.47+j*.21,0,.13+j*.16),(.23,1.27,.15),5,.025)
   B('Stair nosing',(-5.56+j*.21,0,.21+j*.16),(.04,1.22,.026),4,.007)
  for s in (-1,1):
   line('Handrail lower',(-5.50,s*.68,.18),(-5.50,s*.68,.73),.035,2);line('Handrail upper',(-4.82,s*.68,.66),(-4.82,s*.68,1.19),.035,2)
   line('Stair rail',(-5.50,s*.68,.73),(-4.82,s*.68,1.19),.032,2)
 # Cab side cladding flat panels close over the remaining side glazing and wheels; front and rear appear architectural.
 for s in (-1,1):
  with assembly('FrontWingCover_'+str(s),(-3.54,s*1.38,1.72),st((1.06,-s*.16,.64),.38,.83)):
   B('Forward armor wall',(-3.51,s*1.34,1.62),(1.91,.16,2.24),5,.06)
   rectpanel(-3.57,s*1.44,1.66,1.58,1.88,s,1,True)
  with assembly('RearLowerFacade_'+str(s),(4.02,s*1.34,.64),st((0,-s*.03,.79),.67,.99)):
   B('Rear side foundation panel',(4.01,s*1.30,.51),(.77,.15,.87),5,.045)
   rectpanel(4.01,s*1.39,.51,.68,.70,s,1,True)
 with assembly('RearGroundFacade',(4.47,0,1.02),st((0,0,.91),.68,.99)):
  B('Rear facade',(4.48,0,.58),(.17,2.42,1.05),5,.05)
  for s in (-1,1):lamp(4.39,s*.91,.42,'X',.22,.07)
 # Fixed rooftop mechanical utility and a retractable research antenna.
 for x in (-1.64,1.46,3.0):
  B('Central roof equipment',(x,0,3.12),(.72,.93,.22),5,.045)
  for j in range(5):B('Ventilation slit',(x-.24+j*.12,0,3.246),(.034,.65,.025),7,.006)
 with assembly('ResearchMast',(.15,0,3.12),st((0,0,-.73),.72,1)):
  C('Nested scanner mast',(.15,0,3.67),.11,1.10,2,'Z',12)
  C('Research scanner head',(.15,0,4.17),.29,.17,5,'Z',20)
  C('Scanner status ring',(.15,0,4.28),.25,.06,6,'Z',20)
 for s in (-1,1):antenna(3.43,s*.63,3.04,.48)
 # parabolic small dish, folded on roof, erects by hinge
 p=(2.15,0,3.19)
 with assembly('ResearchDish',p,rh(p,'Y',pi*.45,.68,.98)):
  C('Dish pedestal',(2.15,0,3.34),.16,.30,5,'Z',12)
  # concave dish with solidified metal surface
  vs=[];seg=24
  for rr in (0.04,.38,.72,1):
   for i in range(seg):
    a=2*pi*i/seg;vs.append((2.15+.52*rr*cos(a),.52*rr*sin(a),3.58+.18*rr*rr))
  faces=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(3) for i in range(seg)]
  o=mesh('Concave research antenna',vs,faces,M[2],.0);fix_normals(o);m=o.modifiers.new('Dish metal skin','SOLIDIFY');m.thickness=.035
  line('Dish feed',(2.15,0,3.58),(2.15,0,3.96),.035,5);C('Feed cap',(2.15,0,3.96),.08,.08,7,'Z',12)
def turret(advanced):
 # Lower/wider shell and compact box; separate realistic transport cab, then fully obscured.
 # Standard 4-wheel; Advanced 6-wheel, heavier and broader.
 L=6.75 if advanced else 5.10;w=1.28 if advanced else 1.05
 xfront=-L/2;xback=L/2;cablen=2.04 if advanced else 1.72
 cabx=xfront+cablen/2+.1;split=xfront+cablen+.16;corex=(split+xback)/2
 ztop=2.84 if advanced else 2.50;h=ztop-.20
 r=.52 if advanced else .43;axles=[xfront+1.04,xback-1.68,xback-.67] if advanced else [xfront+.92,xback-.84]
 chassis(xfront,xback,w,.71);wheels(axles,w*.88,r,.42 if advanced else .34)
 vehicle_cab(cabx,cablen,w*.90,.72,1.98 if advanced else 1.79)
 # fixed cargo support bed and nested lifting collar, dark cavity instead of a solid blocking box
 B('Container floor',(corex,0,1.01),(xback-split-.12,2*w,.24),7,.055)
 for s in (-1,1):
  B('Cargo corner post',(xback-.15,s*(w-.13),1.70),(.18,.18,1.30),5,.04)
  B('Box upper rail',(corex,s*(w-.12),ztop-.11),(xback-split-.15,.19,.17),5,.035)
 # Offset central column nearer geometric center, no floating upper head.
 px=corex-.30
 C('Pedestal foundation',(px,0,1.16),w*.64,.34,7,'Z',16,.045)
 C('Nested fixed guide',(px,0,(1.13+ztop)/2),w*.43,ztop-1.13,5,'Z',12,.035)
 lift=1.70 if advanced else 1.48
 with assembly('TurretLift',(px,0,ztop),st((0,0,-lift),.28,.77)):
  C('Telescopic column',(px,0,ztop+.25),w*.34,1.25,2,'Z',12,.045)
  C('Upper collar',(px,0,ztop+.74),w*.55,.27,7,'Z',16,.040)
  for a in range(8):
   th=a*pi/4
   B('Raised guide rib',(px+w*.36*cos(th),w*.36*sin(th),ztop+.37),(.14,.20,1.02),5,.026,(0,0,th))
  for s in (-1,1):
   C('Orange collar locator',(px,s*w*.46,ztop+.65),.065,.08,4,'Y',8)
 # broad angular emitter head, single original abstract amber optical face, not real weapon engineering.
 z=ztop+1.05;headlen=2.25 if advanced else 1.62;hw=1.04 if advanced else .77
 with assembly('TurretHead',(px,0,z),st((0,0,-lift),.28,.77),yaw=True):
  rs=[(px-headlen*.58,hw*.65,z-.26,z+.26),(px-headlen*.42,hw*.88,z-.34,z+.38),(px+.29*headlen,hw,z-.36,z+.41),(px+.50*headlen,hw*.72,z-.25,z+.30)]
  _,vs=shell('Faceted emitter head',rs,1,.055)
  fx=rs[0][0]-.028
  # octagonal dark front flank, raised border and amber visual band
  pts=[(fx,-hw*.54,z-.15),(fx,hw*.54,z-.15),(fx,hw*.64,z-.07),(fx,hw*.64,z+.13),(fx,hw*.54,z+.20),(fx,-hw*.54,z+.20),(fx,-hw*.64,z+.12),(fx,-hw*.64,z-.07)]
  prism('Emitter dark rim',pts,(-.08,0,0),7,.026)
  B('Fictional amber emitter aperture',(fx-.095,0,z+.025),(.035,hw*.92,.14 if advanced else .095),6,.011)
  for i in range(7 if advanced else 3):
   yy=(i-(3 if advanced else 1))*hw*.11
   B('Amber luminous break',(fx-.118,yy,z+.025),(.012,.065,.12 if advanced else .072),10,.006)
  for s in (-1,1):
   j=1;i=1 if s<0 else 5
   pts=[vs[j*8+i],vs[j*8+(i+1)%8],vs[(j+1)*8+(i+1)%8],vs[(j+1)*8+i]]
   tile('Integrated angular side cheek',pts,(0,s,0),5,.065,True)
   B('Rear cooling recess',(px+.28*headlen,s*hw*.91,z),(.38,.09,.27),7,.035)
   for k in range(4):B('Rear cooling fins',(px+.28*headlen,s*hw*.96,z-.09+k*.06),(.29,.025,.021),2,.004)
   if advanced:
    B('Fire control sensor pod',(px+.37,s*.68,z+.46),(.37,.33,.24),5,.045)
    C('Dark optical sensor',(px+.18,s*.68,z+.46),.09,.06,12,'X',12)
  B('Top observer module',(px+.13,0,z+.50),(.44,.45,.28),5,.055)
  C('Observer amber optic',(px-.11,0,z+.50),.093,.055,6,'X',14)
  if advanced:antenna(px+.64,.49,z+.40,.57)
 # Deployable octagonal cover perimeter. The side armor starts as rear box side walls,
 # pivots from vertical to slope and translates downward onto ground. Forward cover panels
 # slide from stacked container roof to conceal the whole driving cab.
 ext=w*2.15;zbase=.095
 # angled side walls cover the entire rear and wheel chassis all the way to ground
 for s in (-1,1):
  pv=(0,s*w,ztop)
  # rotate vertical for transport and raise base edge clear of road; compact container walls
  f=compose(st((0,0,.52),.12,.58),rh(pv,'X',-s*math.atan2(ext-w,ztop-zbase),.12,.58))
  with assembly('CargoSideArmor_'+str(s),pv,f):
   # each segment continuous faceted armor with seams
   n=4 if advanced else 3
   for i in range(n):
    a=split+(xback-split)*i/n;b=split+(xback-split)*(i+1)/n
    pts=[(a,s*ext,zbase),(b,s*ext,zbase),(b-.04,s*w,ztop),(a+.04,s*w,ztop)]
    prism('Main container hinged side',pts,(0,-s*.15,0),5,.035)
    tile('Segmented side slope',pts,(0,s,.35),1,.075,i in (0,n-1))
    # horizontal base trim below outer armor, vents above ground
    lamp((a+b)/2,s*(ext+.05),zbase+.22,w=.21,h=.075)
    pts=[V(v) for v in pts];low=[pts[0].lerp(pts[3],.035),pts[1].lerp(pts[2],.035),pts[1].lerp(pts[2],.20),pts[0].lerp(pts[3],.20)]
    tile('Lower reinforced foundation belt',low,(0,s,.14),5,.085,False)
   # rear corners and hinge hardware along top edge
   for xx in np.linspace(split+.18,xback-.18,4):C('Container side hinge',(float(xx),s*w,ztop),.095,.27,2,'X',12,.014)
  # forward side panels stored stacked behind cab then roll down/out; cover side cab and front wheels.
  f2=compose(st((cablen*.59,-s*(ext-w-.13),.79),.20,.66),rh((split,s*w,ztop),'X',-s*.36,.20,.66))
  with assembly('CabSideArmor_'+str(s),(split,s*w,ztop),f2):
   pts=[(xfront-.16,s*ext*.87,zbase),(split+.015,s*ext,zbase),(split+.015,s*w,ztop),(xfront+.27,s*w*.86,ztop-.58)]
   prism('Front flank transforming armor',pts,(0,-s*.14,0),5,.035);tile('Sloped forward base panel',pts,(0,s,.35),1,.075,True)
   vent(xfront+.78,s*(ext*.94),zbase+.34,s,.51,.29)
 # Front upper cover stored on top cargo, slides forward (before closing front apron).
 p=(split,0,ztop+.025)
 roofmove=st((cablen*.95,0,.20),.22,.65)
 with assembly('CabRoofArmor',p,roofmove):
  pts=[(xfront-.04,-w*.86,ztop-.58),(xfront-.04,w*.86,ztop-.58),(split,w,ztop),(split,-w,ztop)]
  prism('Cab armor roof',pts,(0,0,-.14),5,.030);tile('Front roof ceramic',pts,(-.20,0,1),1,.075,True)
 # front fascia hinges down from the moving roof panel. Final nose covers bumper/cab entirely.
 p2=(xfront-.04,0,ztop-.58)
 with assembly('CabFrontArmor',p2,compose(roofmove,rh(p2,'Y',-pi/2,.65,.96))):
  pts=[(xfront-.30,-ext*.87,zbase),(xfront-.30,ext*.87,zbase),(xfront-.04,w*.86,ztop-.58),(xfront-.04,-w*.86,ztop-.58)]
  prism('Front downward armor',pts,(.16,0,0),5,.035);tile('Central front reinforced plate',pts,(-1,0,.19),1,.078,False)
  badge(xfront-.24,0,(ztop-.58)*.67,-1,.34 if advanced else .26,'front')
  for s in (-1,1):
   lamp(xfront-.37,s*ext*.6,zbase+.24,'X',.24,.08)
 # Rear end cover stows upright on box then drops to ground.
 with assembly('RearArmor',(xback,0,ztop),compose(st((-.06,0,.55),.15,.62),rh((xback,0,ztop),'Y',.20,.15,.62))):
  pts=[(xback+.21,-ext,zbase),(xback+.21,ext,zbase),(xback,-w,ztop),(xback,w,ztop)]
  prism('Rear closure',pts,(-.15,0,0),5,.035);tile('Rear armored face',pts,(1,0,.12),1,.055,True)
 # Retained armored roof, central shutters slide aside before the lift rises.
 hole=w*.47
 with assembly('CargoRoofRing',(px,0,ztop),st((0,0,.52),.08,.27)):
  for a,b in [(split,px-hole),(px+hole,xback)]:
   if b>a:
    pts=[(a,-w,ztop),(b,-w,ztop),(b,w,ztop),(a,w,ztop)]
    prism('Armored roof bridge',pts,(0,0,-.15),5,.03)
    tile('Roof bridge inset',pts,(0,0,1),1,.045,False)
  for side in (-1,1):
   yy=side*(w+hole)/2
   B('Side roof ring',(px,yy,ztop-.045),(hole*2,w-hole,.16),5,.03)
   B('Recessed rail',(px,yy,ztop+.05),(hole*1.8,.10,.045),7,.012)
 for side in (-1,1):
  with assembly('CargoShutter_'+str(side),(px,side*hole,ztop),st((0,-side*hole,.52),.12,.28)):
   B('Retracting shutter',(px,side*1.5*hole,ztop+.12),(2*hole,hole,.14),1,.035)
   B('Shutter reinforcing rib',(px,side*1.5*hole,ztop+.20),(hole*1.65,.10,.045),5,.011)
 # Four outrigger supports with telescopic foot and exposed angular upper jack in deployed mode
 for s in (-1,1):
  for x in (xfront+.61,xback-.62):
   p=(x,s*(ext-.05),.28)
   with assembly('Stabilizer_%s_%s'%(s,x),p,st((0,-s*(ext-w+.13),.40),0,.23)):
    B('Ground stabilizer shoe',(x,s*(ext+.16),.10),(.62,.61,.18),5,.055)
    B('Foot upper pad',(x,s*(ext+.16),.20),(.44,.46,.085),2,.026)
    line('Articulated jack brace',(x,s*(ext+.16),.22),(x,s*(ext-.35),.81),.14,5)
    line('Exposed steel piston',(x,s*(ext+.04),.32),(x,s*(ext-.27),.72),.071,2)
 # Cover roof gap where cab meets container central riser with a hinged rear upper panel.
 B('Central equipment saddle',(px,0,1.15),(.95,1.45,.31),7,.045)
if role=='heli-hub':hub()
elif role=='mobile-tech-lab':lab()
elif role in ('standard-turret','advanced-turret'):turret(role=='advanced-turret')
else:raise ValueError(role)
# Efficient merge; one atlas, independent rigid assemblies, no duplicate state meshes.
body=merge(sorted([o for o in bpy.data.objects if o.type=='MESH' and o not in used],key=lambda o:o.name),'Airframe')
for g in groups:g['obj']=merge(g.pop('parts'),g['name'],g['pivot'])
bpy.context.view_layer.update()
# Export viewer triangle buffer in packed state, except wheel rotation is initially zero.
buf=bytearray()
def pack(o,world):
 start=len(buf)//16;me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active.data;normal=world.to_3x3()
 for tri in me.loop_triangles:
  for li in tri.loops:
   p=world@me.vertices[me.loops[li].vertex_index].co;n=(normal@me.corner_normals[li].vector).normalized();u,v=uv[li].uv
   col=np.clip(colors[min(N-1,max(0,int(v*N))),min(N-1,max(0,int(u*N))),:3],0,1)
   buf.extend(struct.pack('<hhhbbbBBBHH',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in col),round(u*65535),round(v*65535)))
 return dict(start=start,count=len(buf)//16-start)
bodyrange=pack(body,body.matrix_world)
# 97 samples, 4s deployment. Same transforms across GLB and WebGL.
FRAMES=96;FPS=24;meta=[]
for g in groups:
 o=g['obj'];p=g['pivot'];fn=g['fn'];base=fn(0)
 d={'name':g['name'],'clip':g['clip'],'pivot':list(p),'axis':[0,1,0],'rate':g.get('rate',1)}
 d.update(pack(o,base@T(p)))
 if g['clip']=='Drive':d.update(mode='spin',axis=[0,1,0])
 else:
  d.update(mode='sampled',pivot=[0,0,0],poses=[])
  prev=None
  for i in range(FRAMES+1):
   m=fn(i/FRAMES)@base.inverted();q=m.to_quaternion()
   if prev is not None and q.dot(prev)<0:q.negate()
   prev=q.copy();d['poses'].append([round(v,6) for v in [*m.to_translation(),q.x,q.y,q.z,q.w]])
  if g.get('yaw'):d.update(yaw=True,yawPivot=list(p))
 meta.append(d)
boundpts=[body.matrix_world@Vector(v) for v in body.bound_box]
for g in groups:
 for t in (0,.25,.5,.75,1):
  m=g['fn'](t)@T(g['pivot'])
  boundpts.extend(m@Vector(v) for v in g['obj'].bound_box)
bounds=[[round(min(v[i] for v in boundpts),3) for i in range(3)],[round(max(v[i] for v in boundpts),3) for i in range(3)]]
out=os.path.join(ROOT,'models',name)
open(out+'.js','w').write('window.VV_GZIP_MESHES=window.VV_GZIP_MESHES||{};window.VV_GZIP_MESHES['+json.dumps(name)+']='+json.dumps(base64.b64encode(gzip.compress(buf,compresslevel=6)).decode())+';window.VV_ARTICULATIONS=window.VV_ARTICULATIONS||{};window.VV_ARTICULATIONS['+json.dumps(name)+']='+json.dumps(dict(body=bodyrange,groups=meta,track=None,duration=4,bounds=bounds),separators=(',',':'))+';')
# Shared atlas 512 for RTS; texture details retain exact same original material family.
atlas.unpack(method='REMOVE');atlas.scale(512,512);atlas.filepath_raw='/tmp/v2-building-atlas-'+role+'.png';atlas.file_format='PNG';atlas.save();atlas.pack()
open(out+'-atlas.png','wb').write(bytes(atlas.packed_file.data))
scene=bpy.context.scene;scene.frame_start=0;scene.frame_end=FRAMES;scene.render.fps=FPS
animations={}
for g in groups:
 o=g['obj'];fn=g['fn'];p=g['pivot'];o.rotation_mode='QUATERNION'
 rows=[];prev=None
 for i in range(FRAMES+1):
  m=fn(i/FRAMES)@T(p);q=m.to_quaternion()
  if prev is not None and prev.dot(q)<0:q.negate()
  prev=q.copy();loc=m.to_translation();rows.append((loc,q.copy()))
  o.location=loc;o.rotation_quaternion=q;o.keyframe_insert('location',frame=i,group=o.name);o.keyframe_insert('rotation_quaternion',frame=i,group=o.name)
 action=o.animation_data.action;action.name=g['clip']+' / '+o.name
 for fc in action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 o.animation_data.action=None;tr=o.animation_data.nla_tracks.new();tr.name=g['clip'];tr.strips.new(g['clip'],0,action)
 animations[o.name]=(g['clip'],rows)
scene.frame_set(FRAMES)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',export_animations=False,export_apply=False)
# Explicit clips, no scale channels, GLB defaults deployed. Same animation poses as Blender.
p=out+'.glb';raw=open(p,'rb').read();n=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+n]);bn=struct.unpack_from('<I',raw,20+n)[0];binary=bytearray(raw[28+n:28+n+bn]);basis=Matrix(((1,0,0),(0,0,1),(0,-1,0)))
def acc(rows,typ,limits=False):
 ar=[float(x) for row in rows for x in row];start=len(binary);binary.extend(struct.pack('<'+'f'*len(ar),*ar));v=len(gltf['bufferViews']);gltf['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(ar)*4))
 a=len(gltf['accessors']);d=dict(bufferView=v,componentType=5126,count=len(rows),type=typ)
 if limits:d.update(min=[rows[0][0]],max=[rows[-1][0]])
 gltf['accessors'].append(d);return a
time=acc([[j/FPS] for j in range(FRAMES+1)],'SCALAR',True);clips={}
def append_channel(clip,node,path,vals,typ):
 a=clips.setdefault(clip,dict(name=clip,channels=[],samplers=[]));si=len(a['samplers']);a['samplers'].append(dict(input=time,output=acc(vals,typ),interpolation='LINEAR'));a['channels'].append(dict(sampler=si,target=dict(node=node,path=path)))
for idx,node in enumerate(gltf['nodes']):
 if node.get('name') not in animations:continue
 clip,rows=animations[node['name']];locs=[];qs=[];prev=None
 for loc,q in rows:
  locs.append(basis@loc);r=(basis@q.to_matrix()@basis.inverted()).to_quaternion()
  if prev is not None and r.dot(prev)<0:r.negate()
  prev=r.copy();qs.append((r.x,r.y,r.z,r.w))
 for path,vals,typ in [('translation',locs,'VEC3'),('rotation',qs,'VEC4')]:
  if all(sum(abs(x-y) for x,y in zip(vals[0],v))<.00001 for v in vals):continue
  append_channel(clip,idx,path,vals,typ)
  if clip=='Deploy':append_channel('Pack',idx,path,list(reversed(vals)),typ)
 if node.get('name')=='TurretHead':
  vals=[]
  for j in range(FRAMES+1):
   a=2*pi*j/FRAMES;q=Quaternion((0,1,0),a);vals.append((q.x,q.y,q.z,q.w))
  append_channel('TurretTurn',idx,'rotation',vals,'VEC4')
gltf['animations']=[a for a in clips.values() if a['channels']];gltf['buffers'][0]['byteLength']=len(binary)
j=json.dumps(gltf,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4);binary.extend(b'\0'*((-len(binary))%4))
open(p,'wb').write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
print('EXPORTED',name,len(buf)//48,'triangles',[(a['name'],len(a['channels'])) for a in gltf['animations']],flush=True)
# Studio render: same camera and material response for packed, intermediate, final.
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=False;scene.render.resolution_x=720;scene.render.resolution_y=480;scene.render.resolution_percentage=100
if not scene.world:scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.105,.105,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
scene.frame_set(FRAMES);bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(v) for o in bpy.data.objects if o.type=='MESH' for v in o.bound_box];lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)));target=(lo+hi)/2;scale=max(hi.x-lo.x,hi.y-lo.y,(hi.z-lo.z)*1.4)*1.29
print('DEPLOYED bounds',list(lo),list(hi),flush=True)
for loc,power in [((-8,-10,14),3600),((4,9,10),2700),((8,-8,13),2600)]:
 bpy.ops.object.light_add(type='AREA',location=target+V(loc));l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=9;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
for v,f,ang in [('preview',FRAMES,(-11,-15,10)),('rear',FRAMES,(14,9,6)),('top',FRAMES,(0,0,14)),('packed',0,(-11,-15,10)),('transform',48,(-11,-15,10))]:
 scene.frame_set(f);bpy.context.view_layer.update()
 verts=[o.matrix_world@Vector(v) for o in bpy.data.objects if o.type=='MESH' for v in o.bound_box]
 c=(Vector(tuple(min(v[i] for v in verts) for i in range(3)))+Vector(tuple(max(v[i] for v in verts) for i in range(3))))/2
 cam.location=c+V(ang);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 q=cam.rotation_euler.to_quaternion();right=q@V((1,0,0));up=q@V((0,1,0))
 cam.data.ortho_scale=max(max(abs((v-c).dot(right)) for v in verts)*2,max(abs((v-c).dot(up)) for v in verts)*3)*1.12
 scene.render.filepath=os.path.join(ROOT,'previews',name+'-'+v+'.png');bpy.ops.render.render(write_still=True)
print('FINISHED',name,flush=True)
