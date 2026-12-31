"""Original, non-functional modular game art for Vanguard Air Vehicles tech tree (implemented catalog in patch_000009.pck)."""
import os,sys,math,json,struct,base64,bpy,numpy as np
from mathutils import Vector,Matrix
from math import pi
exec(open(os.path.join(os.path.dirname(__file__),'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0])
name=sys.argv[-1];kind={'vanguard-attack-helicopter':'attack','vanguard-atlas-dropship':'dropship'}[name]
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
bpy.context.scene.frame_set(0)
base=set(bpy.context.scene.objects);mountname='RearRamp';pivot=Vector((3.7,0,1.18))
ramp=None;travel=0
if kind=='dropship':
 ramp=bpy.data.objects[mountname];meta=json.JSONDecoder().raw_decode(open(os.path.join(ROOT,'models',name+'.js')).read().split('window.VV_ARTICULATIONS[',1)[1].split(']=',1)[1])[0];travel=next(g['travel'] for g in meta['groups'] if g['name']==mountname)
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
 p=Vector(origin if origin is not None else (pivot if attachment=='ramp' else (0,0,0)))
 # Mesh local origin at named attachment pivot; default world transform matches the actual base.
 bpy.context.view_layer.update();o.data.transform(Matrix.Translation(-p)@o.matrix_world);o.matrix_world=Matrix.Translation(p)
 o['visual_tag']=tag or id.split('_')[0];o['mount']=mountname if attachment=='ramp' else 'Airframe'
 item={'id':id,'label':label,'tag':o['visual_tag'],'mount':attachment,'pivot':list(p)}
 if motion:item['motion']=motion
 modules.append((o,item));return o
def plate(n,x,y,z,w,h,side):
 B(n,(x,y,z),(w,.18,h),5,.065)
 B('Raised angled ceramic tile',(x,y+side*.085,z+.03),(w*.81,.095,h*.76),1,.038)
 B('Oxide bevel band',(x,y+side*.135,z+h*.26),(w*.61,.023,.06),4,.012)
# Modules are fitted to existing airframe, never to spinning blades. All fictional surface art.
def inset(n,p,d,idx=6):
 B(n,p,d,idx,.018)
def trim_line(n,a,b,width,k):
 a,b=Vector(a),Vector(b);d=b-a;o=B(n,(a+b)/2,(width,width,d.length),k,min(width*.25,.014));o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
def signal_arc(n,c,rx,ry,z,angles,k,width=.045):
 for a,b in zip(angles,angles[1:]):
  p=(c[0]+rx*math.cos(a),c[1]+ry*math.sin(a),z);q=(c[0]+rx*math.cos(b),c[1]+ry*math.sin(b),z)
  trim_line(n,p,q,width,k)
if kind=='attack':
 # AH2: clearly upgraded, streamlined closed casings around original fictional pods.
 for side in (-1,1):
  B('Enhanced outer casing',(.05,side*2.77,1.64),(1.54,.72,.24),5,.075)
  B('Angled exterior shroud',(.05,side*3.07,1.32),(1.44,.18,.48),1,.055)
  B('Copper identification band',(-.34,side*3.18,1.33),(.26,.035,.28),4,.016)
  B('Inner equipment armored top',(.18,side*1.88,1.57),(1.30,.60,.15),5,.045)
  B('Copper ID inset',(-.26,side*1.88,1.66),(.34,.48,.035),4,.014)
  B('Enhanced upper wing plate',(.10,side*2.35,2.035),(.85,.69,.15),5,.045)
  B('Upper wing oxide ID',(-.12,side*2.35,2.12),(.26,.56,.035),4,.014)
 done('AH2_enhanced_weapon_systems','AH2 · Enhanced Weapon Systems')
 # AH3: broadened optoelectronic outer housings around front sensor; decorative lenses only.
 for side in (-1,1):
  B('Forward sensor cheek',(-4.91,side*.44,.65),(.49,.36,.33),5,.068)
  B('Sensor glass inset',(-5.17,side*.44,.66),(.048,.24,.21),12,.032)
  inset('Sensor readiness stripe',(-5.166,side*.44,.80),(.04,.18,.042))
 done('AH3_advanced_targeting','AH3 · Advanced Targeting Systems')
 # AH4: compact aft defensive electronics with distinct orange side accents.
 for side in (-1,1):
  B('Thermal protection housing',(1.02,side*1.24,2.58),(.82,.43,.42),5,.075)
  B('Protective curved cover',(1.02,side*1.48,2.59),(.65,.12,.32),1,.045)
  B('Thermal indicator',(1.02,side*1.56,2.66),(.46,.035,.075),4,.014)
  B('Ready light',(1.27,side*1.55,2.49),(.13,.035,.10),6,.017)
 done('AH4_thermal_countermeasures','AH4 · Thermal Countermeasures')
 # Nonfunctional status effect: amber glow rails under stub wings for skill activation.
 for side in (-1,1):
  B('Precision strike status rail',(-.20,side*2.22,1.78),(.80,.16,.09),7,.025)
  inset('Precision status glow',(-.20,side*2.22,1.725),(.61,.10,.045),10)
  B('Precision upper signal',(.26,side*1.45,2.12),(.52,.18,.12),7,.025)
  inset('Precision upper glow',(.26,side*1.45,2.19),(.40,.10,.035),10)
 done('AH5_precision_indicator','AH5 · Precision Strike · status effect')
 modules[-1][1]['effect']='precision_strike_active'
 # AeroCore inlaid amber strips along flank, not on rotating blades.
 for side in (-1,1):
  for x,y,z in [(-2.1,1.03,1.85),(-.15,1.24,2.08),(1.26,1.11,2.09),(3.10,.54,2.27)]:
   B('AeroCore inset rim',(x,side*y,z),(.64,.075,.15),7,.025)
   inset('AeroCore glow',(x,side*(y+.047),z),(.52,.026,.057),6)
 done('AG07_aerocore_integration','AG07 · AeroCore Integration')
else:
 # DS2: low, wider nacelle skins and bright intake-band styling below rotor clearance.
 for side in (-1,1):
  B('Enhanced thruster side armor',(-.04,side*4.99,3.55),(1.41,.26,1.53),5,.105)
  B('Tapered lower thruster guard',(-.04,side*4.67,2.62),(1.22,.69,.38),1,.07)
  B('Orange thruster accent',(-.04,side*5.15,3.70),(1.07,.035,.25),4,.025)
  B('Thruster status light',(.62,side*4.95,3.31),(.14,.20,.21),6,.035)
 done('DS2_enhanced_thrusters','DS2 · Enhanced Thrusters')
 # DS3: the original small rear recess remains intact, a visible folded side seat indicates extra infantry slot.
 B('Folded seat wall backrest',(2.75,-.83,1.93),(.58,.14,.76),5,.065)
 B('Seat padding',(2.75,-.735,1.94),(.48,.12,.61),8,.048)
 B('Folded seat base',(2.75,-.72,1.42),(.50,.25,.13),7,.035)
 B('Orange seat marker',(2.75,-.665,2.26),(.42,.024,.085),4,.012)
 B('Capacity panel',(3.43,1.24,2.52),(.36,.14,.26),7,.036)
 for j in range(4):B('Slot status tile',(3.29+j*.085,1.325,2.52),(.055,.016,.105),14 if j<3 else 6,.01)
 done('DS3_expanded_cargo_bay','DS3 · Expanded Cargo Bay')
 # DS4: recognizable heavy external hinge cover and side reinforcement. Ramp rails follow RearRamp.
 for side in (-1,1):
  B('Rapid deployment shoulder casing',(3.40,side*1.05,1.42),(.55,.28,.40),5,.065)
  B('Orange rapid status inset',(3.40,side*1.21,1.48),(.34,.032,.105),4,.014)
 done('DS4_rapid_deployment_housing','DS4 · Rapid Deployment','DS4')
 for side in (-1,1):
  B('Ramp reinforced edge',(3.70,side*.83,2.02),(.12,.10,1.33),5,.035)
  B('Ramp amber guide',(3.63,side*.83,2.02),(.026,.06,1.15),6,.012)
 done('DS4_ramp_guides','DS4 · Rapid Deployment','DS4','ramp',origin=(3.70,0,1.18))
 # DS5: discreet permanent shield emitter equipment, separate active field effect mesh.
 for side in (-1,1):
  for x in (-2.55,1.50):
   B('Shield emitter casing',(x,side*1.65,2.93),(.68,.27,.39),5,.075)
   B('Emitter orange inset',(x,side*1.81,2.93),(.47,.042,.20),6,.026)
 done('DS5_shield_emitters','DS5 · Emergency Shielding','DS5')
 # Transparent stylized perimeter field near fuselage sides; no hard solid sphere.
 shieldmat=M[6].copy();shieldmat.name='Emergency shield field · translucent amber';pr=shieldmat.node_tree.nodes.get('Principled BSDF');pr.inputs['Alpha'].default_value=.20;pr.inputs['Emission Color'].default_value=(1,.38,.07,1);pr.inputs['Emission Strength'].default_value=.85
 shieldmat.surface_render_method='BLENDED'
 for side in (-1,1):
  # Two lightweight faceted translucent field strips; no metallic pipes or extra armature.
  for z,rx,ry in [(1.26,5.48,2.04),(2.75,5.25,2.10)]:
   angles=[side*(.14+i*(pi-.28)/20) for i in range(21)]
   verts=[(rx*math.cos(a)-.40,ry*math.sin(a),z+dz) for a in angles for dz in (-.075,.075)]
   faces=[(i*2,i*2+1,(i+1)*2+1,(i+1)*2) for i in range(len(angles)-1)]
   o=mesh('Shield field strip',verts,faces,shieldmat,0);parts.append(o)
 done('DS5_shield_field','DS5 · Emergency Shielding','DS5')
 modules[-1][1].update({'effect':'emergency_shield_active','alpha':.30})
 for side in (-1,1):
  for x,y,z in [(-2.0,1.59,2.30),(-.45,1.65,2.29),(1.02,1.66,2.30),(2.6,1.59,2.32)]:
   B('AeroCore inset rim',(x,side*y,z),(.67,.075,.14),7,.023)
   inset('AeroCore glow',(x,side*(y+.047),z),(.54,.025,.060))
 done('AG07_aerocore_integration','AG07 · AeroCore Integration')

# Compact per-module vertex data using world-aligned neutral pose, identical coordinate system to base viewer.
bpy.context.view_layer.update()
def pack(o):
 me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active.data;data=bytearray()
 for t in me.loop_triangles:
  for li in t.loops:
   p=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;n=(o.matrix_world.to_3x3()@me.corner_normals[li].vector).normalized();u,w=uv[li].uv
   col=np.clip(colors[min(N-1,max(0,int(w*N))),min(N-1,max(0,int(u*N))),:3],0,1)
   if 'shield' in o.name.lower() and 'field' in o.name.lower():col=np.array([.99,.64,.20])
   data+=struct.pack('<hhhbbbBBB',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in col))
 return base64.b64encode(data).decode()
kit={'asset':name,'nodes':[],'clips':[],'vehicle':True,'air':True}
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
 target=Vector((0.2,0,2.4));bpy.ops.object.camera_add(location=target+Vector(angle));cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=16.5 if kind=='attack' else 16.8;scene.camera=cam
 scene.render.engine='CYCLES';scene.cycles.samples=6;scene.cycles.use_denoising=False;scene.render.resolution_x=560;scene.render.resolution_y=420;scene.render.resolution_percentage=100
 lights=[]
 for loc,power,size in [((-9,-12,15),3870,12),((3,9,9),2610,9),((6,-9,12),2070,9)]:
  bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler();lights.append(l)
 if scene.world is None:scene.world=bpy.data.worlds.new('Studio')
 scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.105,.105,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
 scene.view_settings.view_transform='AgX';scene.render.filepath=os.path.join(ROOT,'previews',name+'-tech-kit-'+view+'.png');bpy.ops.render.render(write_still=True)
 for o in lights+[cam]:bpy.data.objects.remove(o,do_unlink=True)
render('preview',(-13,-16,10))
if ramp:
 ramp.animation_data_clear();ramp.rotation_euler.y=travel
 for o,info in modules:
  if info['mount']=='ramp':o.rotation_euler.y=travel
 bpy.context.view_layer.update()
render('rear',(13,16,8))
# Remove original meshes only from kit scene, leaving existing base asset entirely unchanged.
for o in base:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
for o,info in modules:
 deploy(o,info,0);o.animation_data_clear();o.rotation_euler=(0,0,0)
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
