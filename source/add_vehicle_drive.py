"""Preserve original Vanguard refined design; add independent wheels and circulating track links.
Blender forward -X; glTF Y-up. Drive runs in place; gameplay translation is engine-owned.
"""
import os,sys,math,bpy,numpy as np,struct,base64,json
from mathutils import Vector
from math import sin,cos,pi
here=os.path.dirname(__file__)
exec(open(os.path.join(here,'build_vehicles_refined.py')).read().split("kind='tank' if")[0])
kind='tank' if '--tank' in sys.argv else 'apc'
name='vanguard-'+kind+'-refined'
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models','vanguard-'+kind+'.blend'))
armor=bpy.data.materials['Vanguard earth brown'];edge=bpy.data.materials['Secondary armor'];dark=bpy.data.materials['Graphite'];rubber=bpy.data.materials['Rubber'];orange=bpy.data.materials['Burnt orange'];steel=bpy.data.materials['Gunmetal'];glass=bpy.data.materials['Armored glazing'];cloth=bpy.data.materials['Canvas']
mats();turn_objects=set()
if kind=='apc':
 pivot=(-.46,0,2.77)
 prefixes=('Remote station body','Remote gun','Orange ID plate','Optics')
else:
 pivot=(.25,0,2.09)
 prefixes=('Angular turret','Gun mantlet','Main cannon section','Muzzle shadow','Turret rear stowage','Turret orange ID panel','Vanguard emblem','Panoramic sensor','Sensor lens','Antenna base','Radio antenna','Hatch frame','Armored hatch','Hatch handle','Remote station ring','Remote station body','Remote gun','Orange ID plate','Optics')
turn_objects={o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(prefixes)}
details()
# Pick exact original centers, then assign visible tire, tread, rim, hub and its bolts.
centers=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('APC all terrain tire',) if kind=='apc' else ('Road wheel','End sprocket'))]
centers.sort(key=lambda o:(o.location.y,o.location.x))
groups=[[] for o in centers];pivots=[tuple(o.location) for o in centers]
radii=[.68 if kind=='apc' else .49 if o.name.startswith('End sprocket') else .46 for o in centers]
for o in list(bpy.data.objects):
 if o.type!='MESH':continue
 if kind=='tank' and o.name.startswith(('Track shoe','Raised track pad')):
  bpy.data.objects.remove(o,do_unlink=True);continue
 if o.name.startswith(('APC all terrain tire','Raised tire tread','Road wheel','End sprocket','Wheel rim','Hub')) or (kind=='apc' and o.name.startswith('Fastener') and o.location.z<1.1):
  distances=[(o.location.x-x)**2+(o.location.z-z)**2+4*(o.location.y-y)**2 for x,y,z in pivots]
  i=min(range(len(distances)),key=distances.__getitem__);groups[i].append(o)
# Make wheel rotation visible on tank rims with subtle raised bolts.
if kind=='tank':
 for i,(x,y,z) in enumerate(pivots):
  s=1 if y>0 else -1
  for j in range(6):
   a=j*pi/3;rr=radii[i]*.57
   groups[i].append(cyl('Road wheel fastener',(x+rr*cos(a),y+s*(.285 if radii[i]==.46 else .239),z+rr*sin(a)),.044,.045,steel,'Y',10,.006))
moving=set(o for g in groups for o in g)
assert len(groups)==(8 if kind=='apc' else 16) and all(groups)
# Simplified shared track shoe with the same original dimensions and materials.
L=2.82;R=.61;Z=.75;Y=1.48
perimeter=4*L+2*pi*R
links=round(perimeter/.20);pitch=perimeter/links
def track_pose(d,s):
 # Positive cycle moves lower span toward +X: corresponds to vehicle travelling -X.
 d=d%perimeter
 if d<2*L:return (-L+d,s*Y,Z-R),0.
 d-=2*L
 if d<pi*R:
  a=-pi/2+d/R;return (L+R*cos(a),s*Y,Z+R*sin(a)),-d/R
 d-=pi*R
 if d<2*L:return (L-d,s*Y,Z+R),-pi
 d-=2*L;a=pi/2+d/R
 return (-L+R*cos(a),s*Y,Z+R*sin(a)),-pi-d/R
all_objs=[o for o in bpy.data.objects if o.type=='MESH']
for o in all_objs:surface(o)
hull_obj=merge([o for o in all_objs if o not in turn_objects and o not in moving],'Hull • fixed')
turret_obj=merge(sorted(turn_objects,key=lambda o:o.name),'TurretYaw',pivot)
wheel_objs=[]
for i,(g,p) in enumerate(zip(groups,pivots)):
 wheel_objs.append(merge(g,'Wheel_%s_%02d'%('L' if p[1]<0 else 'R',i+1),p))
shoe=None;track_objs=[]
if kind=='tank':
 sh=[box('Track shoe',(0,0,0),(pitch*.98,.59,.12),dark,.012),box('Raised track pad',(0,0,0),(pitch*.55,.61,.135),steel,.008)]
 for o in sh:surface(o)
 shoe=merge(sh,'TrackLinkTemplate')
 for s in (-1,1):
  for j in range(links):
   obj=bpy.data.objects.new('Track_%s_%02d'%('L' if s<0 else 'R',j),shoe.data)
   bpy.context.collection.objects.link(obj)
   obj.location,ang=track_pose(j*pitch,s);obj.rotation_euler.y=ang;track_objs.append((obj,s,j))
