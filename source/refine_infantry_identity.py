"""Role-readable Vanguard infantry: existing rig, grip and materials retained; distinct silhouettes and gait."""
import os,sys,math,bpy,bmesh
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi
exec(open(os.path.join(os.path.dirname(__file__),'build_support_units.py')).read().rsplit('\nmain()',1)[0])
name=sys.argv[sys.argv.index('--asset')+1]
kind=role;armed=name.endswith('-armed')
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
rig_setup()
# Distinct broad color blocks on existing materials; preserve skin and weapon palette.
if kind=='enforcer':
 swatches[12]=('Warm skin',(.65,.43,.30),0,.76);swatches[13]=('Dark brown hair',(.23,.135,.079),0,.85);swatches[14]=('Rust red scarf',(.70,.17,.075),0,.91);swatches[15]=('Facial detail',(.42,.22,.17),0,.80)
 swatches[1]=('Heavy dark steel',(.32,.255,.205),.45,.63);swatches[4]=('Heavy oxide red',(.61,.20,.095),.28,.65)
elif kind=='scout':
 swatches[14]=('Scout orange ceramic',(.84,.34,.075),.32,.61);swatches[4]=('Orange scout accents',(.94,.43,.09),.25,.62)
elif kind=='medic':
 swatches[14]=('Ivory medical armor',(.84,.79,.69),.15,.66)
elif kind=='engineer':
 swatches[4]=('Industrial ochre armor',(.87,.64,.18),.25,.65);swatches[12]=('Golden field equipment',(.66,.42,.12),.34,.62)
elif kind=='marksman':
 swatches[1]=('Dark umber ceramic',(.21,.175,.145),.42,.66);swatches[5]=('Graphite brown plate',(.19,.162,.13),.44,.68);swatches[8]=('Dark camouflage textile',(.15,.128,.10),0,.92);swatches[4]=('Muted rust ID',(.64,.30,.095),.20,.69)
else:
 swatches[1]=('Shock warm brown ceramic',(.43,.34,.24),.4,.62);swatches[12]=('Shock oxide armor panels',(.64,.30,.09),.32,.66)
atlas_repack()
armor=bpy.data.objects['Fitted ballistic armor'];helmet=bpy.data.objects.get('Helmet and respirator')
# Apply large role identity panels using existing weighted shell polygons.
for p in armor.data.polygons:
 mat=armor.data.materials[p.material_index].get('atlas_index');bn=bone_for(armor,p);c=p.center
 if kind=='medic' and mat in (1,2,12) and (bn.startswith('UpperArm') and c.z>1.39 or bn=='Chest' and c.z>1.33):recolor_face(armor,p,14)
 elif kind=='engineer' and mat in (1,2,12) and (bn.startswith('UpperArm') and c.z>1.40 or bn.startswith('Forearm') or bn=='Chest' and c.z>1.36):recolor_face(armor,p,4)
 elif kind=='shock' and mat in (1,2,12) and bn.startswith('UpperArm') and c.z>1.45:recolor_face(armor,p,12)
 elif kind=='enforcer' and mat in (1,2) and bn.startswith('UpperArm') and c.z>1.46:recolor_face(armor,p,4)
 elif kind=='marksman' and mat in (1,2,12,4) and bn in ('Chest','Spine') and c.z>1.23:recolor_face(armor,p,5)
# Enlarged head and shoulder recognition, carefully avoid changing the face/visor or weapon.
if helmet:
 for p in helmet.data.polygons:
  mat=helmet.data.materials[p.material_index].get('atlas_index')
  if mat in (1,2) and p.center.z>segments['Head'][0].z+.17:
   if kind=='medic':recolor_face(helmet,p,14)
   elif kind=='engineer':recolor_face(helmet,p,4)
   elif kind=='marksman':recolor_face(helmet,p,7)
# Additional role silhouette pieces follow the existing bones.
groups.clear()
def part(n,loc,sz,idx,bone='Chest',be=.012):
 return tag(box(n,loc,sz,M[idx],be),bone)
def plate_mesh(n,vs,faces,idx,bone,thickness=.012):
 o=tag(mesh(n,vs,faces,M[idx],0),bone);sol=o.modifiers.new('Fitted shell thickness','SOLIDIFY');sol.thickness=thickness;be=o.modifiers.new('Softened armor edge','BEVEL');be.width=.009;be.segments=1;return o
if kind=='enforcer':
 # broad layered shoulder pads, joined to upper-arm rig, shoulders not floating.
 for sign,bone in [(-1,'UpperArm.L'),(1,'UpperArm.R')]:
  a,b,_=segments[bone];z=a.z
  y=a.y
  vs=[(-.10,y-sign*.045,z+.095),(.095,y-sign*.045,z+.095),(.12,y+sign*.115,z+.075),(.075,y+sign*.18,z-.015),(-.08,y+sign*.18,z-.015),(-.14,y+sign*.115,z+.075)]
  plate_mesh('Heavy layered shoulder shield',vs,[(0,1,2,5),(5,2,3,4)],4,bone,.026)
  vs=[(-.075,y+sign*.12,z-.015),(.075,y+sign*.12,z-.015),(.07,y+sign*.145,z-.10),(-.06,y+sign*.145,z-.10)]
  plate_mesh('Lower heavy shoulder lame',vs,[(0,1,2,3)],5,bone,.018)
elif kind=='engineer':
 # Industrial high-visibility dorsal pack, tool silhouette and helmet band.
 for sign in (-1,1):
  part('Gold tool pod',(.33,sign*.205,1.37),(.16,.095,.35),4)
  part('Dark pod cap',(.33,sign*.205,1.55),(.17,.10,.045),7)
 part('Gold upper equipment cover',(.30,0,1.57),(.24,.33,.09),4)
 part('Compact helmet lamp',(-.115,.11,segments['Head'][0].z+.19),(.075,.06,.044),4,'Head',.009)
