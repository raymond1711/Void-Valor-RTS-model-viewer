"""Generate modular, fictional RTS upgrade art against the approved equipped rigs."""
exec(open(os.path.join(os.path.dirname(__file__),'refine_infantry_identity.py')).read().split('\natlas_repack()',1)[0]) if False else None
import os,sys,math,bpy,numpy as np,struct,json,base64
from mathutils import Vector,Matrix,Quaternion
exec(open(os.path.join(os.path.dirname(__file__),'refine_infantry_identity.py')).read().split('\natlas_repack()',1)[0])
atlas_repack()
base_objects=set(bpy.context.scene.objects)
armor=bpy.data.objects['Fitted ballistic armor']
modules=[]
def B(n,p,d,i,b='Chest',be=.008):
 return tag(box(n,p,d,M[i],be),b)
def finish_module(id,label,tagname=None):
 o=add_rigged(list(groups),id,rig);groups.clear();o['visual_tag']=tagname or id;o['upgrade_node']=id;modules.append((o,label))
 return o
def shell(n,verts,faces,i,b,th=.012):
 o=tag(mesh(n,verts,faces,M[i],0),b);s=o.modifiers.new('Shell','SOLIDIFY');s.thickness=th;be=o.modifiers.new('Edges','BEVEL');be.width=.006;be.segments=1
 return o
# Existing preview pose is precisely the equipped arm pose.
ready={}
track=next((t for t in rig.animation_data.nla_tracks if t.name in ('Ready','Treat','Repair')),None)
if track:
 track.mute=False;bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
 ready={b.name:b.rotation_quaternion.copy() for b in rig.pose.bones if b.name.startswith(('UpperArm','Forearm','Hand'))}
 track.mute=True
pose_reset(rig)
def showready():
 pose_reset(rig)
 for bn,q in ready.items():rig.pose.bones[bn].rotation_quaternion=q
 bpy.context.view_layer.update()
# Fit visual housings to the surface of an existing prop in its actual equipped pose.
def prop_housing(id,label,style):
 weapon=next(o for o in base_objects if o.type=='MESH' and ('removable' in o.name.lower()))
 bone='Chest' if kind in ('shock','enforcer') else 'Hand.R'
 showready();dg=bpy.context.evaluated_depsgraph_get();ev=weapon.evaluated_get(dg);me=ev.to_mesh()
 pts=np.array([list(ev.matrix_world@v.co) for v in me.vertices]);ev.to_mesh_clear()
 center=pts.mean(axis=0);_,_,vv=np.linalg.svd(pts-center,full_matrices=False)
 u=Vector(vv[0]);u.normalize()
 if u.x>0:u=-u
 # Top and lateral directions in equipped view, stable for non-horizontal props.
 top=Vector((0,0,1));top=(top-u*top.dot(u)).normalized();v=top.cross(u).normalized()
 axes=np.array([list(u),list(v),list(top)]);q=pts@axes.T
 lo=q.min(axis=0);hi=q.max(axis=0);length=hi[0]-lo[0]
 t=lo[0]+length*(.64 if style!='optic' else .45)
 subset=q[abs(q[:,0]-t)<length*.15]
 if len(subset)<10:subset=q
 s=float(np.median(subset[:,1]));z=float(np.median(subset[:,2]))
 if style=='optic':z=float(np.quantile(subset[:,2],.87))+.027;d=(length*.23,.078,.073)
 elif style=='underside':z=float(np.quantile(subset[:,2],.13))-.031;d=(length*.34,.090,.082)
 elif style=='heavy':s=float(np.quantile(subset[:,1],.88))+.045;d=(length*.30,.115,.118)
 else:s=float(np.quantile(subset[:,1],.90))+.025;d=(length*.36,.085,.085)
 mat=Matrix((u,v,top)).transposed().to_4x4()
 inv=(rig.pose.bones[bone].matrix@rig.data.bones[bone].matrix_local.inverted()).inverted()
 def part(n,offset,dim,idx):
  p=u*(t+offset[0])+v*(s+offset[1])+top*(z+offset[2])
  o=B(n,(0,0,0),dim,idx,bone,be=.009);o.matrix_world=inv@Matrix.Translation(p)@mat@o.matrix_world
 part('Integrated faceted casing',(0,0,0),d,5)
 part('Oxide armored face',(0,0,d[2]*.38),(d[0]*.78,d[1]*.83,.028),4)
 part('Inset dark end',(d[0]*.46,0,0),(.024,d[1]*.82,d[2]*.83),7)
 part('Small status strip',(0,d[1]*.51,0),(d[0]*.39,.008,.018),6)
 pose_reset(rig);bpy.context.view_layer.update();finish_module(id,label)