# Viewer keeps the hull and turret ranges intact; wheel ranges get pivots, track shoe is drawn
# from one shared local-space template with its moving pose per physical link.
bpy.context.view_layer.update();buf=bytearray();ranges=[]
for obj in [hull_obj,turret_obj]+wheel_objs+([shoe] if shoe else []):
 start=len(buf)//16;me=obj.data;me.calc_loop_triangles();uv=me.uv_layers.active.data;tr=obj.matrix_world
 for t in me.loop_triangles:
  for li in t.loops:
   p=tr@me.vertices[me.loops[li].vertex_index].co;n=me.corner_normals[li].vector;u,w=uv[li].uv
   col=np.clip(colors[min(N-1,int(w*N)),min(N-1,int(u*N)),:3],0,1)
   buf+=struct.pack('<hhhbbbBBBHH',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in col),round(u*65535),round(w*65535))
 ranges.append({'start':start,'count':len(buf)//16-start})
turret_info={**ranges[1],'pivot':list(turret_obj.location)}
drive={'wheels':[{**r,'pivot':list(o.location),'radius':rad} for r,o,rad in zip(ranges[2:2+len(wheel_objs)],wheel_objs,radii)]}
if shoe:
 drive['track']={**ranges[-1],'L':L,'R':R,'Z':Z,'Y':Y,'links':links,'pitch':pitch,'perimeter':perimeter}
 bpy.data.objects.remove(shoe,do_unlink=True)
out=os.path.join(ROOT,'models',name)
with open(out+'.js','w') as f:f.write('window.VV_MESHES=window.VV_MESHES||{};window.VV_MESHES['+json.dumps(name)+']='+json.dumps(base64.b64encode(buf).decode())+';window.VV_TURRETS=window.VV_TURRETS||{};window.VV_TURRETS['+json.dumps(name)+']='+json.dumps(turret_info)+';window.VV_DRIVES=window.VV_DRIVES||{};window.VV_DRIVES['+json.dumps(name)+']='+json.dumps(drive)+';')
open(out+'-atlas.png','wb').write(bytes(atlas.packed_file.data))
# Named independent NLA clips. All Drive tracks share the name so glTF combines channels.
scene=bpy.context.scene;scene.frame_start=0;scene.frame_end=96;scene.render.fps=24
def action(obj,clip,keyframes,channels):
 obj.rotation_mode='XYZ'
 for f,loc,ang,axis in keyframes:
  if 'location' in channels:obj.location=loc;obj.keyframe_insert('location',frame=f,group=obj.name)
  if 'rotation_euler' in channels:
   obj.rotation_euler[axis]=ang;obj.keyframe_insert('rotation_euler',frame=f,group=obj.name)
 a=obj.animation_data.action;a.name=obj.name+' '+clip
 for fc in a.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 obj.animation_data.action=None
 tr=obj.animation_data.nla_tracks.new();tr.name=clip;tr.strips.new(clip,0,a)
 return tr
turret_track=action(turret_obj,'TurretTurn',[(f,None,ang,2) for f,ang in [(0,0),(24,pi/2),(48,pi),(72,3*pi/2),(96,2*pi)]],['rotation_euler'])
# APC loop one wheel revolution; tank track advances integer 14 links (visual seamless loop)
# while road wheels rotate one turn. Godot can use independent pivots for exact runtime distance.
travel=2*pi*.68 if kind=='apc' else pitch*14
duration=48
for obj,rad in zip(wheel_objs,radii):action(obj,'Drive',[(0,None,0,1),(24,None,-pi,1),(48,None,-2*pi,1)],['rotation_euler'])
for obj,s,j in track_objs:
 keys=[];previous=None
 for f in range(duration+1):
  loc,ang=track_pose(j*pitch+travel*f/duration,s)
  if previous is not None:
   while ang-previous>pi:ang-=2*pi
   while ang-previous<-pi:ang+=2*pi
  keys.append((f,loc,ang,1));previous=ang
 action(obj,'Drive',keys,['location','rotation_euler'])
# Reset scene and save editable, neutral pose with both named actions available.
scene.frame_set(0)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True)
if kind=='tank':
 bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',export_animations=False,export_apply=False)
 sys.path.insert(0,here)
 from export_drive_gltf import add_animations
 add_animations(out+'.glb')
else:
 bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_apply=False)
# Capture representative driving pose; keep original neutral/turret renders unchanged except tank side/preview for new uniform links.
turret_track.mute=True;turret_obj.rotation_euler.z=0;scene.frame_set(0)
if kind=='tank':
 for view in ('preview','front','rear','side','rts'):shot(name+'-'+view,view=view)
 turret_obj.rotation_euler.z=pi/2;bpy.context.view_layer.update();shot(name+'-turret',view='preview');turret_obj.rotation_euler.z=0
scene.frame_set(7);turret_obj.rotation_euler.z=0;bpy.context.view_layer.update();shot(name+'-drive',view='preview')
print('DRIVE FINISHED',kind,len(wheel_objs),'wheels',len(track_objs),'track links',len(buf)//48,'unique triangles',flush=True)