elif kind=='medic':
 # Ivory treatment pack top and conspicuous blue indicator.
 part('Ivory top of treatment pack',(.31,0,1.58),(.24,.33,.09),14)
 part('Medical cyan status stripe',(.446,0,1.48),(.015,.23,.038),6)
elif kind=='marksman':
 # Longer tapered rear mantle; asymmetric field silhouette without hiding the arms.
 vs=[]
 for j in range(7):
  z=1.58-j*.107
  for i in range(11):
   y=(i-5)*(.038+j*.0015)
   x=.235+.105*max(0,1-(y/.255)**2)+.012*j+.018*cos(i*1.35)
   vs.append((x,y,z))
 fs=[(j*11+i,j*11+i+1,(j+1)*11+i+1,(j+1)*11+i) for j in range(6) for i in range(10)]
 o=plate_mesh('Long dark reconnaissance mantle',vs,fs,8,'Chest',.008)
 for p in o.data.polygons:p.use_smooth=True
 # Existing mantle is retained under the enlarged outer cloth, to keep rear body coverage.
 part('Long helmet optic housing',(-.116,-.102,segments['Head'][0].z+.18),(.105,.066,.055),7,'Head',.007)
 part('Amber optic inset',(-.174,-.102,segments['Head'][0].z+.18),(.012,.036,.027),6,'Head',.004)
if groups:add_rigged(list(groups),'Class silhouette and identification',rig)
# Capture the original equipped grip pose (Ready/Treat/Repair), including both arms.
ready={}
track=next((t for t in rig.animation_data.nla_tracks if t.name in ('Ready','Treat','Repair')),None)
if armed and track:
 track.mute=False;bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
 for b in rig.pose.bones:
  if b.name.startswith(('UpperArm','Forearm','Hand')):ready[b.name]=b.rotation_quaternion.copy()
 track.mute=True;pose_reset(rig)
# Unique gait: preserve base bone names and equipment attachments. Arms only move in unarmed gait;
# equipped pose retained in all new gait keys to prevent broken grips.
gait={'shock':(36,62,5,.035,24),'enforcer':(26,42,1,.022,30),'scout':(48,73,17,.046,20),'medic':(30,47,5,.026,26),'engineer':(28,48,3,.023,28),'marksman':(25,46,12,.018,32)}[kind]
def role_pose(clip,f,end):
 pose_reset(rig);pb=rig.pose.bones
 stride,knee,lean,bounce,_=gait;phase=2*pi*f/end
 if clip=='Idle':
  setrot(pb['Chest'],(0,1,0),-lean*.23+.8*sin(phase))
  if kind=='marksman':setrot(pb['Thigh.L'],(0,1,0),10);setrot(pb['Shin.L'],(0,1,0),-15)
  if kind=='scout':setrot(pb['Chest'],(0,1,0),-4+sin(phase))
 else:
  pb['Root'].location=pb['Root'].bone.matrix_local.to_3x3().inverted()@V((0,0,bounce*(1-cos(2*phase))))
  setrot(pb['Chest'],(0,1,0),-lean+1.5*cos(2*phase))
  for side,offset in [('L',0),('R',pi)]:
   p=phase+offset;hip=stride*sin(p);bend=8+knee*max(0,cos(p))
   setrot(pb['Thigh.'+side],(0,1,0),hip);setrot(pb['Shin.'+side],(0,1,0),-bend);setrot(pb['Foot.'+side],(0,1,0),.40*bend-.28*hip)
   if not armed:
    setrot(pb['UpperArm.'+side],(0,1,0),-hip*.68);setrot(pb['Forearm.'+side],(0,1,0),35 if kind!='scout' else 55)
 if armed:
  for bn,q in ready.items():pb[bn].rotation_quaternion=q
 bpy.context.view_layer.update()
# Rebuild two primary clips, preserve original Bend and equipment action.
for t in list(rig.animation_data.nla_tracks):
 if t.name in ('Idle','Run'):rig.animation_data.nla_tracks.remove(t)
for clip,end in [('Idle',48),('Run',gait[-1])]:
 a=bpy.data.actions.new(clip+' • '+kind);rig.animation_data.action=a
 for f in sorted(set(range(0,end+1,3))|{end}):
  role_pose(clip,f,end)
  for b in rig.pose.bones:
   b.keyframe_insert('rotation_quaternion',frame=f,group=b.name);b.keyframe_insert('location',frame=f,group=b.name)
 for fc in a.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 rig.animation_data.action=None;t=rig.animation_data.nla_tracks.new();t.name=clip;t.strips.new(clip,0,a);t.mute=True
pose_reset(rig);bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
# For the viewer's still images show the actual ready grip, not a generic pose.
if armed:
 for bn,q in ready.items():rig.pose.bones[bn].rotation_quaternion=q
 bpy.context.view_layer.update()
write_mesh(name)
for v,ang in [('preview',(-3,4,1.3)),('front',(-5,0,.2)),('rear',(5,0,.2)),('side',(0,-5,.2)),('rts',(-.8,0,.9))]:
 camera_render(name+'-'+v,ang,44/.87 if v=='rts' else 2.45,res=480)
pose_reset(rig);bpy.context.view_layer.update()
if not armed:
 pose(rig,'Bend',12,False);bpy.context.view_layer.update();write_mesh(name+'-bend');camera_render(name+'-bend',(-3,4,1.5),2.45,res=480);pose_reset(rig);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'),compress=True)
rig.rotation_euler.z=pi/2
for t in rig.animation_data.nla_tracks:t.mute=False
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'models',name+'.glb'),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_apply=False,export_skins=True)
print('FINISHED',name,flush=True)