if kind=='shock':prop_housing('ST5_grenade_module','ST5 · Grenade Launcher','underside')
if kind=='enforcer':
 for sign,bn in [(-1,'UpperArm.L'),(1,'UpperArm.R')]:
  a,b,_=segments[bn];y=a.y;z=a.z
  verts=[(-.11,y+sign*.09,z+.105),(.115,y+sign*.09,z+.105),(.14,y+sign*.19,z+.06),(.09,y+sign*.22,z-.045),(-.10,y+sign*.22,z-.045),(-.15,y+sign*.19,z+.06)]
  shell('Overlapping reinforced shoulder',verts,[(0,1,2,5),(5,2,3,4)],5,bn,.025)
  B('Oxide shoulder accent',(0,y+sign*.165,z+.083),(.13,.045,.022),4,bn)
 B('Rear reinforced spine shield',(.25,0,1.43),(.085,.24,.31),5)
 finish_module('FE2_heavy_plating','FE2 · Reinforced Armor')
 prop_housing('FE5_heavy_weapon_module','FE5 · Heavy Ordnance','heavy')
if kind=='scout':
 B('Low profile sensor',(.08,-.13,segments['Head'][0].z+.17),(.11,.075,.085),5,'Head')
 B('Sensor glass',(.029,-.168,segments['Head'][0].z+.17),(.033,.014,.042),6,'Head')
 finish_module('SC3_sensor','SC3 · Advanced Sensors')
 a,b,_=segments['Forearm.L'];p=a.lerp(b,.55);p.y-=.057
 B('Compact designator bracer',p,(.075,.075,.127),5,'Forearm.L')
 B('Designator display',p+Vector((-.041,0,.013)),(.013,.052,.065),4,'Forearm.L')
 B('Active target indicator',p+Vector((-.05,0,.035)),(.012,.035,.016),6,'Forearm.L')
 finish_module('SC5_designator','SC5 · Target Designation')
if kind=='marksman':
 prop_housing('MK2_precision_optic','MK2 · Advanced Optic','optic')
 vs=[]
 for j in range(6):
  for i in range(9):
   y=(i-4)*(.052+j*.002)
   vs.append((.296+.085*max(0,1-(y/.27)**2)+.012*j+.012*cos(i*1.6),y,1.55-j*.105))
 fs=[(j*9+i,j*9+i+1,(j+1)*9+i+1,(j+1)*9+i) for j in range(5) for i in range(8)]
 shell('Adaptive camouflage outer mantle',vs,fs,8,'Chest',.007)
 for y in (-.18,.18):B('Mantle clasp',(.24,y,1.56),(.07,.06,.055),5)
 finish_module('MK4_camo_mantle','MK4 · Adaptive Camouflage')
if kind=='medic':
 for sign in (-1,1):
  B('Expanded ivory medical pod',(.36,sign*.205,1.37),(.20,.12,.32),14)
  B('Medical pack inset',(.466,sign*.205,1.37),(.024,.085,.23),5)
  B('Cyan medical seal',(.48,sign*.205,1.44),(.009,.058,.022),6)
 finish_module('FM2_medical_pack','FM2 · Expanded Medical Pack')
 for j in range(3):
  B('Treatment channel housing',(.46,(j-1)*.067,1.57),(.034,.05,.052),7)
  B('Treatment channel indicator',(.481,(j-1)*.067,1.57),(.014,.034,.028),6)
 finish_module('FM5_multi_target_indicator','FM5 · Three-target treatment feedback')
if kind=='engineer':
 prop_housing('CE2_powered_tool','CE2 · Powered Tool','tool')
 for y in (-.155,.155):
  B('Master kit armored case',(.393,y,1.36),(.16,.13,.28),4)
  B('Master kit retaining strip',(.476,y,1.36),(.025,.075,.19),7)
 B('Master kit upper carrier',(.35,0,1.635),(.24,.32,.115),5)
 B('Master kit ochre cap',(.35,0,1.69),(.18,.27,.025),4)
 finish_module('CE5_master_kit','CE5 · Master Kit')
