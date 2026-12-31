"""One shared Blender scene for fallback comparison; 44m-equivalent orthographic view and close inspection."""
import bpy,sys,os,math
from mathutils import Vector
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
armed='--armed' in sys.argv
names=['shock-trooper-refined','enforcer-female-refined','enforcer-male-refined','velocity-scout','field-medic','combat-engineer','phantom-marksman']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
for j,name in enumerate(names):
 path=os.path.join(root,'models','vanguard-'+name+('-armed' if armed else '')+'.blend')
 with bpy.data.libraries.load(path,link=False) as (src,dst):dst.objects=list(src.objects)
 objs=dst.objects
 for o in objs:
  if o:bpy.context.collection.objects.link(o)
 rig=next(o for o in objs if o and o.type=='ARMATURE')
 rig.location.y=(3-j)*1.65
 for t in rig.animation_data.nla_tracks:t.mute=not(armed and t.name in ('Ready','Treat','Repair'))
scene.frame_set(0);bpy.context.view_layer.update()
scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.105,.105,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
target=Vector((0,0,.96))
for loc,power,size in [((-8,-10,14),3600,9),((-5,9,10),2700,9),((8,-8,13),2600,9)]:
 bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=target+Vector((-8,0,9)));cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';scene.camera=cam
for v,w in [('rts',44/.87*1920/1080),('close',13.5)]:
 cam.data.ortho_scale=w;scene.render.filepath=os.path.join(root,'previews','vanguard-lineup-'+('armed' if armed else 'unarmed')+'-'+v+'.png');bpy.ops.render.render(write_still=True)
print('COMPLETE',armed)
