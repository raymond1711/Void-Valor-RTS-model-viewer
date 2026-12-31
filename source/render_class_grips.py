"""Refresh the grip detail images using the original equipment poses."""
import os,sys,bpy
from mathutils import Vector
exec(open(os.path.join(os.path.dirname(__file__),'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0])
for name in ('velocity-scout','field-medic','combat-engineer','phantom-marksman'):
 asset='vanguard-'+name+'-armed';bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',asset+'.blend'))
 rig=bpy.data.objects['Vanguard Rig']
 for t in rig.animation_data.nla_tracks:t.mute=t.name not in ('Ready','Treat','Repair')
 bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
 hand=rig.matrix_world@rig.pose.bones['Hand.R'].head
 camera_render(asset+'-grip',(-.6,.9,.20),.52,target=hand+Vector((-.065,0,0)),res=600)
 print('GRIP',asset,flush=True)