# Helix inlays: choose upper-facing existing armor patches, conform to surface and bone.
helixmat=M[6].copy();helixmat.name='Helix Infusion • restrained amber emission';p=helixmat.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.32,.035,1);p.inputs['Emission Strength'].default_value=.65
for sign in (-1,1):
 candidates=[p for p in armor.data.polygons if p.center.y*sign>.14 and p.center.z>1.41 and p.normal.z>.24 and bone_for(armor,p).startswith(('UpperArm','Chest'))]
 if not candidates:continue
 p=max(candidates,key=lambda p:p.area);c=p.center;n=p.normal.normalized();vec=n.cross(Vector((0,1,0))).normalized();vt=n.cross(vec).normalized()
 # One compact inlay, placed on selected existing armor face.
 o=mesh('Helix armor inlay',[c+n*.006+vec*a+vt*b for a,b in [(-.031,-.009),(.031,-.009),(.031,.009),(-.031,.009)]],[(0,1,2,3)],helixmat,0)
 tag(o,bone_for(armor,p))
if not groups:B('Helix collar inlay',(.15,0,1.58),(.04,.09,.013),6)
finish_module('G07_helix_active','G07 · Helix Infusion','helix_active')
# Capture module geometry for the existing viewer, in exactly its equipped pose.
showready()
def pack(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles();data=bytearray();uv=me.uv_layers.active.data
 for t in me.loop_triangles:
  for li in t.loops:
   v=me.vertices[me.loops[li].vertex_index];p=ev.matrix_world@v.co;n=(ev.matrix_world.to_3x3()@me.corner_normals[li].vector).normalized();u,w=uv[li].uv
   col=colors[min(N-1,max(0,int(w*N))),min(N-1,max(0,int(u*N))),:3]
   data+=struct.pack('<hhhbbbBBB',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in np.clip(col,0,1)))
 ev.to_mesh_clear();return base64.b64encode(data).decode()
kit={'asset':name,'nodes':[{'id':o.name,'label':label,'tag':o['visual_tag'],'mesh':pack(o)} for o,label in modules]}
if kind=='scout':kit['camouflage']='SC4 · Camouflage'
if kind=='marksman':kit['camouflage']='MK4 · Camouflage actief'
# Preview full kit in neutral light, useful for WebGL fallback.
camera_render(name+'-tech-kit-preview',(-3,4,1.3),2.45,res=400)
# Separate kit assets preserve the original rig's rest pose and all bone names.
pose_reset(rig);bpy.context.view_layer.update()
for o in base_objects:
 if o!=rig and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
for t in list(rig.animation_data.nla_tracks):rig.animation_data.nla_tracks.remove(t)
clips={'shock':['GrenadeLauncher'],'enforcer':['DefensiveStanceEnter','DefensiveStanceExit'],'scout':['TargetDesignation'],'marksman':['PrecisionShot'],'medic':['EmergencyTreatment','MultiTargetTreatment'],'engineer':['BarricadeBuild']}[kind]
for clip in clips:
 a=bpy.data.actions.new(clip);rig.animation_data.action=a
 for f in (0,6,12,18,24):
  showready();pb=rig.pose.bones;q=sin(pi*f/24)
  if clip.startswith('Defensive'):
   q=f/24 if clip.endswith('Enter') else 1-f/24
   for side in ('L','R'):
    setrot(pb['Thigh.'+side],(0,1,0),12*q);setrot(pb['Shin.'+side],(0,1,0),-24*q);setrot(pb['Foot.'+side],(0,1,0),12*q)
   pb['Root'].location=pb['Root'].bone.matrix_local.to_3x3().inverted()@Vector((0,0,-.038*q))
   setrot(pb['Chest'],(0,1,0),-5*q)
  elif kind=='shock' or kind=='marksman':setrot(pb['Chest'],(0,1,0),-7*q)
  else:
   local=pb['Forearm.R'].bone.matrix_local.to_3x3().inverted()@Vector((0,1,0))
   pb['Forearm.R'].rotation_quaternion=pb['Forearm.R'].rotation_quaternion@Quaternion(local,math.radians(14*q))
   setrot(pb['Chest'],(0,1,0),-7*q)
  for b in pb:b.keyframe_insert('rotation_quaternion',frame=f,group=b.name);b.keyframe_insert('location',frame=f,group=b.name)
 rig.animation_data.action=None;t=rig.animation_data.nla_tracks.new();t.name=clip;t.strips.new(clip,0,a);t.mute=True
kit['clips']=clips
with open(os.path.join(ROOT,'tech',name+'.js'),'w') as f:f.write('window.VV_TECH_KITS=window.VV_TECH_KITS||{};window.VV_TECH_KITS['+json.dumps(name)+']='+json.dumps(kit)+';')
pose_reset(rig);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
path=os.path.join(ROOT,'tech',name+'-tech-kit')
bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
rig.rotation_euler.z=pi/2
for t in rig.animation_data.nla_tracks:t.mute=False
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=path+'.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_apply=False,export_skins=True,export_extras=True)
print('SUCCESS',name,flush=True)
