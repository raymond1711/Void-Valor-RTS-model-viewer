"""Generate animated fallback from actual Blender poses (no WebGL)."""
import bpy,sys,os
from mathutils import Vector
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
kind='tank' if '--tank' in sys.argv else 'apc'
name='vanguard-'+kind+'-refined'
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
scene=bpy.context.scene
turret=bpy.data.objects['TurretYaw']
for t in turret.animation_data.nla_tracks:t.mute=True
turret.rotation_euler.z=0
target=Vector((-.20,0,1.35))
bpy.ops.object.camera_add(location=target+Vector((-8,-14,4)))
cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=11.4 if kind=='tank' else 8.6;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=6;scene.cycles.use_denoising=False;scene.cycles.seed=42
scene.render.resolution_x=480;scene.render.resolution_y=360;scene.render.resolution_percentage=100
if scene.world is None:scene.world=bpy.data.worlds.new('Neutral studio')
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.105,.105,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
for loc,power,size in [((-9,-12,15),3870,12),((3,9,9),2610,9),((6,-9,12),2070,9)]:
 bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
dest='/tmp/vv-drive-'+kind;os.makedirs(dest,exist_ok=True)
for j in range(24):
 scene.frame_set(j*2);turret.rotation_euler.z=0;bpy.context.view_layer.update()
 scene.render.filepath=os.path.join(dest,'%03d.png'%j);bpy.ops.render.render(write_still=True)
print('fallback frames complete',kind)
