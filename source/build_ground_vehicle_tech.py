"""Original, non-functional modular game art for Vanguard Ground Vehicles Tech Tree v1.0."""
import os,sys,math,json,struct,base64,bpy,numpy as np
from mathutils import Vector,Matrix
from math import pi
exec(open(os.path.join(os.path.dirname(__file__),'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0])
name=sys.argv[-1];kind={'vanguard-apc-refined':'apc','vanguard-tank-refined':'tank','vanguard-skyguard':'skyguard','vanguard-thunderstrike-artillery':'artillery'}[name]
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
bpy.context.scene.frame_set(0)
base=set(bpy.context.scene.objects);mountname='LauncherYaw' if kind=='artillery' else 'TurretYaw'
mount=bpy.data.objects[mountname];pivot=mount.location.copy()
swatches[1]=('Earth brown armored ceramic',(.40,.333,.26),.45,.64);swatches[5]=('Warm brown steel',(.30,.24,.18),.52,.62);swatches[4]=('Burnt orange identity',(.72,.32,.11),.28,.6)
swatches += [('Armored bluegrey glass',(.12,.19,.205),.45,.34),('Oxide red lens',(.62,.10,.045),.1,.45),('Insignia and lamp',(.76,.71,.58),.12,.58)]
mats()
# Small kit-specific texture shared by all components; original base textures are untouched.
parts=[];modules=[]
def B(n,p,d,i,b=.045,r=None):
 o=box(n,p,d,M[i],b,r);parts.append(o);return o
def C(n,p,r,d,i,axis='Z',v=12,b=.018):
 o=cyl(n,p,r,d,M[i],axis,v,b);parts.append(o);return o
def done(id,label,tag=None,attachment='hull',motion=None,origin=None):
 global parts
 for o in parts:uv_and_apply(o)
 o=join_objects(parts,id);parts=[]
 p=Vector(origin if origin is not None else (pivot if attachment=='turret' else (0,0,0)))
 # Mesh local origin at named attachment pivot; default world transform matches the actual base.
 bpy.context.view_layer.update();o.data.transform(Matrix.Translation(-p)@o.matrix_world);o.matrix_world=Matrix.Translation(p)
 o['visual_tag']=tag or id.split('_')[0];o['mount']=mountname if attachment=='turret' else 'Hull'
 item={'id':id,'label':label,'tag':o['visual_tag'],'mount':attachment,'pivot':list(p)}
 if motion:item['motion']=motion
 modules.append((o,item));return o
def plate(n,x,y,z,w,h,side):
 B(n,(x,y,z),(w,.18,h),5,.065)
 B('Raised angled ceramic tile',(x,y+side*.085,z+.03),(w*.81,.095,h*.76),1,.038)
 B('Oxide bevel band',(x,y+side*.135,z+h*.26),(w*.61,.023,.06),4,.012)
# Extra silhouette-defining armor and fictional electronics rather than functional weapon engineering.
if kind=='apc':
 for s in (-1,1):
  for x in (-2.4,-1.15,.10,1.35,2.60):plate('Reinforced hull tile',x,s*1.50,1.95,1.13,.53,s)
  B('Reinforced upper rear corner',(3.46,s*1.18,2.60),(.24,.34,.62),5,.05)
 done('AP2_reinforced_hull','AP2 · Reinforced Hull')
 # Closed original hull has no modeled interior; capacity marker is a visible exterior identification.
 for s in (-1,1):
  B('Capacity panel', (2.60,s*1.44,2.48),(.70,.10,.25),7,.025)
  for j in range(8):B('Seat status tile',(2.30+j*.085,s*1.50,2.48),(.055,.016,.085),14,.008)
 done('AP3_capacity_marker','AP3 · Expanded Interior (capacity marker)')
 for s in (-1,1):
  B('Smoke equipment enclosure',(-2.10,s*.91,2.59),(.69,.46,.39),5,.055)
  B('Orange identification face',(-2.10,s*.91,2.80),(.52,.32,.07),4,.022)
  B('Recessed module face',(-2.45,s*.91,2.61),(.09,.32,.23),7,.024)
 done('AP4_smoke_modules','AP4 · Smoke Deployment')
 for s,side in [(-1,'L'),(1,'R')]:
  pos=(1.34,s*1.42,2.42)
  B('Armored opening surround',pos,(1.08,.14,.40),7,.035)
  B('Dark closed recess',(1.34,s*1.51,2.42),(.91,.03,.24),3,.012)
  done('AP5_opening_'+side,'AP5 · Mobile Fire Support','AP5')
  B('Hinged shutter',(1.34,s*1.55,2.45),(.94,.12,.31),1,.04)
  B('Orange shutter lip',(1.34,s*1.61,2.55),(.78,.02,.055),4,.008)
  done('AP5_shutter_'+side,'AP5 · Mobile Fire Support','AP5',motion={'mode':'hinge','axis':[1,0,0],'travel':-s*1.10,'clip':'FireSupportOpen'},origin=(1.34,s*1.51,2.61))
elif kind=='tank':
 # The existing long cannon remains visible; integrated outer identity shroud and angular collar.
 B('Armored cannon jacket',(-2.78,0,2.69),(1.36,.53,.49),5,.09)
 B('Oxide upper cannon armor',(-2.78,0,2.94),(1.12,.37,.11),4,.034)
 B('Graphite collar',(-3.42,0,2.69),(.17,.55,.49),7,.06)
 done('TK2_enhanced_cannon','TK2 · Enhanced Cannon',attachment='turret')
 for s in (-1,1):
  for x in (-2.48,-1.49,-.50,.49,1.48,2.47):plate('Reactive skirt tile',x,s*1.86,1.62,.91,.53,s)
 done('TK3_reactive_hull','TK3 · Reactive Armor','TK3')
 for s in (-1,1):
  for x in (-.90,.06,1.00):plate('Reactive turret tile',x,s*1.51,2.67,.85,.39,s)
 done('TK3_reactive_turret','TK3 · Reactive Armor','TK3','turret')
 for s in (-1,1):
  B('Overdrive status housing',(2.96,s*.99,1.98),(.65,.39,.25),7,.05)
  for j in range(3):B('Amber overdrive indicator',(2.96+j*.18-.18,s*.99,2.12),(.13,.25,.045),6,.01)
 done('TK4_overdrive_indicator','TK4 · Overdrive System')
 for s in (-1,1):
  B('Defensive sensor pod',(1.48,s*1.11,3.04),(.56,.44,.33),5,.06)
  B('Sensor glass',(1.48,s*1.36,3.08),(.30,.09,.16),12,.025)
  B('Amber readiness strip',(1.48,s*1.36,3.19),(.30,.03,.045),6,.008)
 done('TK5_defensive_sensors','TK5 · Active Protection',attachment='turret')
elif kind=='skyguard':
 # Raised auxiliary radar, hinged on the hull behind the rotating turret.
 B('Radar pedestal',(2.34,0,2.18),(.66,.65,.30),5,.07)
 done('SG4_radar_base','SG4 · Air Defense Mode','SG4')
 B('Radar folding panel',(2.34,0,2.48),(.77,1.40,.17),7,.055)
 B('Sensor panel face',(2.34,0,2.58),(.61,1.20,.06),12,.035)
 for y in (-.48,0,.48):B('Panel amber strip',(2.34,y,2.62),(.38,.09,.025),4,.008)
 done('SG4_radar_panel','SG4 · Air Defense Mode','SG4',motion={'mode':'hinge','axis':[0,1,0],'travel':-1.10,'clip':'RadarDeploy'},origin=(2.05,0,2.40))
 for s in (-1,1):
  B('Grid housing',(1.02,s*.67,3.09),(.70,.40,.34),5,.06)
  B('Grid ceramic shield',(1.02,s*.67,3.30),(.58,.30,.105),4,.03)
  B('Grid sensor face',(1.02,s*.91,3.09),(.46,.065,.22),12,.02)
  B('Grid active strip',(1.02,s*.91,3.24),(.32,.028,.05),6,.009)
 done('SG5_interception_grid','SG5 · Interception Grid',attachment='turret')
elif kind=='artillery':
 # Existing design is a closed fictional launcher, so retain it and add armor/optical shroud.
 B('Extended range protective nose shroud',(-.99,0,3.48),(.45,1.80,.77),5,.075,(0,.19,0))
 B('Upper range armor',(-.99,0,3.87),(.45,1.50,.11),4,.035,(0,.19,0))
 done('TA2_range_shroud','TA2 · Extended Range',attachment='turret')
 for s in (-1,1):
  B('High explosive visual stowage pod',(1.88,s*1.02,2.97),(.90,.32,.54),5,.065,(0,.19,0))
  B('Oxide identification',(1.88,s*1.21,2.97),(.62,.055,.24),4,.025,(0,.19,0))
 done('TA3_payload_markers','TA3 · High Explosive Shells',attachment='turret')
 B('Rapid system rear housing',(2.40,0,2.72),(.52,1.36,.68),5,.065,(0,.19,0))
 B('Rear armored cap',(2.68,0,2.72),(.12,1.13,.45),7,.04)
 for y in (-.40,0,.40):B('Status inset',(2.76,y,2.84),(.03,.20,.09),6,.015)
 done('TA4_rapid_system','TA4 · Rapid Fire System',attachment='turret')
 for s in (-1,1):
  for x in (-2.70,2.70):
   B('Folding stabilizer cover',(x,s*1.87,1.50),(.42,.56,.42),5,.05)
 done('TA5_stabilizer_housings','TA5 · Thunderstorm Barrage','TA5')
 for s,side in [(-1,'L'),(1,'R')]:
  for x,end in [(-2.7,'F'),(2.7,'R')]:
   B('Stowed support',(x,s*2.08,1.17),(.27,.23,.77),5,.045)
   B('Ground contact shoe',(x,s*2.08,.78),(.45,.39,.135),7,.04)
   done('TA5_support_'+side+end,'TA5 · Thunderstorm Barrage','TA5',motion={'mode':'slide','axis':[0,0,-1],'travel':.68,'clip':'BarrageDeploy'})
# Restrained persistent emissive details fitted to side plates, visible at isometric zoom.
z={'apc':1.79,'tank':1.82,'skyguard':1.84,'artillery':1.65}[kind]
y={'apc':1.63,'tank':1.96,'skyguard':1.52,'artillery':1.79}[kind]
for s in (-1,1):
 for x in (-1.92,-.55,.82,2.10):
  B('Titan inlay housing',(x,s*y,z),(.46,.08,.105),7,.018)
  B('Titan amber inlay',(x,s*(y+.047),z),(.36,.028,.045),6,.008)
done('VG07_titan_protocol','VG07 · Titan Protocol','VG07')
# Compact per-module vertex data using world-aligned neutral pose, identical coordinate system to base viewer.
bpy.context.view_layer.update()
def pack(o):
 me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active.data;data=bytearray()
 for t in me.loop_triangles:
  for li in t.loops:
   p=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;n=(o.matrix_world.to_3x3()@me.corner_normals[li].vector).normalized();u,w=uv[li].uv
   col=np.clip(colors[min(N-1,max(0,int(w*N))),min(N-1,max(0,int(u*N))),:3],0,1)
   data+=struct.pack('<hhhbbbBBB',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in col))
 return base64.b64encode(data).decode()
kit={'asset':name,'nodes':[],'clips':[],'vehicle':True}
for o,info in modules:
 d=dict(info);d['mesh']=pack(o);kit['nodes'].append(d)
 if 'motion' in d and d['motion']['clip'] not in kit['clips']:kit['clips'].append(d['motion']['clip'])
# Save preview render with all visual upgrades, moving parts in deployed position.
def deploy(o,info,t):
 if 'motion' not in info:return
 m=info['motion'];o.location=Vector(info['pivot']);o.rotation_euler=(0,0,0)
 if m['mode']=='slide':o.location+=Vector(m['axis'])*m['travel']*t
 else:o.rotation_euler=Vector(m['axis'])*m['travel']*t
for o,info in modules:deploy(o,info,1)
bpy.context.view_layer.update()
scene=bpy.context.scene
def render(view,angle):
 target=Vector((-.20,0,1.60));bpy.ops.object.camera_add(location=target+Vector(angle));cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=11.4 if kind=='tank' else 8.6;scene.camera=cam
 scene.render.engine='CYCLES';scene.cycles.samples=6;scene.cycles.use_denoising=False;scene.render.resolution_x=560;scene.render.resolution_y=420;scene.render.resolution_percentage=100
 lights=[]
 for loc,power,size in [((-9,-12,15),3870,12),((3,9,9),2610,9),((6,-9,12),2070,9)]:
  bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler();lights.append(l)
 if scene.world is None:scene.world=bpy.data.worlds.new('Studio')
 scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.105,.105,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
 scene.view_settings.view_transform='AgX';scene.render.filepath=os.path.join(ROOT,'previews',name+'-tech-kit-'+view+'.png');bpy.ops.render.render(write_still=True)
 for o in lights+[cam]:bpy.data.objects.remove(o,do_unlink=True)
render('preview',(-9,-12,6));render('rear',(9,12,6))
# Remove original meshes only from kit scene, leaving existing base asset entirely unchanged.
for o in base:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
for o,info in modules:
 deploy(o,info,0);o.animation_data_clear()
 if 'motion' in info:
  clip=info['motion']['clip'];o.animation_data_create();a=bpy.data.actions.new(clip+'_'+o.name);o.animation_data.action=a
  for f,t in [(0,0),(24,1)]:
   deploy(o,info,t);o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
  o.animation_data.action=None;tr=o.animation_data.nla_tracks.new();tr.name=clip;tr.strips.new(clip,0,a);tr.mute=True;deploy(o,info,0)
# Atlas compacted for small modular kit. No original atlas is used in saved standalone file.
atlas.unpack(method='REMOVE');atlas.scale(256,256);atlas.filepath_raw='/tmp/vehicle-kit-'+str(os.getpid())+'.png';atlas.file_format='PNG';atlas.save();atlas.pack()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
path=os.path.join(ROOT,'tech',name+'-tech-kit')
bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
for o,info in modules:
 if o.animation_data:
  for tr in o.animation_data.nla_tracks:tr.mute=False
scene.frame_set(0)
bpy.ops.export_scene.gltf(filepath=path+'.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_apply=False,export_extras=True)
open(os.path.join(ROOT,'tech',name+'.js'),'w').write('window.VV_TECH_KITS=window.VV_TECH_KITS||{};window.VV_TECH_KITS['+json.dumps(name)+']='+json.dumps(kit)+';')
print('SUCCESS',name,flush=True)
