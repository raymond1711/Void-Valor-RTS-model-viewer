"""Original, non-functional modular game art for Vanguard Ground Vehicles Tech Tree v1.0."""
import os,sys,math,json,struct,base64,bpy,numpy as np
from mathutils import Vector,Matrix
from math import pi
exec(open(os.path.join(os.path.dirname(__file__),'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0])
name=sys.argv[-1];kind={'vanguard-mobile-command-center':'mcc','vanguard-forward-command-center':'fcc','vanguard-mobile-resource-harvester':'mh'}[name]
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
bpy.context.scene.frame_set(0)
base=set(bpy.context.scene.objects);mountname='DrillHead' if kind=='mh' else 'DishYaw'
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
 p=Vector(origin if origin is not None else (pivot if attachment in ('dish','drill') else (0,0,0)))
 # Mesh local origin at named attachment pivot; default world transform matches the actual base.
 bpy.context.view_layer.update();o.data.transform(Matrix.Translation(-p)@o.matrix_world);o.matrix_world=Matrix.Translation(p)
 o['visual_tag']=tag or id.split('_')[0];o['mount']=mountname if attachment in ('dish','drill') else 'Hull'
 item={'id':id,'label':label,'tag':o['visual_tag'],'mount':attachment,'pivot':list(p)}
 if motion:item['motion']=motion
 modules.append((o,item));return o
def plate(n,x,y,z,w,h,side):
 B(n,(x,y,z),(w,.18,h),5,.065)
 B('Raised angled ceramic tile',(x,y+side*.085,z+.03),(w*.81,.095,h*.76),1,.038)
 B('Oxide bevel band',(x,y+side*.135,z+h*.26),(w*.61,.023,.06),4,.012)

if kind in ('mcc','fcc'):
 big=kind=='mcc'; w=1.36 if big else 1.02; roof=3.24 if big else 2.57
 prefix='MC' if big else 'FC'
 if big:
  for s in (-1,1):
   for x in (-.9,.35,1.6,2.85,4.0):plate('Heavy reinforcement',x,s*(w+.10),roof-1.42,.97,.48,s)
  done('MC2_reinforcement','MC2 · Heavy Reinforcement')
 else:
  for s in (-1,1):
   for x in (-1.6,0,1.6):
    B('Mobility guard',(x,s*(w+.09),.98),(.66,.32,.14),5,.045)
  done('FC2_mobility','FC2 · Rapid Mobility (visual marker)')
 for s in (-1,1):
  x=2.55 if big else 1.35
  B('External cargo compartment',(x,s*(w+.16),roof-.69),(1.60 if big else 1.1,.35,.66),5,.07)
  B('Recessed cargo panel',(x,s*(w+.35),roof-.69),(1.42 if big else .92,.08,.51),1,.045)
  for j in range(6 if big else 3):B('Cargo position marker',(x+(j-(2.5 if big else 1))*.18,s*(w+.40),roof-.61),(.115,.035,.16),4,.012)
 done(prefix+'3_cargo','%s3 · Extended Cargo Bay'%prefix)
 if big:
  for s in (-1,1):
   B('Crew quarters external extension',(-.40,s*(w+.17),roof-.63),(1.22,.36,.78),5,.075)
   B('Armored crew window',(-.40,s*(w+.37),roof-.54),(.99,.06,.36),12,.045)
   for j in range(6):B('Crew marker',(-.40+(j-2.5)*.15,s*(w+.40),roof-.84),(.095,.023,.09),14,.012)
  done('MC4_crew','MC4 · Expanded Crew Quarters')
 else:
  x,y,z=pivot
  B('Advanced sensor shoulder',(x-.15,y,z+.25),(.20,1.31,.30),5,.05)
  for s in (-1,1):
   B('Radar side array',(x-.16,s*.68,z+.34),(.15,.23,.49),12,.035)
   B('Radar status',(x-.25,s*.68,z+.34),(.035,.19,.09),6,.01)
  done('FC4_radar','FC4 · Advanced Radar',attachment='dish')
 x=.85 if big else -.04
 for s in (-1,1):
  B('Service cabinet',(x,s*(w+.17),roof-.30),(.85,.34,.45),5,.05)
  B('Service status face',(x,s*(w+.36),roof-.30),(.63,.055,.26),4 if big else 14,.025)
  if not big:
   B('Medical cyan vertical',(x,s*(w+.40),roof-.30),(.07,.025,.19),6,.01)
   B('Medical cyan horizontal',(x,s*(w+.40),roof-.30),(.23,.025,.07),6,.01)
 done(prefix+'5_service','%s5 · %s Station'%(prefix,'Mobile Repair' if big else 'Forward Medical'),prefix+'5')
 for s,side in [(-1,'L'),(1,'R')]:
  yy=s*(w+.39);zz=roof-.61
  B('Hinged service worktop',(x,yy,zz+.20),(.83,.095,.42),1,.035)
  B('Worktop outer orange edge',(x,yy+s*.06,zz+.23),(.68,.03,.10),4,.011)
  done(prefix+'5_worktop_'+side,'%s5 · Fold-out service module'%prefix,prefix+'5',motion={'mode':'hinge','axis':[1,0,0],'travel':-s*pi/2,'clip':'ServiceDeploy'},origin=(x,yy,zz))
 for s in (-1,1):
  for x in (-.85,.35,1.55): 
   B('Nexus inset',(x,s*(w+.09),roof-.12),(.42,.075,.10),7,.018)
   B('Nexus light',(x,s*(w+.14),roof-.12),(.33,.035,.045),6,.008)
 done('IG07_nexus','IG07 · Nexus Integration','IG07')
else:
 for s in (-1,1):
  for x in (-2.8,-1.7,-.6,.5,1.6,2.7):plate('Industrial armor',x,s*1.58,1.58,.86,.40,s)
  B('Cab protective shoulder',(-2.2,s*1.06,2.05),(.78,.18,.38),5,.05)
 done('MH2_chassis','MH2 · Reinforced Chassis')
 for s in (-1,1):
  for x in (-2.1,-.7,.7,2.1):
   B('Suspension side housing',(x,s*1.68,1.0),(.63,.16,.29),5,.04)
 done('MH3_suspension','MH3 · All-Terrain Tracks','MH3')
 B('Terrain tread extension',(0,0,0),(.15,.73,.145),5,.015)
 B('Tread end left',(0,-.34,0),(.17,.11,.15),7,.014);B('Tread end right',(0,.34,0),(.17,.11,.15),7,.014)
 template=done('MH3_tread','MH3 · All-Terrain Tracks','MH3','track')
 for s in (-1,1):
  B('Drill hydraulic rail',(-.15,s*.77,2.66),(.25,.22,1.76),5,.045)
  C('Hydraulic external visual tube',(-.15,s*.80,2.83),.09,1.30,2)
 done('MH4_hydraulics','MH4 · Advanced Drilling System','MH4')
 C('Mining head armored collar',(-.16,0,1.17),.43,.17,5,'Z',12)
 C('Mining head amber collar',(-.16,0,1.25),.39,.07,4,'Z',12)
 done('MH4_drill','MH4 · Advanced Drilling System','MH4','drill')
 for s in (-1,1):
  B('Dock support',(3.39,s*.83,2.81),(1.48,.24,.31),5,.055)
  B('Dock support slant',(3.52,s*.80,2.63),(.89,.18,.19),7,.032,(0,-.55,0))
 B('Second dock',(4.25,0,3.14),(2.05,2.22,.12),7,.06)
 for s in (-1,1):
  B('Dock guide',(4.25+s*.83,0,3.21),(.075,1.74,.023),4,.004)
  B('Dock guide',(4.25,s*.85,3.21),(1.74,.06,.023),4,.004)
 B('Dock marking',(4.25,0,3.215),(.37,.042,.025),4,.002)
 B('Dock marking',(4.25,0,3.215),(.042,.37,.025),4,.002)
 done('MH5_dock','MH5 · Dual Drone Logistics')
 for s in (-1,1):
  for x in (.98,2.2):
   B('Industrial protocol housing',(x,s*1.37,2.89),(.49,.07,.11),7,.015)
   B('Industrial protocol amber light',(x,s*1.42,2.89),(.37,.025,.05),6,.008)
 done('EG07_industrial','EG07 · Industrial Protocol','EG07')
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
kit={'asset':name,'nodes':[],'clips':[],'vehicle':True,'infra':True}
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
if kind=='mh':
 template.hide_render=True
 for old in base:
  if old.name.startswith('Track_'):
   copy=bpy.data.objects.new('Preview tread',template.data);bpy.context.collection.objects.link(copy);copy.matrix_world=old.matrix_world.copy()
   base.add(copy) if False else None
 for o in bpy.context.scene.objects:
  if o.name.startswith('Preview tread'):base.add(o)

bpy.context.view_layer.update()
scene=bpy.context.scene
def render(view,angle):
 target=Vector((0.2,0,1.9));bpy.ops.object.camera_add(location=target+Vector(angle));cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=13 if kind=='mcc' else 10 if kind=='mh' else 8.5;scene.camera=cam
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
 o.hide_render=False;deploy(o,info,0);o.animation_data_clear()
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
