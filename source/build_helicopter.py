"""Original fictional AH-327 Vanguard visual game asset, from approved four-view concept.
Front -X, up Z in authoring space; export to glTF/Godot with default Y-up conversion.
Three mesh assemblies, packed atlas, independent rotor pivots and looping rotor clip.
"""
import os,sys,math,bpy,numpy as np,struct,base64,json
from mathutils import Vector,Matrix
from math import sin,cos,pi
here=os.path.dirname(__file__)
exec(open(os.path.join(here,'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0])
# Reuse the faction atlas pipeline and efficient mesh merging.
s=open(os.path.join(here,'build_vehicles_refined.py')).read()
exec(s[s.index('def merge('):s.index('def details()')])
swatches[1]=('Earth brown armored ceramic',(.40,.333,.26),.45,.64)
swatches[5]=('Warm brown steel',(.30,.24,.18),.52,.62)
swatches[4]=('Vanguard orange markings',(.82,.34,.075),.18,.59)
swatches += [('Smoke-blue cockpit glazing',(.105,.142,.16),.32,.29),('Navigation red',(.61,.10,.045),.1,.45),('Ivory insignia',(.86,.80,.68),.12,.58)]
bpy.ops.wm.read_factory_settings(use_empty=True);reset();mats()
name='vanguard-attack-helicopter'
def B(n,c,d,k=1,b=.035,rot=None):return box(n,c,d,M[k],b,rot)
def C(n,p,r,d,k=2,axis='Z',v=24,b=.015):return cyl(n,p,r,d,M[k],axis,v,b)
def line(n,a,b,r,k=2):
 a,b=Vector(a),Vector(b);d=b-a;o=C(n,(a+b)/2,r,d.length,k,'Z',12,.004);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def prism(n,poly,shift,k=1,b=.025):
 pts=[Vector(p) for p in poly];L=len(pts);verts=pts+[p+Vector(shift) for p in pts];faces=[tuple(range(L-1,-1,-1)),tuple(range(L,L*2))]+[(i,(i+1)%L,(i+1)%L+L,i+L) for i in range(L)]
 o=mesh(n,verts,faces,M[k],b);fix_normals(o);return o
def ring(x,w,zlo,zhi):
 h=zhi-zlo;return [Vector((x,y,z)) for y,z in [(-w*.68,zlo),(-w,zlo+h*.23),(-w,zlo+h*.68),(-w*.65,zhi),(w*.65,zhi),(w,zlo+h*.68),(w,zlo+h*.23),(w*.68,zlo)]]
def shell(n,rs,k=1,b=.04):
 vs=sum([ring(*r) for r in rs],[]);faces=[tuple(range(7,-1,-1))]+[(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(len(rs)-1) for i in range(8)]+[tuple(range((len(rs)-1)*8,len(rs)*8))]
 o=mesh(n,vs,faces,M[k],b);fix_normals(o);return o,vs
def plate(n,pts,normal,k=1,inset=.90,depth=.025):
 p=[Vector(x) for x in pts];cen=sum(p,Vector())/len(p);norm=Vector(normal).normalized();p=[cen+(q-cen)*inset+norm*.014 for q in p];return prism(n,p,norm*depth,k,.012)
# Continuous angular airframe, two stage tandem cockpit, tapered tail.
rs=[(-5.65,.42,1.15,1.65),(-5.18,.68,.94,2.0),(-4.42,.84,.86,2.42),(-3.52,.88,.86,3.10),(-2.54,.99,.88,3.26),(-1.50,1.06,.87,3.82),(-.38,1.18,.83,3.92),(1.05,1.17,.98,3.65),(2.18,.80,1.25,2.88),(3.10,.51,1.75,2.48)]
o,verts=shell('Continuous armored fuselage',rs,1,.038)
# Glazing follows actual facets, divided with thick frame and gasket.
for j in (2,3,4,5):
 for i in (2,3,4):
  if j==3 and i==3:continue
  pts=[verts[j*8+i],verts[j*8+(i+1)%8],verts[(j+1)*8+(i+1)%8],verts[(j+1)*8+i]]
  n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized();center=sum(pts,Vector())/4
  if n.dot(Vector((0,center.y,center.z-2)))<0:n=-n
  plate('Canopy recessed gasket',pts,n,7,.94,.026)
  plate('Tandem armored glazing',pts,n,12,.83,.053)
  # upper edge subdued reflection, not emissive
  a,b=pts[0],pts[1];p=a.lerp(b,.1);q=a.lerp(b,.9)
  if i!=3:line('Glazing frame edge',p+n*.054,q+n*.054,.024,2)
# Each side shaped armor panels below canopy and rear crew armor, with small rivets.
for side in (-1,1):
 for j in (1,2,3,4,5,6,7,8):
  i=1 if side<0 else 5
  p=[verts[j*8+i],verts[j*8+(i+1)%8],verts[(j+1)*8+(i+1)%8],verts[(j+1)*8+i]];n=Vector((.03,side,0))
  plate('Overlapping flank armor',p,n,1,.91,.045)
  for q in p:
   c=sum(p,Vector())/4;pos=q.lerp(c,.13)+n*.075;C('Flush fastener',pos,.032,.016,2,'Y',10,.003)
 # Orange tapered nose blaze conforms to sloped front face
 p=[(-5.36,side*.57,1.65),(-4.70,side*.76,2.01),(-4.24,side*.86,2.02),(-4.65,side*.81,1.66)]
 plate('Vanguard nose orange blaze',p,(0,side,.10),4,.89,.018)
 # Engine nacelles flank top center; angular inlet and rear exhaust shrouds (visual detailing)
 shell('Turbine outer cowling',[(-.92, .42,2.85,3.50),(-.58,.53,2.80,3.82),(.88,.52,2.83,3.78),(1.78,.40,2.93,3.47)],5,.05)[0].location.y=side*1.03
 B('Dark inlet recess',(-.96,side*1.03,3.19),(.11,.71,.46),7,.045)
 for k in range(6):B('Inlet grille',(-1.03,side*1.03,3.00+k*.068),(.06,.61,.028),2,.008)
 C('Rear exhaust surround',(1.83,side*1.03,3.20),.235,.33,2,'X',20)
 C('Recessed exhaust face',(2.01,side*1.03,3.20),.172,.026,7,'X',20)
 B('Side service panel',(.28,side*1.20,2.34),(.89,.065,.72),5,.05)
 B('Side inset ventilation',(-.90,side*1.13,2.30),(.55,.085,.38),7,.045)
 for k in range(5):B('Vent louver',(-.9,side*1.19,2.16+k*.068),(.46,.035,.026),2,.005)
 # wing slab taper, endcaps and orange marker
 wing=[(-.86,side*.85,2.03),(.93,side*.85,2.04),(.70,side*3.23,1.96),(-.34,side*3.23,1.97)]
 prism('Tapered swept stub wing',wing,(0,0,-.21),1,.055)
 B('Wing outer cap',(.18,side*3.27,1.88),(1.10,.16,.28),5,.055)
 B('Wing amber navigation marker',(-.39,side*2.50,1.91),(.055,.34,.10),4,.016)
 # Stylized fictional stores, silhouette only; no internal or functional design.
 for y in (side*1.88,side*2.77):
  B('External store support',(.12,y,1.64),(.65,.27,.25),5,.045)
 B('Outer fictional pod',(.05,side*2.77,1.32),(1.54,.59,.56),5,.105)
 C('Pod face decorative rim',(-.76,side*2.77,1.32),.262,.12,2,'X',16)
 C('Pod dark visual face',(-.83,side*2.77,1.32),.220,.024,7,'X',16)
 for angle in range(6):
  a=angle*pi/3;C('Decorative port',(-.85,side*2.77+.132*cos(a),1.32+.132*sin(a)),.049,.016,3,'X',10,.004)
 C('Decorative central port',(-.85,side*2.77,1.32),.049,.016,3,'X',10,.004)
 for dz in (-.12,.12):
  for dy in (-.12,.12):
   y=side*1.88+dy;z=1.30+dz
   C('Fictional inner store',(.06,y,z),.12,1.25,2,'X',16)
   ell('Rounded store tip',(-.58,y,z),(.15,.118,.118),M[5]);C('Orange store accent',(-.36,y,z),.123,.06,4,'X',16)
 # Main wheeled landing gear, visible diagonal struts.
 line('Main landing strut',(.85,side*.86,1.08),(1.16,side*1.48,.43),.083,2)
 line('Landing brace',(.32,side*.90,1.10),(1.16,side*1.48,.43),.05,5)
 C('Main tire',(1.16,side*1.48,.43),.38,.26,3,'Y',32,.04)
 C('Wheel rim',(1.16,side*1.625,.43),.245,.04,2,'Y',24)
 C('Axle hub',(1.16,side*1.65,.43),.102,.045,5,'Y',16)
 for s in (-1,1):
  pass
# Belly and nose sensor module; landing nose wheel.
B('Ventral armored keel',(-1.55,0,.84),(4.5,1.16,.22),5,.10)
C('Sensor mounting swivel',(-4.95,0,.89),.30,.16,2)
B('Optical sensor housing',(-4.95,0,.61),(.56,.64,.48),5,.12)
for y,z,r in [(-.15,.66,.136),(.13,.68,.088),(.12,.48,.06)]:
 C('Optics rim',(-5.26,y,z),r+.028,.08,2,'X',20)
 C('Smoked sensor glazing',(-5.31,y,z),r,.035,12,'X',20)
line('Nose gear leg',(-3.35,0,.89),(-3.62,0,.33),.078,2)
line('Nose gear brace',(-3.1,0,.90),(-3.62,0,.33),.044,5)
C('Nose tire',(-3.62,0,.33),.31,.24,3,'Y',32,.035)
for side in (-1,1):C('Nose rim',(-3.62,side*.14,.33),.184,.038,2,'Y',20)
# Long tapering tail boom and swept stabilizer.
tail,tailverts=shell('Tapered tail boom',[(1.90,.69,1.39,2.90),(3.10,.52,1.74,2.50),(4.75,.39,1.94,2.48),(6.25,.25,2.10,2.45),(7.5,.16,2.17,2.42)],1,.025)
fin=[(5.78,0,2.25),(6.9,0,4.0),(7.44,0,4.13),(7.65,0,2.25),(7.44,0,1.38),(6.95,0,1.39)]
prism('Swept vertical tail fin',[(x,-.10,z) for x,y,z in fin],(0,.20,0),1,.04)
for side in (-1,1):
 prism('Orange tail identification',[(6.38,side*.116,2.78),(6.85,side*.116,3.58),(7.13,side*.116,3.60),(6.90,side*.116,2.78)],(0,side*.013,0),4,.008)
 prism('Horizontal tail stabilizer',[(5.85,side*.18,2.43),(7.12,side*.18,2.43),(7.29,side*1.28,2.39),(6.25,side*1.28,2.39)],(0,0,-.10),1,.028)
 for j in (1,2,3):
  i=1 if side<0 else 5;pts=[tailverts[j*8+i],tailverts[j*8+(i+1)%8],tailverts[(j+1)*8+(i+1)%8],tailverts[(j+1)*8+i]]
  plate('Tail access panel',pts,(0,side,0),1,.91,.018)
 # two painted diagonals on tail boom (follow its taper)
 for x in (2.65,3.07):
  def wy(xx):return .62-(xx-2.2)*.12
  p=[(x,side*wy(x),2.02),(x+.18,side*wy(x+.18),2.02),(x+.48,side*wy(x+.48),2.48),(x+.30,side*wy(x+.30),2.48)]
  plate('Orange faction stripes',p,(0,side,0),4,.97,.014)
# Geometric insignia on broad sides and top. Text on fuselage mesh.
def lettering(n,txt,p,rot,size):
 cu=bpy.data.curves.new(n,'FONT');cu.body=txt;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';obj=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(obj);obj.location=p;obj.rotation_euler=rot;obj.data.materials.append(M[14]);active(obj);bpy.ops.object.convert(target='MESH');return bpy.context.object
for side in (-1,1):
 # left text faces outward -Y; right text faces outward +Y
 lettering('Faction marking','VANGUARD',(.36,side*1.244,1.97),(pi/2,0,0 if side<0 else pi),.20)
 lettering('Aircraft identifier','AH-327',(3.80,side*.49,2.34),(pi/2,0,0 if side<0 else pi),.22)
 # triangular chevron on broad rear panel
 y=side*1.252
 for a,b in [((.01,y,2.77),(.59,y,2.77)),((.59,y,2.77),(.30,y,2.34)),((.30,y,2.34),(.01,y,2.77))]:line('Vanguard delta insignia',a,b,.027,14)
B('Rear orange signal',(2.16,0,2.66),(.06,.40,.12),4,.018)
C('Dorsal main mast base',(-.08,0,3.88),.51,.22,5,'Z',24)
C('Mast bearing',(-.08,0,4.07),.36,.30,2,'Z',24)
C('Main rotor fixed shaft',(-.08,0,4.34),.13,.53,2,'Z',20)
C('Tail shaft fixed housing',(7.24,-.05,3.84),.19,.25,5,'Y',20)
# Whip aerial.
C('Tail aerial base',(5.13,0,2.50),.092,.15,5)
line('Tail radio aerial',(5.13,0,2.57),(5.13,0,3.45),.018,2)
body_parts=list(o for o in bpy.data.objects if o.type=='MESH')
mainpivot=(-.08,0,4.52);tailpivot=(7.24,-.24,3.84)
C('Rotor central hub',mainpivot,.37,.22,2,'Z',24)
C('Orange rotor top cap',(mainpivot[0],0,4.68),.28,.13,4,'Z',16)
for j in range(4):
 a=pi/4+j*pi/2;u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0));p=Vector(mainpivot)
 def pp(r,w,z=0):return p+u*r+v*w+Vector((0,0,z))
 line('Rotor blade root',pp(.26,0),pp(.96,0),.105,2)
 prism('Tapered graphite main rotor blade',[pp(.88,-.15),pp(1.38,-.20),pp(6.12,-.14),pp(6.22,.08),pp(1.44,.27),pp(.88,.15)],(0,0,.075),7,.018)
 prism('Orange main blade tip',[pp(5.77,-.138,.079),pp(6.12,-.14,.079),pp(6.22,.08,.079),pp(5.85,.102,.079)],(0,0,.009),4,.004)
main_parts=[o for o in bpy.data.objects if o.type=='MESH' and o not in body_parts]
C('Tail rotor hub',tailpivot,.19,.18,2,'Y',20)
C('Orange tail hub cap',(tailpivot[0],tailpivot[1]-.11,tailpivot[2]),.115,.05,4,'Y',16)
for j in range(4):
 a=pi/4+j*pi/2;u=Vector((cos(a),0,sin(a)));v=Vector((-sin(a),0,cos(a)));p=Vector(tailpivot)
 def pp(r,w,d=0):return p+u*r+v*w+Vector((0,d,0))
 line('Tail blade root',pp(.13,0),pp(.34,0),.049,2)
 prism('Tail rotor blade',[pp(.29,-.09),pp(1.12,-.115),pp(1.17,.08),pp(.29,.12)],(0,-.065,0),7,.012)
 prism('Tail rotor orange blade tip',[pp(.98,-.11,-.069),pp(1.12,-.115,-.069),pp(1.17,.08,-.069),pp(1.02,.087,-.069)],(0,-.008,0),4,.003)
tail_parts=[o for o in bpy.data.objects if o.type=='MESH' and o not in body_parts and o not in main_parts]
body=merge(body_parts,'Airframe', (0,0,0));main=merge(main_parts,'MainRotor',mainpivot);tailrot=merge(tail_parts,'TailRotor',tailpivot)
bpy.context.view_layer.update()
# Joint range metadata for the lightweight viewer. Both axes rotate around real pivots.
buf=bytearray();ranges=[]
for obj,axis in [(body,None),(main,[0,0,1]),(tailrot,[0,1,0])]:
 me=obj.data;me.calc_loop_triangles();uv=me.uv_layers.active.data;tr=obj.matrix_world;start=len(buf)//16
 for tri in me.loop_triangles:
  for li in tri.loops:
   p=tr@me.vertices[me.loops[li].vertex_index].co;n=me.corner_normals[li].vector;u,w=uv[li].uv
   col=np.clip(colors[min(N-1,int(w*N)),min(N-1,int(u*N)),:3],0,1)
   buf+=struct.pack('<hhhbbbBBBHH',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in col),round(u*65535),round(w*65535))
 if axis:ranges.append(dict(start=start,count=len(buf)//16-start,pivot=list(obj.location),axis=axis))
open(os.path.join(ROOT,'models',name+'.js'),'w').write('window.VV_MESHES=window.VV_MESHES||{};window.VV_MESHES['+json.dumps(name)+']='+json.dumps(base64.b64encode(buf).decode())+';window.VV_ROTORS=window.VV_ROTORS||{};window.VV_ROTORS['+json.dumps(name)+']='+json.dumps(ranges)+';')
open(os.path.join(ROOT,'models',name+'-atlas.png'),'wb').write(bytes(atlas.packed_file.data))
print('TRIANGLES',len(buf)//48,'ROTORS',ranges,flush=True)
# Linear, loopable animation. Same action name groups the two strips on glTF export.
for obj,axis,revs in [(main,2,1),(tailrot,1,3)]:
 obj.rotation_mode='XYZ'
 for f,a in [(1,0),(49,2*pi*revs)]:
  obj.rotation_euler[axis]=a;obj.keyframe_insert(data_path='rotation_euler',frame=f,group=obj.name)
 act=obj.animation_data.action;act.name=obj.name+' Spin'
 for fc in act.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 obj.animation_data.action=None
 tr=obj.animation_data.nla_tracks.new();tr.name='RotorSpin';tr.strips.new('RotorSpin',1,act)
 obj.rotation_euler=(0,0,0)
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=49;scene.render.fps=24;scene.frame_set(1)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'models',name+'.glb'),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_apply=False)
# Studio neutral preview. Render at full scale, no baked rotor blur.
target=Vector((.6,0,2.35))
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=800;scene.render.resolution_y=600;scene.render.resolution_percentage=100
if scene.world is None:scene.world=bpy.data.worlds.new('Neutral studio')
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.16,.16,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
for loc,power,size in [((-12,-14,19),8500,14),((6,11,12),6100,12),((10,-7,15),5400,10)]:
 bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
for view,pos,scale in [('preview',(-14,-18,11),15.8),('front',(-22,0,.0),13.3),('rear',(22,0,0),13.3),('side',(0,-22,0),17.0),('top',(0,0,25),17.0),('rts',(-.8,-.25,.9),44),('rotor',(-14,-18,11),15.8)]:
 scene.frame_set(7 if view=='rotor' else 1);cam.location=target+Vector(pos);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 scene.render.filepath=os.path.join(ROOT,'previews',name+'-'+view+'.png');bpy.ops.render.render(write_still=True)
print('FINISHED',name,flush=True)
