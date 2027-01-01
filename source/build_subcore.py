import sys,os,math,json
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
import bpy
R=Path(os.environ['NEXARI_ROOT']);sys.path.insert(0,str(R.parent/'infra_build/source'))
import build_infra as I
D,G=I.D,I.G; B=I.B; p=I.panel; c=I.cyl; t=I.trace; o=I.octo; b=I.beam
name='nexari-nexus-sub-core'
I.start('subcore',False)
# Low-profile independent outpost node; not a scaled-down research-capable core.
I.pad(3.55,3.55,.18)
o('Armoured_footprint',.18,1.56,.44,'navy');o('Regional_processor',.62,1.22,.53,'blue')
o('Reactor_housing',1.15,.84,.42,'navy')
c('Reactor_lower_ring',(0,0,1.47),(0,0,1.59),.55,'steel',B,n=32)
c('Local_field_emitter',(0,0,1.59),(0,0,1.79),.39,'cyan',B,n=32)
c('Emitter_cap',(0,0,1.79),(0,0,1.96),.54,'navy',B,n=24,r2=.32)
for i in range(4):
 a=pi/4+i*pi/2; x,y=cos(a),sin(a)
 b('Low_shield_strut',(x*1.72,y*1.72,.31),(x*.71,y*.71,1.46),.19,.21,'blue',B,bevel=.025)
 b('Armoured_strut_edge',(x*1.60,y*1.60,.53),(x*.80,y*.80,1.43),.10,.10,'steel',B)
 t('Shield_power_conduit',(x*1.47,y*1.47,.66),(x*.86,y*.86,1.35),.035)
 p('Corner_emitter_foot',(x*1.68,y*1.68,.29),(.34,.34,.19),'dark',B,bevel=.028)
for s in (-1,1):
 for y in (-.50,.50): I.radiator(s*1.14,y,.86,.27,.39)
 p('Reactor_status',(0,s*1.55,.48),(.82,.045,.13),'dim',B)
 p('Armoured_service_face',(0,s*1.14,.86),(.74,.13,.34),'dark',B,bevel=.04)
D.logo_decal((0,-1.215,.86),.32,B)
# Separate, non-exported illustrative coverage ring.
D.consolidate();D.rig_model();G.set_pose(I.transforms());G.merge_skinned()
body=D.mesh_bytes(D.meshes)
radius=4.8; vv=[]; ff=[]; n=128
for j in range(n):
 a=2*pi*j/n
 for r in (radius-.070,radius+.070):vv.append((r*cos(a),r*sin(a),.045))
for j in range(n):ff.append((j*2,((j+1)%n)*2,((j+1)%n)*2+1,j*2+1))
ring=D.add_obj('Illustrative_build_radius_NOT_game_scale',vv,ff,'cyan',B,'',0)
D.meshes.remove(ring);bpy.context.view_layer.update();raw=D.mesh_bytes([ring]);col=bpy.data.collections.new('Preview — build radius (indicative only)');D.scene.collection.children.link(col)
for old in list(ring.users_collection):old.objects.unlink(ring)
col.objects.link(ring);ring.hide_render=True;ring.hide_set(True);ring['preview_only']=True
art=dict(body=dict(start=0,count=len(body)//12),groups=[],duration=1,bounds=[[-1.85,-1.85,0],[1.85,1.85,2]],building=True,domePreview=dict(start=len(body)//12,upgradeStart=len(body)//12,count=len(raw)//12))
(R/'models'/f'{name}.js').write_text('window.VV_GZIP_MESHES=window.VV_GZIP_MESHES||{};window.VV_GZIP_MESHES['+json.dumps(name)+']='+json.dumps(G.packdata(body+raw))+';window.VV_ARTICULATIONS=window.VV_ARTICULATIONS||{};window.VV_ARTICULATIONS['+json.dumps(name)+']='+json.dumps(art,separators=(',',':'))+';')
D.scene['asset']='Nexus Sub-Core';D.scene['gameplay_radius']='Undetermined; ring is an illustrative preview, not exported.';D.scene['research_addon']=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'models'/f'{name}.blend'),compress=True)
bpy.ops.object.select_all(action='DESELECT');D.rig.select_set(True)
for obj in D.meshes:obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(R/'models'/f'{name}.glb'),export_format='GLB',use_selection=True,export_animations=False)
I.render(name,(3.65,3.65,2.0))
sc=D.scene;cam=sc.camera;ring.hide_render=False;ring.hide_set(False);target=Vector((0,0,.4));cam.location=target+Vector((3,-5,6)).normalized()*13;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=11;sc.render.filepath=str(R/'previews'/f'{name}-radius.png');bpy.ops.render.render(write_still=True)
